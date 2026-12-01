# Claims

Every sentence and number meant for the site or the email, with its evidence label and source. Values are in claims.json, which the claims scan reads.

## C1 (clean rerun)

Under word swaps at rate 0.5 that keep every word and separator, the Unigram z-score of 30 GPT-2 small texts changed by a mean of -0.023 (95% interval -0.058 to 0.000) relative to the same text after a no-edit round trip; 27 of 30 did not change at all.

Evidence: `results/extension/endpoints.json#/primary_unigram_swap05_minus_retok/mean`; `results/extension/endpoints.json#/primary_unigram_swap05_minus_retok/ci95`; `results/extension/endpoints.json#/primary_unigram_swap05_minus_retok/n`; `results/extension/endpoints.json#/primary_unigram_swap05_minus_retok/share_exactly_zero`; `results/rerun.json#/matched`

## C2 (clean rerun)

That interval lies inside the margin fixed in the sealed protocol, plus or minus 0.25 z (1.8 green tokens in 200), so the primary hypothesis is supported; its half-width, 0.029, is inside the 0.10 precision floor.

Evidence: `results/extension/endpoints.json#/margin_z`; `results/extension/endpoints.json#/verdict`; `results/discriminating-power-v2.json#/precision_floor_ci_halfwidth`; `PROTOCOL.md#analysis-plan`

## C3 (clean rerun)

Under the same swaps, the K = 2 watermark's z-score changed by a mean of -6.74 (95% interval -7.11 to -6.35), and 0 of 30 texts kept their score.

Evidence: `results/extension/endpoints.json#/ordering_k2_swap05_minus_retok/mean`; `results/extension/endpoints.json#/ordering_k2_swap05_minus_retok/ci95`; `results/extension/endpoints.json#/ordering_k2_swap05_minus_retok/share_exactly_zero`; `results/extension/endpoints.json#/ordering_holds`

## C4 (clean rerun)

Decoding and re-tokenizing with no edit changed the Unigram z by a mean of -0.068 (95% interval -0.119 to -0.023; 16 of 30 unchanged) and the K = 2 z by -0.093 (-0.157 to -0.036; 18 of 30 unchanged), so every edit is compared with that round trip.

Evidence: `results/extension/endpoints.json#/round_trip_unigram_retok_minus_none`; `results/extension/endpoints.json#/round_trip_k2_retok_minus_none`

## C5 (clean rerun)

Normalization alone (lowercase, keep only a to z and spaces) changed the Unigram z by a mean of -1.20 (95% interval -1.64 to -0.73, n = 30), but Unigram AUC under normalization stayed at 1.000.

Evidence: `results/extension/endpoints.json#/mechanism_unigram_norm_minus_retok`; `results/extension/endpoints.json#/auc/norm@0.0/unigram`

## C6 (clean rerun)

Unigram AUC was 1.000 in 9 of 9 attack conditions; K = 2 AUC was 0.996 under swaps at 0.5 and fell to 0.884 (SE 0.045) and 0.779 (SE 0.060) only when normalization was followed by swaps at 0.3 and 0.5.

Evidence: `results/extension/cohort-scores.json#/auc_table`; `results/extension/endpoints.json#/auc`

## C7 (actual local execution)

On a 30-prompt development slice the paper's AUC comparison was not reproduced: under swaps at 0.5 the Unigram minus K = 2 AUC gap was 0.013, against 0.279 (OpenGen) and 0.276 (LFQA) in the paper with LLaMA-7B, because AUC saturates at 200 tokens with GPT-2 small.

Evidence: `BASELINE_FIDELITY.md#verdict`; `BASELINE_FIDELITY.md#reported`; `results/baseline/dev-scores.json`; `results/discriminating-power-v2.json#/ordering_auc_swap05/diff`

## C8 (actual local execution)

In the same slice the ordering showed in z-scores: under swaps at 0.5 the median watermarked z fell from 10.00 to 3.22 for K = 2 and moved from 8.20 to 8.06 for Unigram.

Evidence: `BASELINE_FIDELITY.md#verdict`; `results/baseline/dev-scores.json`

## C9 (separately implemented local validation)

A separately written validator that imports none of the package's code recomputed the 5 paired endpoints and the AUC table from the raw outputs, passed 21 of 21 checks and rejected 7 of 7 planted corruptions; it did not recompute the K = 2, swap or normalization scores from token ids.

Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`; `results/extension-validation.json#/not_checked`

## C10 (clean rerun)

A clean rerun on the same machine and lockfile regenerated all 30 prompts and matched exactly: 18,000 of 18,000 token ids and 270 of 270 score rows.

Evidence: `results/rerun.json#/matched`; `results/rerun.json#/counts/token_ids_compared`; `results/rerun.json#/counts/score_rows`; `results/rerun.json#/n_differences`

## C11 (actual local execution)

The paper reports Unigram AUC of 0.959 to 0.978 under random swaps with LLaMA-7B; this setup differs in model, tokenizer, prompts, length and swap code, and the paper's attack code is not released, so where that loss comes from was not tested here.

Evidence: `PROTOCOL.md#question`; `PROTOCOL.md#validation-scope`; `BASELINE_FIDELITY.md#ours`

## C12 (unrun)

Not run: the paper's OpenGen and LFQA files, LLaMA-7B and GPT2-XL, synonym replacement, KGW+23's own code, deletion and replacement on the evaluation prompts, and a rerun on a second machine.

Evidence: `PROTOCOL.md#unrun`; `CONTINUATION.md`

C11 is a difference in setup, not a headline: it belongs in methods and limits only (LOCAL_STATUS.json sets sensitive_finding).
