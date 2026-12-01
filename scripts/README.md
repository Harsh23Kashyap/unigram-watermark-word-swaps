# scripts

Run from the package folder with the locked environment (`environment/.venv/bin/python`). Generation is heavy: on the machine used here it went through the toolkit's heavy-job lock.

- `generate.py --start N --count M --out FILE`: plain, Unigram and K = 2 continuations of 200 tokens for prompts N to N + M - 1.
- `score.py --gen FILE --plan extension --out FILE`: z-scores under every attack for both detectors, plus the AUC table.
- `analyze.py --scores FILE --out FILE`: the primary endpoint, the ordering check and H2, with the decision rule from PROTOCOL.md.
- `power_check.py`: the discriminating-power check on the development slice, run before the seal.
- `run_baseline.py`: development slice (prompts 0 to 29), generate then score, one gzip receipt per step.
- `run_extension.py`: the sealed evaluation run (prompts 300 to 329). It checks the seal first and refuses to overwrite results.
- `_paths.py`: model, data and import paths.

Every script imports `prt.integrity` from the toolkit at `../../toolkit` (seal check, receipts, write-once outputs).
