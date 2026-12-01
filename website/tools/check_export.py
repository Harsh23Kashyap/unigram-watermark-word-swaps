"""Check a comparison exported by the site against the site's data.json. Usage: python3 check_export.py <export.json>. Exit 0 only if it matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data.json next to this checker")
        return 1
    data = json.load(open(data_path))
    exp = json.load(open(path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} differs from data.json")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in data.json")
    case = next((c for c in data["cases"] if c["idx"] == exp.get("prompt_idx")), None)
    if case is None:
        problems.append(f"prompt {exp.get('prompt_idx')} is not a saved case")
    else:
        for side in ("a", "b"):
            key = exp.get(f"condition_{side}")
            cell = case["conditions"].get(key)
            if cell is None:
                problems.append(f"condition_{side} {key!r} unknown")
                continue
            for field in ("z_unigram", "z_k2", "green_unigram", "green_k2", "n_unigram", "n_k2"):
                if exp.get("values", {}).get(side, {}).get(field) != cell[field]:
                    problems.append(f"{side}.{field} differs from data.json")
        if not problems:
            a, b = exp["values"]["a"], exp["values"]["b"]
            for m in ("unigram", "k2"):
                if abs(exp["change"][f"z_{m}"] - (b[f"z_{m}"] - a[f"z_{m}"])) > 1e-9 or exp["change"][f"green_{m}"] != b[f"green_{m}"] - a[f"green_{m}"]:
                    problems.append(f"change for {m} is not b minus a")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else 2)
