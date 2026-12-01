# Baseline fidelity: Unigram-Watermark against K = 2 under word edits

Reported, Ours and Tolerance were written on 2026-12-01 at 15:32:10 (file creation time), before the baseline started at 15:32:22. Verdict was added after the run.

## Reported

- Figure 4b (OpenGen, LLaMA-7B), ROC AUC, K = 2 baseline (KGW+23) then Unigram, read from the plot legend:
  - replace 0.1: 0.896, 0.923; 0.3: 0.842, 0.877; 0.5: 0.789, 0.861
  - delete 0.1: 0.929, 0.959; 0.3: 0.879, 0.951; 0.5: 0.817, 0.956
  - swap 0.1: 0.855, 0.959; 0.3: 0.773, 0.963; 0.5: 0.688, 0.967
- Figure 2b (LFQA, LLaMA-7B) shows the same ordering: Unigram above K = 2 in all 9 of 9 settings.
- Figure 1a: watermarked Unigram z-scores sit above the threshold z = 6.0, un-watermarked and human text sit near 0 (medians read from the plot, roughly -4 to 1).
- Table 4, GPT2-XL on OpenGen at z = 6.0: TPR 0.943, FPR 0.0.
- The authors release code but no generations, scores or attack scripts, so there is no released output to replay. This baseline is the smallest run that can show the reported ordering.

## Ours

| Setting | Paper | This baseline |
|---|---|---|
| Model | LLaMA-7B (Figure 4b), GPT2-XL (Table 4) | GPT-2 small, openai-community/gpt2 at revision 607a30d, safetensors |
| Prompts | OpenGen from Krishna et al. 2023 | OpenGen-style prompts rebuilt from WikiText-103 validation: first 2 sentences of each paragraph of at least 600 characters and at least 4 sentences (814 prompts); the Google Drive files were not downloaded |
| Slice | 500 watermarked and 500 un-watermarked texts | development slice, prompts 0 to 29: 30 Unigram, 30 K = 2 and 30 plain texts |
| Length | cropped to 200 tokens | exactly 200 new tokens (end of text blocked) |
| Decoding | nucleus sampling | nucleus top_p 0.9, temperature 1, own sampling loop, seed 1000 + prompt index |
| Watermark | gamma 0.5, delta 2.0 | gamma 0.5, delta 2.0, key 0; the Unigram green list is built exactly as `gptwm.py` builds it |
| K = 2 baseline | KGW+23 code | reimplementation: green list re-drawn from a 64-bit hash of (previous token, key) per step; the first generated token is not scored |
| Edit unit | not stated | words (runs of non-space characters); separators stay in place |
| Replace | synonym replacement | random replacement with words from human continuations of prompts 700 onward; WordNet synonyms not used |
| Delete, swap | rate 0.1, 0.3, 0.5 | delete exactly int(rate x words) words; swap int(rate x words) random word pairs |
| Negative class | not stated | the plain GPT-2 text from the same prompt, edited by the same attack, scored by the same detector |

## Tolerance

Absolute AUC values are not expected to match: the model, prompts, replacement source and text length differ. The baseline counts as reproducing the paper's ordering if all of these hold on the 30-prompt slice:

1. Unigram AUC is at least the K = 2 AUC in at least 8 of the 9 edit settings. Settings where both AUCs are 1.000 count as consistent and are listed separately.
2. Under swap at rate 0.5, Unigram AUC minus K = 2 AUC is at least 0.05 (paper: 0.279 OpenGen, 0.276 LFQA).
3. Under swap at rate 0.5, K = 2 AUC is below 0.95, so the attack has a measurable effect on the baseline at this text length.
4. With no attack, the Unigram median z of watermarked text is at least 6.0 and the median z of plain text lies between -4 and 2 (Figure 1a).
5. With no attack, Unigram TPR at z = 6.0 is at least 0.80 of 30 and FPR is 0 of 30 (Table 4 reports 0.943 and 0.0 for GPT2-XL; a 124M model is allowed a wider band).

If any of 1 to 3 fails, the edit comparison is not reproduced at this scale and the extension design changes before the seal.

## Verdict

Run 2026-12-01, 15:32 to 15:41, development slice of 30 prompts (actual local execution; results/baseline/, receipts in results/baseline/receipts/). Generation took 511.7 s, up to 51 s per prompt because the machine's load average was about 190; scoring took 24.5 s.

| Attack | Rate | Unigram AUC | K = 2 AUC | Unigram median z, watermarked | K = 2 median z, watermarked |
|---|---|---|---|---|---|
| none | 0 | 1.000 | 1.000 | 8.20 | 10.00 |
| swap | 0.1 | 1.000 | 1.000 | 8.06 | 7.28 |
| swap | 0.3 | 1.000 | 0.999 | 8.06 | 4.40 |
| swap | 0.5 | 1.000 | 0.987 | 8.06 | 3.22 |
| delete | 0.1 | 1.000 | 1.000 | 7.63 | 8.62 |
| delete | 0.3 | 1.000 | 1.000 | 6.76 | 6.35 |
| delete | 0.5 | 1.000 | 1.000 | 5.90 | 4.28 |
| replace | 0.1 | 1.000 | 1.000 | 7.45 | 8.05 |
| replace | 0.3 | 1.000 | 1.000 | 5.95 | 5.53 |
| replace | 0.5 | 1.000 | 0.972 | 4.00 | 3.05 |

Against the tolerance:

1. Pass. Unigram AUC is at least K = 2 AUC in 9 of 9 edit settings: 3 strictly higher (swap 0.3, swap 0.5, replace 0.5) and 6 tied at 1.000.
2. Fail. Under swap at 0.5 the AUC gap is 0.013, below 0.05.
3. Fail. Under swap at 0.5, K = 2 AUC is 0.987, not below 0.95.
4. Pass. With no attack, the Unigram median z is 8.20 for watermarked text and -3.18 for plain text.
5. Pass. With no attack, Unigram TPR at z = 6.0 is 29 of 30 (0.967) and FPR is 0 of 30.

Decision: the AUC comparison is not reproduced at this scale, because AUC saturates at 200 tokens with GPT-2 small. The ordering is visible in the z-scores: under swap at 0.5 the K = 2 median falls from 10.00 to 3.22 while the Unigram median moves from 8.20 to 8.06. As the tolerance requires, the extension design changed before the seal: paired z-score changes replace AUC as the primary and ordering measures, and AUC is reported only as a secondary measure (PROTOCOL.md, Status at registration).
