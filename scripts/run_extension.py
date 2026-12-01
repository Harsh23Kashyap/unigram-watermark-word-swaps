"""Sealed extension run on the evaluation cohort. Checks the seal first and never overwrites results."""
import json
import os
import sys

import _paths
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt

COHORT_START = 300
COHORT_COUNT = 30
OUT = os.path.join(_paths.PKG, "results", "extension")
SEAL = os.path.join(_paths.PKG, "results", "freeze.json")
PY = sys.executable


def preflight(pkg=_paths.PKG, out=OUT, seal=SEAL):
    if not os.path.exists(seal):
        return "no seal at results/freeze.json"
    changed = check_seal(pkg)
    if changed:
        return "seal check failed: " + "; ".join(changed)
    if os.path.exists(out):
        return f"refusing to overwrite {out}"
    return None


def main(count):
    problem = preflight()
    if problem:
        sys.exit(problem)
    os.makedirs(os.path.join(OUT, "receipts"))
    progress = os.path.join(OUT, "progress.jsonl")
    gen = os.path.join(OUT, "cohort-generations.jsonl")
    scores = os.path.join(OUT, "cohort-scores.json")
    endpoints = os.path.join(OUT, "endpoints.json")
    script = lambda name: os.path.join(_paths.PKG, "scripts", name)
    steps = [("generate", [PY, script("generate.py"), "--start", str(COHORT_START), "--count", str(count), "--out", gen], ()),
             ("score", [PY, script("score.py"), "--gen", gen, "--plan", "extension", "--out", scores], (gen,)),
             ("analyze", [PY, script("analyze.py"), "--scores", scores, "--out", endpoints], (scores,))]
    exit_code = 0
    for name, cmd, inputs in steps:
        append_progress(progress, {"step": name, "event": "start"})
        rec = run_with_receipt(cmd, os.path.join(OUT, "receipts", f"{name}.json.gz"), timeout=7200, inputs=inputs)
        append_progress(progress, {"step": name, "event": "end", "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            exit_code = rec["returncode"] if rec["returncode"] is not None else -1
            break
    outputs = [os.path.relpath(p, _paths.PKG) for p in (gen, scores, endpoints) if os.path.exists(p)]
    with open_new(os.path.join(_paths.PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": exit_code, "failure_kept": exit_code != 0, "cohort_start": COHORT_START,
                   "cohort_count": count, "outputs": outputs}, f, indent=1)
    sys.exit(exit_code)


if __name__ == "__main__":
    main(COHORT_COUNT)
