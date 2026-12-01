# Findings

Paper: "Provable Robust Watermarking for AI-Generated Text" (Zhao, Ananth, Li, Wang), arXiv 2306.17439 v2, ICLR 2024. Mode: scaled down (GPT-2 small, 200-token continuations, 30 prompts), not the paper's setting. Plan and seal: PROTOCOL.md, results/freeze.json (sealed 2026-12-01 15:47:59, 15 files).

## Primary result

Under word swaps at rate 0.5 that keep every word and separator, the Unigram z-score of 30 GPT-2 small texts changed by a mean of -0.023 (95% bootstrap interval -0.058 to 0.000, SD 0.084) relative to the same text after a no-edit round trip. 27 of 30 texts did not change at all. The interval lies inside the margin fixed in the sealed protocol, plus or minus 0.25 z (1.8 green tokens in 200), so H1 is supported. Its half-width, 0.029, is inside the 0.10 precision floor set before the run.

Source: results/extension/endpoints.json, cohort prompts 300 to 329, none dropped. Evidence label: clean rerun.

## Control

Under the same swaps, the K = 2 watermark's z-score changed by a mean of -6.74 (95% interval -7.11 to -6.35); 0 of 30 texts kept their score. The upper bound is below -1.0, so the ordering check holds: in z-scores, the paper's ordering (Unigram above K = 2 under edits) shows at this scale.

The within-text control is the round trip itself. Decoding and re-tokenizing with no edit changed the Unigram z by a mean of -0.068 (95% interval -0.119 to -0.023; 16 of 30 unchanged) and the K = 2 z by -0.093 (-0.157 to -0.036; 18 of 30 unchanged). Every edit is compared with the round trip for that reason.

## Mechanism check and secondary measures

- H2: normalization alone (lowercase, keep only a to z and spaces) changed the Unigram z by a mean of -1.20 (95% interval -1.64 to -0.73, n = 30), below -0.25, so H2 holds by its z rule. Unigram AUC under normalization was still 1.000, so at 200 tokens this run shows no AUC loss for normalization to explain.
- AUC (plain text from the same prompt under the same attack as the negative class, 30 against 30): Unigram 1.000 in 9 of 9 conditions. K = 2 was 1.000 with no attack, after the round trip and under swaps at 0.1 and 0.3; 0.996 under swaps at 0.5; 0.998 under normalization alone and with swaps at 0.1; 0.884 (SE 0.045) and 0.779 (SE 0.060) under normalization followed by swaps at 0.3 and 0.5.
- Median Unigram z with no attack: 7.92 for watermarked text and -3.25 for plain text (n = 30 each). Not interpreted further.

## Validation and rerun

- Separately implemented local validation: validate/validate_extension.py imports none of the package's code. It recomputed the 5 paired endpoints and the AUC table from the raw outputs, passed 21 of 21 checks and rejected 7 of 7 planted corruptions (results/extension-validation.json). It did not recompute the K = 2 scores, or the swap and normalization scores, from token ids.
- Clean rerun: generation, scoring and analysis were rerun on the same machine with the same lockfile and matched exactly, 18,000 of 18,000 token ids and 270 of 270 score rows (results/rerun.json). Two earlier rerun attempts did not run: one was cancelled while queued and one never started.

## What failed

- The paper's AUC comparison was not reproduced. On the 30-prompt development slice, under swaps at 0.5, the Unigram minus K = 2 AUC gap was 0.013 (the tolerance asked for at least 0.05; the paper reports 0.279 on OpenGen and 0.276 on LFQA with LLaMA-7B), and K = 2 AUC was 0.987 (the tolerance asked for below 0.95). AUC saturates at 200 tokens with GPT-2 small. Tolerance items 1, 4 and 5 passed (BASELINE_FIDELITY.md). The ordering did show in z: under swaps at 0.5 the median watermarked z fell from 10.00 to 3.22 for K = 2 and moved from 8.20 to 8.06 for Unigram.
- The first primary design could not resolve H1: measured against the original ids, the swap effect on the development slice was -0.22 (SD 0.32), next to the -0.25 margin, because the no-edit round trip already changed the ids in 12 of 30 Unigram texts. The design changed before the seal to compare each edit with the round trip (results/discriminating-power.json, results/discriminating-power-v2.json).

## Limits

- Difference in setup: the paper reports Unigram AUC of 0.959 to 0.978 under random swaps (LLaMA-7B, Figures 2b and 4b), below its no-attack level. Here swaps alone left the Unigram score unchanged in 27 of 30 texts. This setup differs from the paper's in model and tokenizer (GPT-2 small, GPT-2 BPE), prompts (OpenGen-style, rebuilt from WikiText-103 validation), length (200 tokens) and the swap itself (written here, separators kept in place), and the paper's attack code is not released. So this run cannot say what produced the paper's swap AUC; it shows only that separator-preserving swaps do not move this detector's score here.
- The K = 2 watermark is a reimplementation with a 64-bit hash, not KGW+23's code, so K = 2 numbers describe the K = 2 rule, not that code.
- One normalization rule, one swap definition, 30 prompts, one machine. The rerun matched on the same machine and lockfile only.

## Unrun

- The paper's OpenGen and LFQA files: `cd private/upstream/Unigram-Watermark/data && bash download_data.sh` (read, not run).
- KGW+23's own code and WordNet synonym replacement: `git clone --depth 1 https://github.com/jwkirchenbauer/lm-watermarking.git private/upstream/lm-watermarking`.
- Deletion and replacement in the evaluation cohort (they ran only on the development slice), LLaMA-7B and GPT2-XL, and a rerun on a second machine: no command written.
- A novelty search for the hypothesis: skipped at quick depth.
