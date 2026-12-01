# Gap: Unigram-Watermark (arXiv 2306.17439 v2, ICLR 2024)

## Demonstrated

- Method: a fixed green list covering gamma = 0.5 of the vocabulary, a logit bonus delta = 2.0 on green tokens at every step (K = 1), and a one-proportion z-test on the share of green tokens. Detection needs neither the model nor the prompt.
- Data and models: OpenGen (WikiText-103 validation prompts) and LFQA (Reddit questions), each with GPT2-XL, OPT-1.3B and LLaMA-7B; 500 watermarked and 500 un-watermarked texts per pair, cropped to 200 tokens.
- Detection without attack (Table 4, z = 6.0): TPR 0.943 to 1.000 across the 6 dataset and model pairs, FPR 0.0 in all 6.
- Edits (Figures 2b and 4b, LLaMA-7B only): Unigram AUC is above the K = 2 baseline (KGW+23) in 9 of 9 settings on each dataset. The gap is widest under swap at 0.5 (OpenGen 0.967 against 0.688; LFQA 0.978 against 0.702) and narrowest under replace at 0.1 (0.923 against 0.896; 0.900 against 0.886).
- Theory, statements only (proofs were skimmed, not read): an edit bound z_u >= z_y - max{(1 + gamma/2) eta / sqrt(n), (1 - gamma/2) eta / sqrt(n - eta)} after eta edits; the type II result assumes "on-average high entropy" and "homophily".

## Reproducible here

- The detector, both watermarks and model-free word edits on a CPU, with GPT-2 small (124M) in place of LLaMA-7B and OpenGen-style prompts rebuilt from WikiText-103 validation. Preflight: 2 prompts took 8.0 s and 7.2 s each for 3 continuations of 200 tokens (results/preflight/preflight-generate.log).
- Not reproducible here: paraphrase attacks (ChatGPT is a paid API, DIPPER is an 11B model), GPT-3 perplexity, the human ratings in Table 3, and LLaMA-7B scale.

## Weakness

- The edit attacks are under-specified. Section 4 does not state the edit unit (word or token), the synonym source, the seeds, or the negative class of the ROC curves, and the repository has no attack script.
- The swap results do not follow from the method as described. The K = 1 score depends only on the multiset of tokens, and swapping words keeps that multiset unless the text is changed in some other way. Yet Unigram AUC under swap is 0.959 to 0.978, below its no-attack level (TPR 1.000 at 1% FPR, Table 2), and it rises with the swap rate (LFQA 0.966, 0.975, 0.978). The paper does not explain either fact. Candidate causes include text normalization inside the attack code (lowercasing, removing punctuation), re-tokenization at changed word boundaries, and cropping after the edit. None of these is confirmed in the paper or the code.
- Section 2 names a cost of K = 1 without measuring it: an attacker who sees enough watermarked text may learn the fixed green list.

## Prior work

- KGW+23 (Kirchenbauer et al. 2023) is the K = 2 baseline the paper compares against; the paper's contribution is the K = 1 variant and its proofs.
- Whether later work explains the Unigram swap AUC was not searched at quick depth. This study claims no novelty beyond the decomposition test in IDEAS.md.

## Outcomes

- Useful: a decomposition that says which part of a swap attack moves the Unigram score: the swaps themselves, or a normalization step applied with them. Either answer tells a reader how to interpret the paper's swap row.
- Tie: swaps alone leave the Unigram score unchanged within the margin and normalization alone also leaves it unchanged; then neither tested cause explains the paper's sub-1.0 swap AUC.
- Failure: the K = 2 baseline does not lose AUC under swaps at 200 tokens with GPT-2 small, so the setting cannot show the paper's ordering; or the primary interval crosses a margin boundary at the sealed cohort size.
