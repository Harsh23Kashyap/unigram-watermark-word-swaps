# validate

- `validate_extension.py`: a validator written from the raw outputs, PROTOCOL.md and the detector definition in the authors' gptwm.py (MIT). It imports nothing from `src/` or `scripts/`, recomputes the endpoints and the AUC table, checks the hashes and runs 7 planted corruptions. Run: `environment/.venv/bin/python -B validate/validate_extension.py` (writes `results/extension-validation.json` and refuses an existing one) or add `--dry` to print the record. Saved result: passed, 21 of 21 checks, 7 of 7 corruptions rejected.
- `rerun.py`: the clean rerun of generate, score and analyze into `results/rerun/`, with bytecode off, empty caches, the hub offline and a minimal child environment. `--scoring-only` reruns score and analyze from the sealed generations into `results/rerun-scoring/`. It refuses an existing output folder.
- `compare_rerun.py`: compares the rerun with the sealed run and writes `results/rerun.json` (or `results/rerun-scoring.json` with `--scoring-only`). Saved result: matched, 0 differences, 18,000 of 18,000 token ids.

Run all three from the package folder. `rerun.py` imports `prt.integrity` from the toolkit at `../../toolkit`.
