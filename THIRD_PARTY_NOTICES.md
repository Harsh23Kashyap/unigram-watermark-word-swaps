# Third-party notices

## Website

- Unslop by Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop, commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Its skills/unslop/SKILL.md and references/signs.md were used as the checklist for the design review in website/UNSLOP_REVIEW.md. No Unslop text or code is copied into the site.
- Vite 7.3.8 (MIT), with esbuild 0.28.2 (MIT) and Rollup 4.69.2 (MIT), builds website/dist/. The built JavaScript contains Vite's small module preload helper (MIT).
- TypeScript 5.9.3 (Apache License 2.0) type-checks website/src/ and is not shipped in the built site.

## Code

- Unigram-Watermark by Xuandong Zhao, https://github.com/XuandongZhao/Unigram-Watermark, commit b96cdb4, MIT License, "Copyright (c) 2023 XuandongZhao". src/wm.py and validate/validate_extension.py rebuild the green-list construction of its gptwm.py (a seeded shuffle of a mask with int(gamma * vocab) green entries) so the green list matches the authors' list (tests/test_wm.py checks it against their file). The MIT permission notice is the same as the one in LICENSE.

## Models and data

- GPT-2 small, OpenAI, https://huggingface.co/openai-community/gpt2, MIT (model card). Downloaded at setup, not shipped.
- WikiText-103, Salesforce, https://huggingface.co/datasets/Salesforce/wikitext, CC BY-SA 3.0 and GFDL (dataset card). Prompt text in results/ and website/dist/data.json comes from its validation split.
