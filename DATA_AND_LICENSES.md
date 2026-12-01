# Data and licenses

Our code (src/, scripts/, tests/, validate/, website/ source and build scripts): MIT, see LICENSE. The text files we wrote (README, FINDINGS, CLAIMS and the rest) are under the same license.

## Inputs (downloaded, not redistributed)

| Input | Source and version | License | Where it is used |
|---|---|---|---|
| GPT-2 small | https://huggingface.co/openai-community/gpt2, revision 607a30d783dfa663caf39e06633721c8d4cfcd7e, safetensors weights | MIT (model card) | generation and tokenization; files in cache/, hashes in environment/inputs.lock.json |
| WikiText-103 validation | https://huggingface.co/datasets/Salesforce/wikitext, revision b08601e04326c79dfdd32d625aee71d232d685c3 | CC BY-SA 3.0 and GFDL (dataset card) | prompts; file in cache/, hash in environment/inputs.lock.json |
| Paper | https://arxiv.org/abs/2306.17439, v2 | arXiv distribution | read only; the PDF and LaTeX source stay private and are not redistributed |
| Unigram-Watermark code | https://github.com/XuandongZhao/Unigram-Watermark, commit b96cdb4 | MIT | reference for the green list and a test; the clone stays private |

Not downloaded: the paper's OpenGen and LFQA files (Google Drive folder linked from https://github.com/martiansideofthemoon/ai-detection-paraphrases; no data license found) and KGW+23's code (https://github.com/jwkirchenbauer/lm-watermarking, Apache License 2.0).

## Outputs in this folder

- results/: prompts taken from WikiText-103 validation lines and the GPT-2 small continuations generated from them, with scores and run records. Because the prompts are WikiText-103 text, these files carry its terms (CC BY-SA 3.0 and GFDL) for that text; attribution: WikiText-103, Salesforce, https://huggingface.co/datasets/Salesforce/wikitext.
- website/dist/data.json: the 30 evaluation cases projected from results/, under the same terms for the prompt text.
- qa/: screenshots and reports of our own site.

## Python and site dependencies

Pinned in environment/uv.lock and website/package-lock.json, installed at setup and not shipped: torch 2.15.0 (Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib), numpy 2.4.6 (BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0), scipy 1.17.1 (BSD License), transformers 5.24.1 (Apache 2.0), safetensors 0.8.0 (Apache Software License), pyarrow 26.0.1 (Apache-2.0), pytest 9.2.0 (MIT), as each wheel's metadata states; Vite, esbuild and Rollup (MIT) and TypeScript (Apache License 2.0) for the site. See THIRD_PARTY_NOTICES.md for what ships in the built site.
