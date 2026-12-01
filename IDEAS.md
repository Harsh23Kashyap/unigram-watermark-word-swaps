# Ideas

## Candidates

1. Swap decomposition (chosen). Separate the word-order change from text normalization. Score the same watermarked texts under swaps that keep every word and separator, under normalization alone (lowercase, keep only a to z and spaces), and under both. Prediction from the K = 1 mechanism: swaps alone leave the Unigram z-score nearly unchanged; normalization changes token identities and lowers it. Cost: one generation pass of GPT-2 small plus model-free scoring.
2. The "twice as robust" factor under word deletion. A token-level argument gives a ratio of 2 between the K = 2 and K = 1 losses of green excess per deleted token, because K = 2 also re-draws the next token's list. Words split into several tokens, so a word-level deletion should give (t + 1) / t instead, where t is the mean number of tokens in a deleted word. Prediction: about 1.8 for GPT-2 text, not 2. Needs a tighter interval than candidate 1, so a larger cohort.
3. Repetition and false positives with a small model. GPT-2 small repeats tokens, and the all-token z-test counts each repeat again, while the repository also ships a unique-token detector (`unidetect`). Prediction: on plain GPT-2 text, the all-token test has more texts with z above 4 than the unique-token test. This is about type I error, not edits, so it is further from the reproduced figure.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is KGW+23 (Kirchenbauer et al., "A watermark for large language models", ICML 2023, as listed in the paper's bibliography), the K = 2 baseline that the paper compares against in Figures 2b and 4b. Krishna et al. 2023, the source of OpenGen and LFQA, is the other cited attack paper met in the reading. Neither was read for this question, so the novelty of candidate 1 is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: the Unigram score counts green tokens over the token multiset, so an edit can move it only by changing which tokens are present. Word swaps that keep separators in place change token identities only where a word moves to or from the start of the text or a line start, where GPT-2's byte-pair tokenizer drops the leading space. Normalization rewrites case and punctuation, which changes token identities across the whole text.

Predictions on Unigram-watermarked GPT-2 text, 200 tokens, swap rate 0.5:

- H1: the paired mean change in Unigram z from no attack to swap alone lies within plus or minus 0.25 (less than 2 green tokens at n = 200), with its 95% interval inside that margin.
- H2 (mechanism check): normalization alone lowers the Unigram z by more than 0.25, with the 95% interval below -0.25.
- Ordering check: the K = 2 z falls by more than 1.0 under the same swaps, and Unigram AUC is at least K = 2 AUC under swap at 0.5.

Outcomes that can be told apart: H1 and H2 both hold (the swap loss in the paper is consistent with normalization, not with swaps); H1 holds and H2 fails (neither tested cause explains the paper's swap row); H1 fails (swaps alone move the score, so re-tokenization matters more than the mechanism predicts); ordering check fails (the setting cannot show the paper's contrast, and the result is inconclusive).
