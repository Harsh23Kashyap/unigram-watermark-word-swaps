"""Compare the clean rerun (results/rerun/) with the sealed run (results/extension/) and write results/rerun.json.

Rule from PROTOCOL.md, Rerun tolerance, same machine and lockfile: token ids identical and every
endpoint identical. Applied here to every stored value: ids, texts, all 270 score rows, the AUC
table and endpoints.json. Excluded: per-prompt seconds and the absolute paths that name the run
directory.
--scoring-only compares results/rerun-scoring/ (score and analyze rerun from the sealed
generations) and writes results/rerun-scoring.json; generation is then not part of the rerun.
"""
import argparse
import gzip
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(PKG, "results", "extension")
R = os.path.join(PKG, "results", "rerun")
OUT = os.path.join(PKG, "results", "rerun.json")
EXCLUDED = {"seconds", "gen", "scores"}


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in EXCLUDED:
                continue
            if k not in a or k not in b:
                out.append(f"{path}.{k}: present in only one run")
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out)
    elif type(a) is not type(b) or a != b:
        out.append(f"{path}: {a!r} vs {b!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scoring-only", action="store_true")
    scoring_only = ap.parse_args().scoring_only
    run_dir, out = (R + "-scoring", OUT.replace("rerun.json", "rerun-scoring.json")) if scoring_only else (R, OUT)
    differences = []
    ga = [json.loads(line) for line in open(os.path.join(A, "cohort-generations.jsonl"))]
    gb = ga if scoring_only else [json.loads(line) for line in open(os.path.join(run_dir, "cohort-generations.jsonl"))]
    diff(ga, gb, "cohort-generations", differences)
    for name in ("cohort-scores.json", "endpoints.json"):
        diff(json.load(open(os.path.join(A, name))), json.load(open(os.path.join(run_dir, name))), name, differences)
    steps = ("score", "analyze") if scoring_only else ("generate", "score", "analyze")
    receipts = {n: json.load(gzip.open(os.path.join(run_dir, "receipts", f"{n}.json.gz"))) for n in steps}
    progress = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl"))]
    done = next((p for p in progress if p.get("event") == "done"), {})
    env_keys = next((p["env_keys"] for p in progress if p.get("event") == "env"), [])
    n_ids = sum(len(g["ids"][s]) for g in gb for s in g["ids"])
    record = {
        "label": "clean rerun",
        "environment": "same locked venv environment/.venv (uv.lock, no new build); python -B with PYTHONDONTWRITEBYTECODE=1 and an empty "
                       "PYTHONPYCACHEPREFIX, so no stored bytecode was read or written; HF_HOME, XDG_CACHE_HOME, TORCH_HOME and TMPDIR "
                       "in an empty scratch directory; Hugging Face offline; child environment limited to " + ", ".join(env_keys),
        "commands": [("cd . && python3 -B validate/rerun.py --scoring-only"
                      " (run directly, not behind prt heavy: model-free, under a minute)") if scoring_only else
                     ("cd ../../toolkit && python3 -m prt heavy -- python3 -B "
                      "./validate/rerun.py")]
                    + [" ".join(r["cmd"]) for r in receipts.values()]
                    + ["environment/.venv/bin/python -B validate/compare_rerun.py" + (" --scoring-only" if scoring_only else "")],
        "run_dir": os.path.relpath(run_dir, PKG),
        "scope": ("score and analyze rerun from the sealed generations; generation (token ids) not rerun"
                  if scoring_only else "generate, score and analyze, every method and control"),
        "steps": {n: {"returncode": r["returncode"], "seconds": r["seconds"]} for n, r in receipts.items()},
        "pyc_files_written": done.get("pyc_files_written"),
        "compared": ([] if scoring_only else ["cohort-generations[*].idx, prompt, ids.plain, ids.unigram, ids.k2, text.*"]) + [
                     "cohort-scores.json plan, n_texts, rows[*] (270 rows, every field), auc_table[*] (9 rows, every field)",
                     "endpoints.json every field (5 paired endpoints, ordering_holds, auc, verdict, normalization_explains_loss, margin_z)"],
        "excluded_fields": ["timings (cohort-generations[*].seconds, receipt seconds)",
                            "cohort-scores.json gen and endpoints.json scores (absolute paths naming the run directory)"],
        "tolerances": {"rule": "PROTOCOL.md Rerun tolerance, same machine and lockfile",
                       "token_ids": "not compared, generation not rerun" if scoring_only else "identical", "endpoints_and_scores": "identical (exact equality of stored values)"},
        "counts": {"prompts": len(gb), "token_ids_compared": 0 if scoring_only else n_ids, "score_rows": len(json.load(open(os.path.join(run_dir, "cohort-scores.json")))["rows"])},
        "matched": not differences and all(r["returncode"] == 0 for r in receipts.values()),
        "differences": differences[:50],
        "n_differences": len(differences),
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"wrote {out}: matched {record['matched']}, {len(differences)} differences")


if __name__ == "__main__":
    main()
