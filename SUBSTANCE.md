# Substance

## What an expert learns

When the SBFL order and the InCoder re-rank are scored by the same first-hit rule on the authors' released entropy, the re-rank still puts a buggy line first more often (32 against 19 of 250 held-out bugs, +5.2 points, 95% CI +1.5 to +8.9), so the direction of Table II does not depend on the two arms being counted differently.

## Strongest objection

The gain rests on a thin base. Only 105 of 250 cohort bugs can score at all (96 empty entropy files, 49 with no buggy line flagged). The 23 discordant bugs are spread over 6 projects, none of which reaches p below 0.05 alone, and Mockito goes the other way (2 against 3 of 19 bugs). The replay also takes the authors' entropy values as given, so it tests the ranking rule, not whether InCoder produces those values. Under the released script's own rules the re-rank counts are 28/65/75 against Table II's 55/117/141, a difference in setup (368 of 395 bugs have a released file) that this replay cannot resolve, so the released files are not the whole input behind Table II.

## Auditor verdict

Accept. The primary result is a paired test sealed before the run, with 23 discordant bugs against a precision floor of 10, recomputed by a separate validator (26 of 26 checks) and matched byte for byte by a clean rerun. The objection above is real and sits next to the result in FINDINGS.md and on the site: 105 of 250 bugs can score, no single project reaches p below 0.05, and the entropy values are the authors' own. The released-script gap (C9) is a second, checkable finding about the released files, framed as a difference in setup.

