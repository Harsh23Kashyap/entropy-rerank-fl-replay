# UI spec: Unnaturalness, re-ranked

Written before the page code. The research object is a fault-localization list: the four source lines that spectrum-based fault localization (SBFL) suspects most for one Defects4J bug, each carrying a code model's entropy, ranked once by SBFL and once by the paper's re-rank. Every visual decision below comes from that list.

## Audience and job

- Readers: a software engineering researcher who knows SBFL and Defects4J, and an admissions reader who does not.
- Job of the page: say what the paper set out to show, what the released files reproduce and where they differ, what our sealed test on 250 held-out bugs found, and let the reader open one real bug, see its four suspect lines ranked both ways, and export that case.
- One screen answers: the question, what the paper reported, our finding with its denominator, the random-order control, one saved example, and one action (open the bench).

## Direction (Unslop five lines)

- Product: an independent check of one claim in an ICSE paper on code-model entropy for program repair, for researchers who want to see the cases behind the counts.
- Character: exact, quiet, a little wary.
- World: a code reviewer's listing in an editor, where a linter's amber warning marks the line to look at first.
- Moments: the saved example and the bench, where four real Java lines sit in two columns joined by wires; the one measured chart of Top-1 hits beside the finding.
- Signature: the rank-swap wire. Each suspect line is drawn as a wire from its SBFL slot to its re-ranked slot, and the buggy line's wire is the only amber one. It appears in the saved example and the bench, nowhere else.

## Type pairing

- Avenir Next (system) for headings and text, weights 400 and 500, 600 only for the one key figure. Fallback: "Avenir Next", Avenir, "Segoe UI", system-ui, sans-serif.
- Menlo (system) for quoted Java lines and figures with tabular numbers. Fallback: Menlo, "SF Mono", Consolas, monospace.
- Scale from the /ui skill's 1.25 ratio: 13, 14, 16, 20, 25, 32, 40 px, expressed in rem so 200% and 250% text scale everything. No uppercase tracked labels, no italic for emphasis.

## Palette with contrast

One graphite ramp, neutral surfaces, one amber accent for the buggy line and the re-rank arm. Ratios computed by `python3 -m prt contrast website/palette.json` (WCAG 2 formula); palette.json lists every pair.

| Role | Light | Dark |
|---|---|---|
| Page | #fbfbf9 | #15171c |
| Raised surface (code) | #f0f1ef | #1e2128 |
| Text primary | #1d1f24 | #e8e9ec |
| Text secondary | #4a4f58 | #b6bac2 |
| Text muted | #5f646d | #969ba5 |
| Accent ink (marks, wires, bars) | #c96500 | #dd7300 |
| Accent text | #9a4a00 | #f0a04b |
| Neutral arm (SBFL bar and wires) | #6b707a | #8d929c |
| Hairline | text primary at 10% | text primary at 12% |

The registered accent is #dd7300. In the light theme its marks use the darker #c96500 so they reach 3:1 on the raised code surface too; any amber text uses the accent text value (4.5:1 needed).

## Spacing

4 px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between sections 48 to 64. Code rows share one height and one gap. Page edge 24 on phones, 32 on desktop. Reading measure capped at 68ch.

## Layout archetype

Suspect-list bench. First screen is a split: question, paper sentence, finding with the one measured chart, and control on the left; the saved example (one bug, four lines, wires) on the right. Below: disclosures for the paper, the bench (open), our extension, reproduction, methods and limits, evidence, sources and licenses. On phones and at 250% text everything stacks in reading order and one order shows at a time (a two-button switch in the bench), since each line names its slot in the other order.

Changed after the Unslop review (website/UNSLOP_REVIEW.md): the chart moved from the extension section into the first screen, and the paper and extension sections start closed, so the phone page at 250% text stays under one full-page capture.

## Signature visualisation

The rank-swap wires, drawn in SVG from the data: left column slots 1 to 4 in SBFL order, right column slots 1 to 4 in re-rank order, one cubic wire per line. Buggy line wires in accent ink at 3 px, clean line wires in the neutral arm at 1.5 px. The quoted code sits next to the slots, so the wires connect real lines, not abstract dots. The wires carry `aria-hidden`; a text list below states each line's two slots.

## Control states

- Case picker (select): idle, hover (surface step), focus (3 px ring in text primary), disabled not used.
- Outcome filter (radio group): checked state is a surface step plus a hairline in accent ink, not a fill.
- Play button: idle, playing (label changes to Pause), paused, done (label Replay). Hidden under reduced motion, where the final state shows at once.
- Export button: idle, focus, and a polite status line after a download.
- Loading: status line with aria-busy. Error: explained sentence with a Retry button. Empty window: a sentence saying the released file for this bug is empty.

## Motion

One curve, ease-out (0.2, 0, 0, 1), 160 ms for hover and focus colour changes. Playback is user-started, four steps at 700 ms, moving the highlight down the re-rank column; it pauses on hidden tabs and stops after the last step. No looping, no entrance animation, no animated layout properties.

## Copy tone

Plain, specific, sentence case, no exclamation marks, no trailing periods on labels. Every number on the page comes from claims.json, rendered from data.json at run time; positions 1 to 4 inside a window are structural and listed in claims-allow.txt. Java lines are quoted verbatim from the released files; digits inside quoted code are source text, not results. Each claim sits under a heading that names its own setting (window size, cohort, script).

## References used and the decision each informed

1. Unslop SKILL.md and references/signs.md (Damir Sokolovsky, CC BY 4.0, commit 620163e): quiet chrome with one bright element, one accent per chart, weights 400 to 600, sentence case; the review in UNSLOP_REVIEW.md follows its sign list.
2. /ui SKILL.md, Typography and Spacing Scale and the self-check table: the 1.25 type scale, the reading measure and the rendered check at two widths.
3. The released analysis_notebooks/rq1_fl.py (Zenodo 10.5281/zenodo.10851256, CC-BY-4.0): the re-rank rule (a weighted sum of suspiciousness and entropy over SBFL's top lines) sets what the bench shows; the per-line records (code, entropy, sus_score, is_bug_line) are what the bench quotes.
4. The paper's Table II (read from the page image, private reading notes): Top-1, Top-3 and Top-5 counts out of 395 bugs, which is why the chart shows counts with their denominator and not percentages alone.
5. The site starter's base.css: `.stack-grid` and `.pair-list` so the two rank columns and the fact lists stack at 200% and 250% text.
