# Unslop review

Method: Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, CC BY 4.0), skills/unslop/SKILL.md and references/signs.md, applied to the built site on 2026-12-01. The site was designed fresh for this study, so this was a check of a new screen, not a redesign of an old one.

## Direction

- Product: a page that shows what the Unigram-Watermark paper claims about word edits, what this small GPT-2 study reproduced and extended, and lets a reader open one saved text and export a checked comparison.
- Character: exact, quiet, countable.
- World: a proofreader's tally sheet, off-white paper and green-grey ink.
- Moments: the green tally of one saved text on the first screen, and the dot strip of all 30 evaluation texts in the extension section.
- Signature: filled and hollow square ticks for counted and uncounted tokens, used in the tallies and echoed by the square K = 2 marks in the chart.

## Screens looked at

Three screenshots were opened as images, the limit for this stage:

1. qa/screenshots/desktop-home.png from QA run 1 (1440 px wide, full page with the extension and application open).
2. qa/screenshots/phone-text-250.png from QA run 2. It was 27,289 px tall with the two open disclosures, and the full-page capture repeated tiles of the page, so it could not be read as one page. This led to fix 4 below.
3. qa/unslop-review-enlarged-crop.png, made from QA run 3: the top 2,600 px of tablet-text-200.png beside the top 2,600 px of phone-text-250.png (now 12,230 px tall, one capture with no repeated tiles).

## Audit against signs.md

| Group | Sign found | Where | Action |
|---|---|---|---|
| Surfaces and color | none: no gradients, glows, washes, glass or neon borders | whole page | none |
| Surfaces and color | the accent risked two meanings (green list and Unigram) | tallies and chart | fixed: colour now names the method everywhere (green Unigram, slate K = 2) and a filled square means counted as green |
| Type | old-style figures in Big Caslon headings beside lining figures in Charter body text, so numbers had two formats | setting headings, summaries | fixed: lining figures in headings and summaries |
| Type | none: weights 400 and 500 only, no uppercase tracked labels, no italic emphasis | whole page | none |
| Icons | none: no emoji and no icons | whole page | none |
| Spacing | none found: 4px steps, one padding per card type | whole page | none |
| Copy | four sentence fragments in the static copy (for example "A smaller model, shorter texts and a swap...") | first screen, paper, reproduction, methods | fixed in the humanizer pass: full sentences |
| Copy | WikiText-103 spacing such as "Tikal , one" could read as a site typo | application prompt | fixed: label says the spacing is kept as stored |
| Components | none: one chart with two series, muted grid and mono labels; the four tallies are small multiples of one measure, not decorative cards | extension, first screen | none |
| Components | chart axis title sat under the leftmost tick label | chart | fixed: centred under the axis |
| Landing | none: asymmetric split, one primary action (Inspect this text), Play and Pause are plain buttons | first screen | none |
| Motion | none on load; the only motion is the user-started, four-step playback | first screen | none |
| Template look | none: palette tinted toward the green-grey ink, not a stock grey page | whole page | none |

Other fixes from the screenshots and QA:

1. Phone at 250% text: the first-screen column grew to its longest unbreakable string (a results path) and pushed the page 71 px wider than the viewport. Fixed with a minmax(0, 1fr) column, min-width 0 on its children and overflow-wrap anywhere in the example caption.
2. Reduced motion: the Play button stayed visible because the button display rule beat the hidden attribute. Fixed with a [hidden] rule.
3. A long evidence label could not wrap; nowrap removed.
4. All disclosures now load closed and the playback moved from the application to the first-screen tallies, so the 250% phone page is one readable capture and the Play button works without opening anything.
5. A visually hidden status line was tried and reverted: QA's narrow-column check flagged the 1 px element, so the status stays as one quiet visible line.

Accepted as is: automatic hyphenation at 200% and 250% text (from the starter's base.css) breaks words such as "to-kens"; it keeps every line inside the viewport and both enlarged captures read cleanly.

## QA runs

Five full runs of `node qa.mjs`, earlier reports kept in qa/history/: run 1 failed 2 of 40 checks (250% overflow, reduced-motion Play button), run 2 passed 40 of 40, run 3 passed 41 of 41 after the layout change, run 4 failed 2 of 41 (the hidden status line), run 5 passed 41 of 41 and is qa/qa-report.json. Lighthouse figures are localhost lab results, not hosted PageSpeed. Not checked: a spoken screen-reader session and a usability study with people.
