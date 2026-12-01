# tests

21 tests for `src/wm.py` and the run drivers: the green list against the authors' gptwm.py (skipped when their code is not at `private/upstream/Unigram-Watermark`), the attacks, z-scores, AUC and bootstrap, and the drivers' refusal to run without a valid seal or over existing results.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`. Result on 1 Dec: 21 passed in 3.24 s. `conftest.py` adds `src/`, `scripts/` and the toolkit at `../../toolkit` to the import path.
