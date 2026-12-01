# Protocol: do word swaps move the Unigram-Watermark score?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 and sealed in results/freeze.json together with the runner, analysis and test files and the lockfiles. Before the seal, only the development slice (prompts 0 to 29) was generated and scored: for the baseline (BASELINE_FIDELITY.md) and for two discriminating-power checks (results/discriminating-power.json, then results/discriminating-power-v2.json after the design change below). No evaluation-cohort prompt has been generated (results/exposure-ledger.md).

Design change before the seal, from the development slice: (1) AUC is saturated at 200 tokens, Unigram 1.000 in 10 of 10 baseline conditions and K = 2 at least 0.972, so AUC cannot show the paper's ordering here and is a secondary measure only; (2) decoding a text and re-tokenizing it with no edit already changes the token ids in 12 of 30 Unigram texts and lowers the Unigram z by 0.14 on average (SD 0.27). Measured against the original ids, the swap effect at 0.5 was -0.22 (SD 0.32), next to the -0.25 margin, so the first design could not resolve H1. Every edit is now compared with the same text after a no-edit round trip.

## Question

The paper reports Unigram AUC of 0.959 to 0.978 under random swap (Figures 2b and 4b), below its no-attack level, and does not say why. Does a word swap that keeps every word and every separator lower the Unigram z-score, or does a sub-1.0 swap AUC need another cause, such as text normalization applied along with the swaps?

## Hypothesis

Mechanism: the Unigram z-score counts green tokens over the token multiset, so an edit moves it only by changing which tokens are present. Separator-preserving word swaps change token identities only where a word moves to or from the start of the text or of a line. Normalization (lowercase, keep only a to z and spaces) changes token identities across the whole text.

- H1 (primary): under swap at rate 0.5, the paired mean change in Unigram z relative to the no-edit round trip is within plus or minus 0.25.
- H2 (mechanism check): under normalization alone, the paired mean change in Unigram z relative to the round trip is below -0.25.
- Ordering check: under swap at 0.5, the K = 2 z falls by more than 1.0 relative to the round trip (95% interval below -1.0). AUC is not part of this check because it is saturated at 200 tokens (Analysis plan).

## Data

- Prompts: OpenGen-style, rebuilt from WikiText-103 raw validation (Salesforce/wikitext revision b08601e, SHA-256 in environment/inputs.lock.json): the first 2 sentences of each paragraph with at least 600 characters and at least 4 sentences, in file order (814 prompts, `wm.opengen_prompts`).
- Model: GPT-2 small, openai-community/gpt2 revision 607a30d, safetensors, CPU.
- Texts: for each prompt, 3 continuations of exactly 200 tokens in one batch: plain, Unigram (gamma 0.5, delta 2.0, key 0) and K = 2 (gamma 0.5, delta 2.0).

## Evaluation cohort

Rule fixed now: prompts with index 300 to 329 in `wm.opengen_prompts` order, 30 prompts (`COHORT_START` and `COHORT_COUNT` in scripts/run_extension.py). The size comes from the discriminating-power check (Analysis plan). The cohort is disjoint from the development slice (0 to 29) and from the replacement-word pool (700 onward). No prompt or text is dropped after generation; every generated text is scored.

## Methods

- Generation: `scripts/generate.py`, own sampling loop with nucleus top_p 0.9 at temperature 1, end of text blocked, torch generator seeded with 1000 + prompt index, 4 CPU threads.
- Attacks (`score.py`, plan `extension`): none (original ids); round trip (decode, then re-tokenize, no edit); swap at 0.1, 0.3, 0.5; normalization alone; normalization then swap at 0.1, 0.3, 0.5. A swap exchanges int(rate x words) random pairs of words and leaves separators in place. Each attack draws from `random.Random("<prompt index>|<source>|<attack>|<rate>")`.
- Scoring: re-tokenize the edited text with the GPT-2 tokenizer; the Unigram z counts all tokens; the K = 2 z skips the first token, whose context is the hidden prompt.
- Analysis: `scripts/analyze.py` computes the endpoints and the verdict below; `scripts/run_extension.py` runs the three steps, each with a gzip receipt, after checking the seal.

## Control

- Within text: the same watermarked text after a no-edit round trip (paired difference), which removes text-to-text variation in z and the round-trip change itself.
- Between methods: the K = 2 watermark under identical attacks, the baseline the paper compares against, with the same prompts, seeds, length and decoding.
- For AUC, the negative class is the plain text from the same prompt under the same attack, scored by the same detector.

## Primary endpoint

Mean over the 30 Unigram-watermarked texts of z(swap at 0.5) minus z(round trip), with a 95% percentile bootstrap interval. Numerical target for H1: the interval lies inside [-0.25, 0.25].

## Analysis plan

- Independent unit: the prompt. Each prompt contributes one Unigram text, one K = 2 text and one plain text; no further clustering.
- Equivalence margin for a tie with zero: plus or minus 0.25 z, which is 1.8 green tokens at n = 200.
- Minimum detectable effect and sample size: the cohort is the smallest N that gives a 95% interval half-width of at most 0.10 on the primary endpoint, using the development-slice standard deviation: N = ceil((1.96 x SD / 0.10)^2), raised where needed so that the mechanism and ordering checks clear their thresholds at the development-slice means, with a floor of 30 prompts, because the development differences are skewed (21 of 30 exactly zero) and a percentile bootstrap on fewer than 30 such values is unstable. Development values (results/discriminating-power-v2.json, n = 30): primary mean -0.084, SD 0.190, N needed 14; mechanism mean -3.05, SD 2.53, N needed 4; ordering mean -6.22, SD 1.50, N needed 1. Cohort: 30 prompts. The AUC gap under swap at 0.5 was 0.013 with a standard error of 0.015, so AUC does not enter any check.
- Discordant-pair floor: not applicable to a continuous paired endpoint. Reported instead: the share of texts whose Unigram z does not change at all under swap at 0.5.
- Method: percentile bootstrap of the mean, 10,000 resamples, seed 20261201 (`wm.bootstrap_mean_ci`).
- Seeds: generation 1000 + prompt index; attacks as in Methods; bootstrap 20261201.
- Verdict rule (`analyze.py`): if the ordering check fails, inconclusive. Otherwise H1 supported if the interval is inside the margin, refuted if the interval is below -0.25, inconclusive if it crosses a margin boundary. H2 holds if its interval is below -0.25.

## Secondary measures

- AUC of each detector under each extension attack, with Hanley and McNeil standard errors.
- Paired Unigram z change under normalization alone and under normalization then swap at 0.1, 0.3 and 0.5, each relative to the round trip.
- Round-trip change (round trip minus original ids) for both detectors.
- Paired K = 2 z change under swap at each rate.
- Median z of watermarked and plain text per attack.

## Costs

Generation took 7.2 s and 8.0 s per prompt in the preflight and up to 51 s per prompt in the baseline while the machine's load average was 190. 30 prompts therefore take about 4 to 26 minutes of CPU time behind `prt heavy`. Scoring and analysis are model-free and take under a minute. No paid service, GPU or network access is used.

## Rerun tolerance

- Same machine and lockfile: generated token ids identical, every endpoint identical to the last printed digit.
- Different machine with the same lockfile: primary mean within 0.05 z, AUC within 0.02, and the same verdict class for H1, H2 and the ordering check. Timings are excluded.

## Failure handling

- The runner refuses to start without an intact seal and refuses to write into an existing results/extension/ directory.
- A failed step keeps its receipt and partial outputs; results/extension-run.json records the exit code with `failure_kept`.
- Nothing is retried into the same directory. A correction is written as AMENDMENT-1.md with a new run directory, and the first attempt stays on disk.
- Endpoints are computed only on a complete cohort; a partial cohort is reported as a failed run, not analysed.

## Validation scope

- Covers: GPT-2 small, 200-token continuations, OpenGen-style prompts, word swaps that keep separators, one normalization rule, and the two detectors as implemented here.
- Does not cover: the paper's own attack code (not released), LLaMA-7B or GPT2-XL, LFQA, synonym replacement, or deletion. A result here cannot show what the paper's code did; it can only show whether the mechanism allows swaps alone to produce the reported loss.
- The K = 2 watermark is a reimplementation with a different hash from KGW+23's code, so K = 2 numbers are about the K = 2 rule, not that code.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- OpenGen and LFQA files from Google Drive: `cd private/upstream/Unigram-Watermark/data && bash download_data.sh` (read, not run).
- WordNet synonym replacement and a comparison against KGW+23's own code: `git clone --depth 1 https://github.com/jwkirchenbauer/lm-watermarking.git private/upstream/lm-watermarking`.
