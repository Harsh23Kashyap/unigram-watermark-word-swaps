# Environment setup on a fresh machine

Requirements: macOS or Linux, uv 0.11 or later, Python 3.11 available to uv, about 1 GB of free disk. CPU only.

1. Create the environment from the lockfile:

   ```
   cd environment
   UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen
   ```

2. Download the pinned inputs into the package's `cache/` folder. Each URL, size and SHA-256 is in `inputs.lock.json`:

   ```
   mkdir -p ../cache/models/gpt2 ../cache/data
   python3 -c "import json; [print(v['url'], k) for k, v in json.load(open('inputs.lock.json'))['files'].items()]" |
     while read url path; do curl -sSfL -o "../$path" "$url"; done
   shasum -a 256 ../cache/models/gpt2/* ../cache/data/*
   ```

   Compare the hashes with `inputs.lock.json` before running anything.

3. Run the tests from the package root:

   ```
   environment/.venv/bin/python -m pytest -q tests
   ```

   `test_unigram_mask_matches_upstream` needs the authors' code at `private/upstream/Unigram-Watermark` (commit b96cdb4) and is skipped without it.

4. Heavy commands (generation) go through the toolkit lock, for example:

   ```
   cd ../../../toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_baseline.py
   ```

No credentials, API keys or network services are needed after the downloads.
