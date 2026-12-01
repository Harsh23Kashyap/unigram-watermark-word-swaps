# src

`wm.py`: the Unigram (K = 1) and K = 2 green-list watermarks, the word-level edit attacks (swap, delete, replace, normalization), z-scores and ROC AUC. The Unigram green list uses the same construction as the authors' gptwm.py at commit b96cdb4 (MIT), checked by `tests/test_wm.py`. The K = 2 rule is a reimplementation with a 64-bit hash.

It is imported by the scripts in `scripts/`; it has no command line of its own. Run its tests from the package folder with `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`.
