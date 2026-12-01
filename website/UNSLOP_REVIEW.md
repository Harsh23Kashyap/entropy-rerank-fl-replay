# Unslop review

Method: Unslop SKILL.md and references/signs.md by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to this site after the QA run passed. Direction: the five lines in UI-SPEC.md (exact, quiet, a little wary; a code reviewer's listing with one amber linter mark; the rank-swap wire as the signature).

## What was looked at

Three images opened, each a contact sheet tiled from one QA run-2 screenshot so a tall page fits one view: `qa/review/desktop-expanded-sheet.png` (from desktop-expanded.png, 1440 wide), `qa/review/tablet-200-sheet.png` (tablet-text-200.png) and `qa/review/phone-250-sheet.png` (phone-text-250.png). The images were not reopened after the fixes; the after state below is checked by QA run 4 (40 of 40 checks passed) and by the screenshot heights.

## Audit: signs found

Surfaces, color, icons, glows, gradients, emoji, badges, uppercase tracked labels, exclamation marks and looping motion: none found. Signs and template-look problems that were found:

1. Chart: the "of 250" values sat on their own row under each track instead of beside the label (grid auto-placement), so labels and values did not align in one column.
2. Chart: the pale "can score" band used an accent tint, a second accent use inside one chart.
3. Quoted Java was hyphenated by the page's automatic hyphenation at 250% text ("ourceEx-cerpt"), which reads as changed source code.
4. Radio buttons stayed 18 px while text grew to 250%, so the control looked detached from its label.
5. Nested radius: rows inside the 16 px saved-example card used 8 px with 20 px padding; the rule gives 4 px.
6. Saved example on desktop: the two code columns were cramped at half width, so short lines broke mid-statement.
7. The phone page at 250% text was 23,385 px tall, past the 16,384 px a single Chrome capture holds, so the full-page screenshot repeated its first sections. Two code windows (saved example and bench) and three open sections caused most of the length.
8. Hero: big standalone figures repeated the same two counts that the claim sentence under them gives.

## Fixes by pass

- Spacing: chart rows use one flex line for label and value, wrapping the value under the label only when both do not fit (fixes 1, and the narrow-column failure from QA run 3).
- Color: the band is a neutral hairline step; amber stays on the re-rank bar, the buggy line and its wire (2).
- Type: quoted code has `hyphens: manual`, still wrapping anywhere so nothing overflows (3); radio size is 1.125em so it scales with the text (4).
- Details: rows inside the saved example use 4 px (5).
- Layout: hero split is 5 to 7 with a 3 rem wire gutter, so the example's columns are wider (6). The measured chart moved into the first screen beside the finding, replacing the standalone figures (8). The paper and extension sections are disclosures, closed by default, as the package standard lists them; the bench stays open. On screens under 60 rem one order shows at a time, with a two-button switch in the bench and the re-rank column alone in the saved example; each row already names its slot in the other order (7).
- Copy: one negative parallelism removed from the Reproduction paragraph during the humanizer pass; factcheck reported all facts preserved.
- Motion: unchanged. Playback stays user-started, four steps, paused on hidden tabs, hidden under reduced motion.

## After

- Phone at 250% text: 13,089 px (under the capture limit, so no repeated content); tablet at 200%: 6,159 px; desktop default: 2,951 px.
- QA run 4: 40 passed, 0 failed, including no overflow and no squeezed text at 200% and 250%, axe clean in light, dark, expanded and 404 states, Lighthouse localhost lab 99 (mobile) and 100 (desktop) performance, accessibility 100, CLS 0.
- Template check: the headline names SBFL, the buggy line and a code model; the saved example quotes four real lines from Closure-63; swapping in another product's name would not fit.

## Not checked

- No screen reader session and no test with people.
- The after-fix screenshots were not reopened as images (the three-image limit was used on the run-2 sheets).
