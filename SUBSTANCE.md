# Substance

## What an expert learns

With GPT-2 small at 200 tokens, word swaps that keep separators left the Unigram z-score unchanged in 27 of 30 texts (mean change -0.023, 95% interval -0.058 to 0.000, against a no-edit round trip) while the K = 2 score changed by -6.74 on average, so swaps alone do not lower Unigram detection in this setup, and the paper's swap AUC of 0.959 to 0.978 would need another cause that this package could not test.

## Strongest objection

The primary result follows from the detector's definition. The Unigram z counts green tokens over the token multiset, and a swap that keeps separators keeps that multiset except where a word moves to or from the start of the text or a line, so the experiment checks arithmetic more than behaviour. It also runs GPT-2 small with the GPT-2 tokenizer and a swap written here, not LLaMA-7B and the paper's unreleased attack code, so it cannot say what produced the paper's numbers. The definition does not settle two measured parts: how often swaps still moved the score (3 of 30 texts under swaps at 0.5) and the round trip, which changed the Unigram z in 14 of 30 texts with no edit at all.

## Auditor verdict

Accept, at the stated scope. All 12 of 12 claims trace to evidence that resolves (38 of 38 pointers), and every number checked matches its source at the printed precision. The objection above stands: the primary result is close to what the detector's definition predicts, so the package's value is the measured parts around it (the K = 2 control, the round trip, normalization and the 3 of 30 texts that moved), plus a reproduction failure stated plainly. It shows nothing about LLaMA-7B, LFQA or the paper's own attack code, and claim C11 stays Harsh's decision before it reaches the professor.
