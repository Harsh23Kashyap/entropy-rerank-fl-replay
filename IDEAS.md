# Ideas

## Candidates

1. Equal-rule rescoring (chosen). Score the SBFL order and the InCoder window re-rank with one first-hit rule, on the same lines and the same suspiciousness scores from each released entropy.json, with no counter constants. The reordered window is followed by the rest of the list in SBFL order, so neither arm loses lines. Cost: seconds on a CPU, released files only.
2. Tie-aware expected Top-N. Ochiai ties are the paper's motivation (1,137 tied lines in Defects4J, page 2). Replace the file-order tie break with the expected Top-N over all orders of tied lines, for both arms, to measure how much of any gain is tie breaking. Cost: the same inputs plus a combinatorial count per bug.
3. Entropy-delta patch ranking replay (Table IV). Recount the Top-1 and Top-2 correct patches among the 1,290 Shibboleth patches from the released per-patch entropy files (0.23 MB compressed). Cost: one more range extraction and the notebook logic.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is reference [15] of the paper: Ray et al., "On the 'naturalness' of buggy code", Proceedings of the 38th ICSE, 2016, pages 428 to 439, as listed in the paper's references. The paper cites it (page 1) for the finding that correct code is more natural than buggy code; it predates the released Table II files, so it cannot have rescored them. Whether later work rescored these files is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: if buggy lines are less natural than the clean lines next to them in the SBFL window, sorting the window by 0.6 x suspiciousness + 0.4 x entropy moves a buggy line to rank 1 more often than the SBFL order does. This has to hold when both arms are scored by the same first-hit rule.

Predictions that can be told apart on the sealed cohort (250 held-out bugs, 4-line window):

- Supported: re-rank Top-1 above SBFL Top-1, exact McNemar p below 0.05, and within-window entropy AUC (buggy against clean lines) with a 95% lower bound above 0.5.
- Gain without the mechanism: the Top-1 gain is significant but the AUC interval includes 0.5. The gain would then come from the weights or the tie order, not from naturalness.
- Tie: the 95% interval of the paired Top-1 difference inside plus or minus 3 points.
- Refuted: re-rank Top-1 below SBFL with p below 0.05.
- Fixed by construction, not tested: with a 4-line window and one first-hit rule, Top-5 is the same for both arms.
