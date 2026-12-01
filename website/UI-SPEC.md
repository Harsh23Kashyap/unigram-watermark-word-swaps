# UI spec: green tally

Written before any site code, 2026-12-01.

## Audience and job

A reader who knows language models but has not read the Unigram-Watermark paper (Zhao, Ananth, Li, Wang, ICLR 2024), and the paper's authors. The page has one job: show what the paper claimed about editing attacks, what this study reproduced at small scale, what the extension measured, and let the reader open one saved text and check the numbers for themselves.

## Research object and visual direction

The detector in this paper does one thing: it counts how many tokens of a text fall in a fixed green list and turns that count into a z-score. The page is drawn from that count. The world is a proofreader's tally sheet: off-white paper, dark green-grey ink, one green for Unigram and one slate for K = 2.

- Character: exact, quiet, countable.
- Moment: the green tally, one saved text drawn as its scored tokens, green ones filled, before and after word swaps, for Unigram and for K = 2.
- Signature: filled square ticks for green tokens and hollow ticks for the rest, used in the tally, in the chart legend and in the application.

## Type pairing

- Headings: Big Caslon (falls back to Hoefler Text, then Georgia), weight 400, sentence case.
- Text: Charter (falls back to Iowan Old Style, then Georgia), 1.0625rem, line height 1.6, measure capped at 68ch.
- Figures, token ids and z-scores: Menlo (falls back to ui-monospace), tabular figures.

## Palette with contrast

Declared pairs and measured ratios are in palette.json and checked with `python3 -m prt contrast`.

| Role | Light | Dark |
|---|---|---|
| Paper | #fbfaf6 | #141915 |
| Raised surface | #f3f4ee | #1c221d |
| Ink (body text) | #1f241e | #e5e8df |
| Muted text | #50574d | #a9b0a3 |
| Green list mark (accent, marks and large text only) | #22a054 | #3fbf6e |
| Green ink (links, small green text) | #17703a | #74d69a |
| K = 2 marks and text | #4f5e85 | #a3b3da |
| Lines that carry meaning (axes, hollow ticks) | #6b7266 | #8d9688 |

Colour names the method everywhere: green for Unigram, slate for K = 2. A filled square means a token the detector counted as green. The accent #22a054 marks Unigram ticks and chart dots only; links, buttons and small green text use the darker green ink.

## Spacing

4px base. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between sections 48 to 64. Cards pad 20 to 24.

## Layout archetype

Tally-sheet split. First screen at 60rem and wider: a text column (question, what the paper showed, the study's setting heading with its finding and its control) beside one saved text drawn as its green tally with one action, "Inspect this text". Below 60rem the two stack. Then disclosures, all closed on load, in this order: the paper, our reproduction, our extension (with the one measured chart), the application, methods and limits, evidence, sources and licenses. Inspect this text opens the application.

Every claim sits under a heading that names its own setting: the paper's numbers under "The paper: LLaMA-7B on OpenGen and LFQA", the development slice under "Our reproduction: GPT-2 small, 30 development prompts", the evaluation cohort under "Our extension: GPT-2 small, 30 evaluation prompts". Because LOCAL_STATUS.json marks the result as sensitive, the first screen leads with the question and the paper; the study's differing result sits in the study block, framed as a difference in setup.

## Signature visualisation

Green tally: for one saved text, a grid of 200 square ticks for Unigram (199 for K = 2, whose first token is not scored). Filled ticks are the number of green tokens the detector counted; hollow ticks are the rest. It shows counts, not token positions, and says so. Four tallies sit in a 2 x 2 grid: Unigram and K = 2, after the no-edit round trip and after swaps at rate 0.5. The green counts come from the stored z-scores (the validator checked that every z implies a whole number of green tokens).

The one measured chart: a dot strip of the change in z (swap at 0.5 minus round trip) for all 30 evaluation texts, Unigram as green circles and K = 2 as slate squares on one axis, with the plus or minus 0.25 margin drawn as a pale band. The selected text is ringed.

## Control states

- Select (text), two selects (conditions A and B), buttons (Inspect this text, Play the swap rates, Pause, Export this comparison, Retry). Inspect this text is the one primary action on the first screen; Play and Pause are plain.
- Every control is at least 44px tall with a 3px focus ring in the ink colour. Hover only shifts the surface one step, inside `(hover: hover)`.
- Disabled: Pause is disabled unless playback runs. Loading: the status line has `aria-busy="true"` until data.json loads. Error: an explained message and a Retry button.

## Motion

One user-started playback steps the first-screen tallies from the round trip through swaps at 0.1, 0.3 and 0.5 for the selected text, one step every 900 ms, four steps, then stops. Pause stops it; a hidden tab pauses it. Under reduced motion the Play and Pause buttons are hidden and the tallies show the round trip against swaps at 0.5; the application's table lists every condition at once. No other motion.

## Copy tone

Plain sentences, numbers with denominators, settings named in every heading. No hype, no exclamation marks, no rhetorical openers. Claim sentences are inserted verbatim from claims.json by id, so the page cannot drift from the claims; per-text values in the application come from results/extension/cohort-scores.json through build/project_data.py and are compared back by build/check_projection.py.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md: one accent used for one meaning, no uppercase tracked labels, no glows or gradients, one main chart rather than equal cards.
2. The /ui skill's design-lead method and self-check: a token system with one signature, contrast measured in code, focus visible in every control, measure capped near 70ch.
3. The paper's Figure 2b and 4b (AUC under edits) and Figure 1a (z-score separation): the chart plots z changes rather than AUC, because AUC saturates at 200 tokens with GPT-2 small (claim C7).
4. The authors' gptwm.py (MIT): the detector is a count over a fixed green list, which is why the signature is a count of ticks and not a heat map over positions.
5. The site starter in the toolkit: data loading with Retry, storage-safe preferences, finite playback and provenance exports are reused as they are.
