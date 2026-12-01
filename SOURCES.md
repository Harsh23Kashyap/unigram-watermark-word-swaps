# Sources

All accessed 2026-12-01.

## Professor pages

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Homepage | https://www.cs.cmu.edu/~leili/ | page as fetched | not stated | title, affiliations, research areas, email form, news list |
| Short bio | https://www.cs.cmu.edu/~leili/leili-bio.html | page as fetched | not stated | prior UCSB position |
| LTI faculty page | https://lti.cmu.edu/people/faculty/li-lei.html | page as fetched | not stated | title cross-check |
| Lab contact page | https://leililab.github.io/contact/ | page as fetched | not stated | contact-policy check |

## Paper

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| arXiv abstract and metadata | https://arxiv.org/abs/2306.17439 and http://export.arxiv.org/api/query?id_list=2306.17439 | v2 (2023-10-13) | arXiv distribution | authors, dates, abstract |
| Paper PDF | https://arxiv.org/pdf/2306.17439v2 | v2, 36 pages, SHA-256 5b4645f3d14481f4ecdcf5c8f595bbb14374fb53a749e03c2759d726ab1cd515 | arXiv distribution | page count, table and figure numbers, page map |
| LaTeX source bundle | https://arxiv.org/e-print/2306.17439v2 | v2, SHA-256 bb3db749292a9e731e8a03b597bdc4b002094f4b04e2565acd0a6e3178379371 | arXiv distribution | reading the text, tables and figure files (kept in private/paper/) |

## Code, data and models

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Unigram-Watermark code | https://github.com/XuandongZhao/Unigram-Watermark | commit b96cdb4d52771e3cbd543a9d9aeeaec8d0790ca2 | MIT (LICENSE read) | the generation and detection code path to reproduce (clone in private/upstream/) |
| KGW+23 baseline code | https://github.com/jwkirchenbauer/lm-watermarking | main branch, LICENSE.md read | Apache License 2.0 | baseline the paper compares against; not cloned yet |
| OpenGen and LFQA prompt files | https://drive.google.com/drive/folders/1mPROenBB0fzLO9AX4fe71k0UYv0xt3X1 (linked from https://github.com/martiansideofthemoon/ai-detection-paraphrases) | not downloaded yet | repo Apache License 2.0; no data license found in its README | prompts for the reproduced experiment |
| WikiText-103 | https://huggingface.co/datasets/Salesforce/wikitext | dataset repo sha b08601e04326c79dfdd32d625aee71d232d685c3 | cc-by-sa-3.0 and gfdl (dataset card) | origin of OpenGen; fallback prompt source |
| GPT-2 small | https://huggingface.co/openai-community/gpt2 | model repo sha 607a30d783dfa663caf39e06633721c8d4cfcd7e | MIT (model card) | planned model for the scaled run; ships model.safetensors |
| OPT-125m | https://huggingface.co/facebook/opt-125m | model repo sha 27dcfa74d334bc871f3234de431e71c6eeba5dd6 | other (model card) | rejected: only pytorch_model.bin listed, no safetensors |
