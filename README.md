# Unigram watermark under word swaps: a small GPT-2 study

An independent study of "Provable Robust Watermarking for AI-Generated Text" (Xuandong Zhao, Prabhanjan Ananth, Lei Li and Yu-Xiang Wang, ICLR 2024, arXiv 2306.17439 v2). It reproduces the paper's edit-attack comparison at small scale and tests one question the paper leaves open. A static site shows the results, with an application that opens the saved texts.

## The question

The Unigram watermark uses one fixed green list for the whole text (K = 1). Do word swaps that keep every word and every separator in place change its z-score, and does a K = 2 watermark under the same swaps lose more?

## The finding

- Under word swaps at rate 0.5 that keep every word and separator, the Unigram z-score of 30 GPT-2 small texts changed by a mean of -0.023 (95% bootstrap interval -0.058 to 0.000) relative to the same text after a no-edit round trip; 27 of 30 did not change at all. The interval lies inside the margin fixed in the sealed protocol, plus or minus 0.25 z.
- Control: under the same swaps, the K = 2 watermark's z-score changed by a mean of -6.74 (95% interval -7.11 to -6.35), and 0 of 30 texts kept their score.
- The round trip (decode, then re-tokenize, no edit) is the within-text control: it changed the Unigram z by a mean of -0.068 (16 of 30 unchanged) and the K = 2 z by -0.093 (18 of 30 unchanged).
- Normalization alone (lowercase, keep only a to z and spaces) changed the Unigram z by a mean of -1.20 (95% interval -1.64 to -0.73, n = 30), but Unigram AUC stayed at 1.000.

Details and every number's source: FINDINGS.md, CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced (scaled down): the paper's edit-attack comparison of Unigram against a K = 2 watermark, with GPT-2 small (openai-community/gpt2) in place of LLaMA-7B, OpenGen-style prompts rebuilt from WikiText-103 validation and 200-token continuations. On a 30-prompt development slice the AUC comparison was not reproduced: under swaps at 0.5 the Unigram minus K = 2 AUC gap was 0.013, against 0.279 (OpenGen) and 0.276 (LFQA) in the paper, because AUC saturates at 200 tokens with GPT-2 small. The ordering showed in z-scores (BASELINE_FIDELITY.md).
- Extended and measured: the question above, on 30 evaluation prompts (300 to 329) generated only after the protocol was sealed (PROTOCOL.md, results/freeze.json).
- Application: the site at website/ opens any of the 30 evaluation texts, shows which tokens count as green, compares two attack conditions and exports the comparison as JSON that website/tools/check_export.py can check.

## How to run it

Requirements: macOS or Linux, uv 0.11 or later, Python 3.11, Node.js with npm, about 1 GB of free disk, CPU only. All commands run from this folder.

1. Environment: `cd environment && UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen && cd ..`
2. Inputs: download GPT-2 small and the WikiText-103 validation file into `cache/` and compare their SHA-256 with `environment/inputs.lock.json` (commands in environment/README.md).
3. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (21 passed on 1 Dec; the test against the authors' green list is skipped when their code is not at `private/upstream/Unigram-Watermark`).
4. Validator on the saved outputs: `environment/.venv/bin/python -B validate/validate_extension.py --dry` (prints the record instead of writing it).
5. Rerun: `python3 -B validate/rerun.py` writes generation, scores and endpoints into `results/rerun/` (it refuses an existing folder), then `environment/.venv/bin/python -B validate/compare_rerun.py` compares them with the sealed run. Generation took 240 s on the machine used here at low load and 1,142 s under heavy load.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` serves `dist/` on 127.0.0.1. Set `SITE_BASE` before building to serve under a sub-path.

The scripts, the tests and validate/rerun.py import `prt.integrity` (seal check, run receipts, write-once outputs) from a harness expected at `../../toolkit`. That harness is not part of this folder, so steps 3 and 5 stop at import without it. Steps 4 and 6 do not need it, but they read raw run records under results/ (among them results/extension/endpoints.json, results/extension/cohort-scores.json and results/rerun.json). Records that contain local file paths are left out of the public copy of this folder, and there steps 4 to 6 cannot run; the built site in website/dist/ is included.

## Evidence labels

Each claim in claims.json carries one label: `clean rerun` (C1 to C6, C10: the sealed run was regenerated on the same machine and lockfile and matched exactly, 18,000 of 18,000 token ids and 270 of 270 score rows), `actual local execution` (C7, C8, C11), `separately implemented local validation` (C9: a validator that imports none of this code passed 21 of 21 checks and rejected 7 of 7 planted corruptions) and `unrun` (C12). The site was `locally QA checked` (41 of 41 checks in qa/qa-report.json).

## Limits

- One model (GPT-2 small), one tokenizer, one swap definition, one normalization rule, 30 prompts and one machine. The rerun matched on the same machine and lockfile only.
- The K = 2 watermark is a reimplementation with a 64-bit hash, not KGW+23's code, so K = 2 numbers describe the K = 2 rule, not that code.
- The paper reports Unigram AUC of 0.959 to 0.978 under random swaps with LLaMA-7B. This setup differs in model, tokenizer, prompts, length and swap code, and the paper's attack code is not released, so where that loss comes from was not tested here.
- Not run: the paper's OpenGen and LFQA files, LLaMA-7B and GPT2-XL, synonym replacement, KGW+23's own code, deletion and replacement on the evaluation prompts, a rerun on a second machine and a novelty search.

## Licenses and credits

- Code in this folder: MIT (LICENSE). Data, models and their licenses: DATA_AND_LICENSES.md. Third-party notices: THIRD_PARTY_NOTICES.md.
- The Unigram green list follows the construction in the authors' gptwm.py (https://github.com/XuandongZhao/Unigram-Watermark, commit b96cdb4, MIT).
- GPT-2 small by OpenAI (MIT, model card). WikiText-103 by Salesforce (CC BY-SA 3.0 and GFDL, dataset card); the prompts and generated continuations in results/ start from WikiText-103 lines.

Built by Harsh Kashyap. An independent study of "Provable Robust Watermarking for AI-Generated Text"; not affiliated with or endorsed by its authors.
