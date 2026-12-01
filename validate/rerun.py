"""Clean rerun of the three sealed extension steps into results/rerun/.

Same locked venv (environment/.venv, no rebuild). Bytecode is neither read nor written
(PYTHONDONTWRITEBYTECODE plus an empty PYTHONPYCACHEPREFIX, so stale __pycache__ files are
ignored), Hugging Face and other caches point at an empty scratch directory, the hub is
offline, and the child processes get a minimal environment with no credentials.
--scoring-only reruns score and analyze from the sealed generations into results/rerun-scoring/.
"""
import argparse
import os
import shutil
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
from prt.integrity import append_progress, check_seal, run_with_receipt  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
COHORT_START, COHORT_COUNT = 300, 30


def clean_env(scratch):
    keep = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "LC_ALL", "USER") if k in os.environ}
    return {**keep, "TMPDIR": os.path.join(scratch, "tmp"), "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPYCACHEPREFIX": os.path.join(scratch, "pycache"), "PYTHONNOUSERSITE": "1",
            "HF_HOME": os.path.join(scratch, "hf"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
            "HF_DATASETS_OFFLINE": "1", "XDG_CACHE_HOME": os.path.join(scratch, "xdg"),
            "TORCH_HOME": os.path.join(scratch, "torch"), "TOKENIZERS_PARALLELISM": "false"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scoring-only", action="store_true")
    scoring_only = ap.parse_args().scoring_only
    out = OUT + "-scoring" if scoring_only else OUT
    changed = check_seal(PKG)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    os.makedirs(os.path.join(out, "receipts"))
    scratch = tempfile.mkdtemp(prefix="study037-rerun-")
    os.makedirs(os.path.join(scratch, "tmp"))
    env = clean_env(scratch)
    progress = os.path.join(out, "progress.jsonl")
    gen = os.path.join(PKG, "results", "extension", "cohort-generations.jsonl") if scoring_only else os.path.join(out, "cohort-generations.jsonl")
    scores = os.path.join(out, "cohort-scores.json")
    endpoints = os.path.join(out, "endpoints.json")
    script = lambda name: os.path.join(PKG, "scripts", name)
    steps = [("generate", [PY, "-B", script("generate.py"), "--start", str(COHORT_START), "--count", str(COHORT_COUNT), "--out", gen], ()),
             ("score", [PY, "-B", script("score.py"), "--gen", gen, "--plan", "extension", "--out", scores], (gen,)),
             ("analyze", [PY, "-B", script("analyze.py"), "--scores", scores, "--out", endpoints], (scores,))][int(scoring_only):]
    append_progress(progress, {"event": "env", "env_keys": sorted(env), "scratch": scratch})
    code = 0
    for name, cmd, inputs in steps:
        append_progress(progress, {"step": name, "event": "start"})
        rec = run_with_receipt(cmd, os.path.join(out, "receipts", f"{name}.json.gz"), cwd=PKG, timeout=7200, env=env, inputs=inputs)
        append_progress(progress, {"step": name, "event": "end", "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            code = rec["returncode"] if rec["returncode"] is not None else -1
            break
    leftover = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(scratch, "pycache")) for f in fs]
    append_progress(progress, {"event": "done", "exit_code": code, "pyc_files_written": len(leftover)})
    shutil.rmtree(scratch, ignore_errors=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
