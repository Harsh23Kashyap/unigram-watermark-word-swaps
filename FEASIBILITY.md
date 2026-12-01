# Feasibility

Checked 2026-12-01 on an Apple M4 Pro laptop (14 cores, 48 GiB memory), CPU only, no GPU or MPS used.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| Python | 3.11.15 | Homebrew python@3.11, chosen by uv from `requires-python = "==3.11.*"` |
| torch | 2.15.0 | wheel, pinned in environment/uv.lock |
| transformers | 5.24.1 | wheel, pinned |
| tokenizers | 0.23.3 | wheel, pinned |
| safetensors | 0.8.0 | wheel, pinned |
| numpy | 2.4.6 | wheel, pinned |
| scipy | 1.17.1 | wheel, pinned |
| pyarrow | 26.0.1 | wheel, pinned |
| pytest | 9.2.0 | wheel, pinned |

The lockfile resolves 64 packages (environment/uv.lock). No package was built from source.

## Install commands used

```
cd environment
uv lock
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen
```

Logs: results/logs/uv-lock.log, results/logs/uv-sync.log (exit 0).

## Inputs

Pinned in environment/inputs.lock.json with URL, byte count and SHA-256 for each file:

- GPT-2 small, openai-community/gpt2 at revision 607a30d783dfa663caf39e06633721c8d4cfcd7e: model.safetensors (548,105,171 bytes) plus tokenizer and config files. Loaded with `use_safetensors=True`; no remote code.
- WikiText-103 raw validation split, Salesforce/wikitext at revision b08601e04326c79dfdd32d625aee71d232d685c3 (657,209 bytes, one parquet file).
- Both sit in the package's own `cache/` folder (excluded from manifests), not the shared cache: the shared cache measured 15 GB with `du -sh` on 2026-12-01, which is its cap.

Not used: the OpenGen and LFQA files on Google Drive. `data/download_data.sh` was read and not run; prompts are rebuilt from WikiText-103 validation instead (BASELINE_FIDELITY.md, Ours).

## Preflight

| Check | Result | Evidence |
|---|---|---|
| Unit and runner tests | 21 of 21 passed (last run just before the seal) | `environment/.venv/bin/python -m pytest -q tests` |
| Unigram green list equals the authors' `gptwm.py` list for key 0, vocabulary 50,257 | pass (test_unigram_mask_matches_upstream) | tests/test_wm.py |
| Prompt pool | 814 OpenGen-style prompts (paragraphs of at least 600 characters and at least 4 sentences) | `wm.opengen_prompts` |
| Generation time, 3 continuations of 200 tokens per prompt | 8.0 s and 7.2 s for prompts 0 and 1 | results/preflight/preflight-generate.log, run through `prt heavy` |
| Projected cost | about 7.5 s per prompt, so 100 prompts take about 13 minutes; scoring is model-free and takes seconds | from the preflight |
| Disk | package cache 532 MB, whole package 1.5 GB including the .venv, under the 3 GB limit | `du -sh` on 2026-12-01 |
