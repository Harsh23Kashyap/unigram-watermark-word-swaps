"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    endpoints = json.load(open(os.path.join(PKG, "results", "extension", "endpoints.json")))
    if data["margin_z"] != endpoints["margin_z"]:
        problems.append("margin_z differs from endpoints.json")

    scores = json.load(open(os.path.join(PKG, "results", "extension", "cohort-scores.json")))["rows"]
    gens = {int(g["idx"]): g for g in map(json.loads, open(os.path.join(PKG, "results", "extension", "cohort-generations.jsonl")))}
    cases = {c["idx"]: c for c in data["cases"]}
    if sorted(cases) != sorted(gens):
        problems.append("case prompts differ from cohort-generations.jsonl")
    for r in scores:
        case = cases.get(int(r["idx"]))
        key = f"{r['attack']}@{r['rate']}"
        cell = case and case["conditions"].get(key)
        if not cell:
            problems.append(f"missing prompt {r['idx']} {key}")
            continue
        want = {"z_unigram": r["unigram_zu"], "z_k2": r["k2_zk"], "n_unigram": r["unigram_n"], "n_k2": r["k2_n"] - 1}
        for k, v in want.items():
            if cell[k] != v:
                problems.append(f"prompt {r['idx']} {key} {k} differs")
        for method, z, n in (("unigram", r["unigram_zu"], r["unigram_n"]), ("k2", r["k2_zk"], r["k2_n"] - 1)):
            if abs(cell[f"green_{method}"] - (0.5 * n + z * math.sqrt(n * 0.25))) > 1e-6:
                problems.append(f"prompt {r['idx']} {key} green_{method} does not match its z")
    for idx, case in cases.items():
        g = gens.get(idx)
        if g and (case["prompt"] != g["prompt"] or case["text_unigram"] != g["text"]["unigram"] or case["text_k2"] != g["text"]["k2"]):
            problems.append(f"prompt {idx} text differs from cohort-generations.jsonl")
        c = case["conditions"]
        if case["chart"]["d_unigram"] != c["swap@0.5"]["z_unigram"] - c["retok@0.0"]["z_unigram"] or \
           case["chart"]["d_k2"] != c["swap@0.5"]["z_k2"] - c["retok@0.0"]["z_k2"]:
            problems.append(f"prompt {idx} chart values differ from its scores")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems[:20]:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(cases)} cases, {len(scores)} score rows, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
