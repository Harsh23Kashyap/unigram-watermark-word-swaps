"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed or the rerun did not match."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
GAMMA = 0.5

# Order and plain names of the 9 scored conditions; keys are attack@rate as in cohort-scores.json.
CONDITIONS = [
    ("none@0.0", "No edit"),
    ("retok@0.0", "Round trip (decode and re-tokenize, no edit)"),
    ("swap@0.1", "Word swaps at rate 0.1"),
    ("swap@0.3", "Word swaps at rate 0.3"),
    ("swap@0.5", "Word swaps at rate 0.5"),
    ("norm@0.0", "Normalization (lowercase, a to z and spaces)"),
    ("norm_swap@0.1", "Normalization, then swaps at rate 0.1"),
    ("norm_swap@0.3", "Normalization, then swaps at rate 0.3"),
    ("norm_swap@0.5", "Normalization, then swaps at rate 0.5"),
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def green_count(z, n):
    g = GAMMA * n + z * math.sqrt(n * GAMMA * (1 - GAMMA))
    assert abs(g - round(g)) < 1e-6, f"z {z} over {n} tokens is not a whole green count"
    return int(round(g))


def build_cases(pkg):
    scores = json.load(open(os.path.join(pkg, "results", "extension", "cohort-scores.json")))
    gens = {int(g["idx"]): g for g in map(json.loads, open(os.path.join(pkg, "results", "extension", "cohort-generations.jsonl")))}
    rows = {}
    for r in scores["rows"]:
        rows.setdefault(int(r["idx"]), {})[f"{r['attack']}@{r['rate']}"] = r
    cases = []
    for idx in sorted(rows):
        by = rows[idx]
        assert set(by) == {k for k, _ in CONDITIONS}, f"prompt {idx} lacks a condition"
        cond = {}
        for key, _ in CONDITIONS:
            r = by[key]
            # Unigram is scored over n tokens; K = 2 skips the first token, so n - 1.
            cond[key] = {"z_unigram": r["unigram_zu"], "z_k2": r["k2_zk"], "n_unigram": r["unigram_n"], "n_k2": r["k2_n"] - 1,
                         "green_unigram": green_count(r["unigram_zu"], r["unigram_n"]), "green_k2": green_count(r["k2_zk"], r["k2_n"] - 1)}
        cases.append({"idx": idx, "prompt": gens[idx]["prompt"], "text_unigram": gens[idx]["text"]["unigram"], "text_k2": gens[idx]["text"]["k2"],
                      "conditions": cond,
                      "chart": {"d_unigram": cond["swap@0.5"]["z_unigram"] - cond["retok@0.0"]["z_unigram"],
                                "d_k2": cond["swap@0.5"]["z_k2"] - cond["retok@0.0"]["z_k2"]}})
    return cases


def build(pkg):
    validations = [f for f in os.listdir(os.path.join(pkg, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(pkg, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(pkg, rel)) == digest, f"{rel} changed after {name}"
    assert json.load(open(os.path.join(pkg, "results", "rerun.json")))["matched"] is True, "clean rerun did not match"
    endpoints = json.load(open(os.path.join(pkg, "results", "extension", "endpoints.json")))
    claims = json.load(open(os.path.join(pkg, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "conditions": [{"key": k, "name": n} for k, n in CONDITIONS],
            "margin_z": endpoints["margin_z"],
            "cases": build_cases(pkg)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build(PKG)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
