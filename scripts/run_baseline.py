"""Baseline on the development slice (prompts 0 to 29): generate, then score, each call with a gzip receipt."""
import json
import os
import sys

import _paths
from prt.integrity import append_progress, open_new, run_with_receipt

OUT = os.path.join(_paths.PKG, "results", "baseline")
PY = sys.executable


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(os.path.join(OUT, "receipts"))
    progress = os.path.join(OUT, "progress.jsonl")
    gen = os.path.join(OUT, "dev-generations.jsonl")
    score = os.path.join(OUT, "dev-scores.json")
    steps = [("generate", [PY, os.path.join(_paths.PKG, "scripts", "generate.py"), "--start", "0", "--count", "30", "--out", gen], ()),
             ("score", [PY, os.path.join(_paths.PKG, "scripts", "score.py"), "--gen", gen, "--plan", "baseline", "--out", score], (gen,))]
    for name, cmd, inputs in steps:
        append_progress(progress, {"step": name, "event": "start"})
        rec = run_with_receipt(cmd, os.path.join(OUT, "receipts", f"{name}.json.gz"), timeout=3600, inputs=inputs)
        append_progress(progress, {"step": name, "event": "end", "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            sys.exit(f"{name} failed; receipt kept")
    with open_new(os.path.join(OUT, "run.json")) as f:
        json.dump({"slice": "development, prompts 0 to 29", "outputs": [gen, score]}, f, indent=1)


if __name__ == "__main__":
    main()
