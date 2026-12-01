# Selection: study-037 (Lei Li, CMU)

Checked 2026-12-01. Selection rule for this study: shortlist at most 2 papers and take the first that passes the feasibility gate, which requires pip or npm code, public data, a primary experiment under 30 minutes on a CPU-only Apple laptop, free tools, no paid APIs, and models small enough to run on that CPU. No paper was named or offered by the professor, so none had priority.

## Candidate 1: Provable Robust Watermarking for AI-Generated Text (Unigram-Watermark)

- Venue and year: ICLR 2024, per the professor's homepage news item "One paper is accepted by ICLR 2024 about LLM watermark to detect AI generated text", which links arXiv 2306.17439. arXiv v1 2023-06-30, v2 2023-10-13.
- Authors, from arXiv metadata and the paper's author block: Xuandong Zhao, Prabhanjan Ananth, Lei Li, Yu-Xiang Wang. Lei Li is third of 4 authors. All 4 are listed at UC Santa Barbara with @cs.ucsb.edu addresses; he has since moved to CMU, and his CMU homepage lists the paper.
- Open access: https://arxiv.org/abs/2306.17439 (v2 PDF, 36 pages, SHA-256 in READ_COVERAGE.json).
- Code: https://github.com/XuandongZhao/Unigram-Watermark at commit b96cdb4d52771e3cbd543a9d9aeeaec8d0790ca2 (2023-12-04). LICENSE file read: MIT License, "Copyright (c) 2023 XuandongZhao". Three Python files, 270 lines in total; dependencies are torch, transformers, numpy, scipy, all installable with pip.
- Baseline code (KGW+23, the K=2 soft watermark the paper compares against): https://github.com/jwkirchenbauer/lm-watermarking, LICENSE.md read: Apache License 2.0. The Unigram repo itself has no baseline or edit-attack script.
- Data: OpenGen and LFQA prompt files prepared by Krishna et al. (2023), downloaded by `data/download_data.sh` from a Google Drive folder linked in https://github.com/martiansideofthemoon/ai-detection-paraphrases (repo LICENSE read: Apache License 2.0; no separate data license found in its README). OpenGen is built from the WikiText-103 validation split (Hugging Face card for Salesforce/wikitext: cc-by-sa-3.0 and gfdl). LFQA is Reddit text with no license found, so it stays local and is never republished.
- Model for a scaled run: openai-community/gpt2 (124M parameters, same family as the paper's GPT2-XL), which ships `model.safetensors`; Hugging Face card license MIT. facebook/opt-125m, the repo's commented-out default, is rejected because its model repo lists only `pytorch_model.bin`.

### Feasibility gate

| Check | Result | Evidence |
|---|---|---|
| Authorship | pass | third of 4 authors on arXiv and in the paper; listed on his CMU homepage |
| Access | pass | arXiv PDF and LaTeX source bundle downloaded |
| Artifact | pass | MIT code, pip only, no compile step |
| Data | pass with caveat | public prompts; the Google Drive script is not run yet; fallback is to build OpenGen-style prompts from WikiText-103 validation |
| Compute fit | pass, estimated | GPT-2 small generating 200 tokens per prompt for a few hundred prompts, plus model-free edit attacks; expected under 30 minutes on this CPU, not measured (unrun) |
| Scale | pass with risk | the claim rests on a z-test over green-token counts, which does not depend on model size; the paper's Table 4 reports GPT2-XL TPR 0.943 (OpenGen) and 0.948 (LFQA) at z = 6.0 with FPR 0.0; risk: 124M text is less diverse, which can lower watermarked z-scores |
| Paid API | not needed | the ChatGPT paraphrase attack and GPT-3 perplexity are outside the reproduced result |
| Timing study | no | the result is detection AUC, not wall-clock time |

Gate result: PASS.

### Substance scores

| Criterion | Score | Reason |
|---|---|---|
| Scientific value | 24 / 30 | a provable bound on how far edits can move the detection z-score, plus a method simple enough to audit |
| Centrality | 17 / 25 | LLM security is one of the five research areas on his homepage, and the homepage news lists later watermark papers (permute-flip, ICLR 2025; LLM watermark detection, ACL 2025; their authorship not checked); he is third author, not lead |
| Headroom | 15 / 20 | Figure 2 and Figure 4 leave open questions, for example Unigram AUC under random swap rises from 0.966 to 0.978 as the swap rate grows from 0.1 to 0.5 (LFQA), which the paper does not explain |
| Scale invariance | 12 / 15 | the comparison of K = 1 against K = 2 under edits is a property of the detector; the small model may weaken absolute z-scores |
| Application and fit | 9 / 10 | large language models, the focus of this study; CPU only, free tools |
| Total | 77 / 100 | |

## Candidate 2: not screened

Candidate 1 passed the gate, and the 1 Dec rule says to take the first paper that passes, so no second paper was screened.

## Chosen paper

Winner: "Provable Robust Watermarking for AI-Generated Text" (Zhao, Ananth, Li, Wang; arXiv 2306.17439 v2; ICLR 2024). It was the only paper screened and it passed every gate check. The result to reproduce at reduced scale is the editing-attack comparison in Figure 2b (LFQA) and Figure 4b (OpenGen): ROC AUC of Unigram-Watermark against KGW+23 under synonym replacement, random deletion and random swapping at rates 0.1, 0.3 and 0.5, together with the z-score separation in Figure 1a, using GPT-2 small in place of LLaMA-7B.
