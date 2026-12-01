# Exposure ledger

What was generated, scored or looked at before the seal. Prompt indices follow `wm.opengen_prompts` (814 prompts).

| When (2026-12-01) | Prompts | What | Output |
|---|---|---|---|
| 15:31 | 0 to 1 | preflight generation, 3 continuations each, timing only | results/preflight/gen-2.jsonl |
| 15:32 to 15:41 | 0 to 29 | baseline generation and scoring, plan `baseline` | results/baseline/ |
| 15:42 | 0 to 29 | discriminating-power check, plan `extension` without the round trip | results/power/dev-scores-extension.json, results/discriminating-power.json |
| 15:44 to 15:46 | 0 to 29 | discriminating-power check after the design change, plan `extension` with the round trip | results/power/dev-scores-extension-v2.json, results/discriminating-power-v2.json, results/power/round-trip-dev.json |
| any time | 700 onward | words of the human continuations, used only as the replacement pool in the baseline | none kept |

Not generated, scored or viewed before the seal: prompts 300 to 329 (the evaluation cohort). Prompt text for indices 30 and above was never printed; only index 0 was printed, in the preflight count check.
