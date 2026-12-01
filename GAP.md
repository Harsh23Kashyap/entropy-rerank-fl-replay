# Gap: entropy re-ranking of fault localization (Table II)

Paper: Yang, Kolak, Hellendoorn, Martins, Le Goues, "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models", arXiv 2404.15236v1 (ICSE 2025). Code and data: Zenodo 10.5281/zenodo.10851256, CC-BY-4.0.

## Demonstrated

- Claim: re-ranking the top lines of a prior fault localization list by LLM entropy finds more faulty lines near the top. For SBFL (Ochiai) with InCoder, Table II reports Top-1/3/5 rising from 24/61/94 to 55/117/141 with the 6-filter and to 50/98/133 with the 10-filter, out of 395 Defects4J v1.2 bugs. The abstract's 50% Top-5 gain is 141 over 94.
- Data: Defects4J v1.2, all 395 bugs, with suspiciousness lists from SBFL, TransferFL and LLMAO.
- Assumptions: per-line entropy from an infilling model with a 2,048-token window around the masked line; buggy lines are less natural than the lines around them; Top-N counts as the measure.

## Reproducible here

- Released-output replay only. The authors released per-line InCoder entropy for the SBFL lists (368 bugs with an entropy.json) and the processed SBFL scores (369 bugs), plus analysis_notebooks/rq1_fl.py. All three run on a CPU in seconds.
- Not reproducible here: a fresh entropy computation. InCoder 6.7B on this CPU-only laptop does not fit the time box, so the entropy values are taken as released.
- Done before the seal, on a 70-bug development slice: the released functions and my reimplementation agree exactly on every printed count (BASELINE_FIDELITY.md).

## Weakness

Facts from the released code, checked on the 70-bug development slice (results/baseline-dev.json):

1. The two arms are scored by different rules. The SBFL row comes from `find_top`: first buggy line, over the whole list, after collapsing tied scores to one line each. The re-rank row comes from `get_samples`: the last buggy line, inside a window of `filter - 1` lines.
2. With `filter = 5` the window holds 4 lines. Under one first-hit rule, reordering 4 lines cannot change whether a buggy line is in the top 5, so any Top-5 gain at that setting comes from the scoring rules, not from entropy.
3. `get_samples` adds fixed constants to its counters (SBFL: -2, -6, -8 for Top-1, Top-3, Top-5). The sections read do not describe them.
4. In `get_samples` the loop `for sus in entire_sus` reuses the name `sus`, so the in-script SBFL counters test the last line's score, not a rank. On the slice they read -1/40/38, which is 46 bugs plus the constants for Top-3 and Top-5.
5. On the slice, 24 of 70 entropy files are empty and 14 more flag no buggy line, so 32 of 70 bugs can be hit at all.
6. On the slice, under the released rules without constants, the re-rank gives 3/13/17 against the SBFL 4/13/20. The Table II ordering (re-rank above SBFL) does not show on these 70 bugs.

## Prior work

- The paper itself compares against SBFL, TransferFL and LLMAO, and reports entropy-only ranking as a separate row.
- The closest prior work met in the reading is its reference [15], Ray, Hellendoorn, Godhane, Tu, Bacchelli and Devanbu, "On the 'naturalness' of buggy code", ICSE 2016. The paper cites it on page 1 for the finding that correct code is more natural than buggy code, the effect it revisits with LLMs.
- I did not search for later work that rescores Table II (quick depth). Whether anyone has already rescored the released files under one rule is unknown.

## Outcomes

- Useful: under one first-hit rule on the same lines and scores, the window re-rank raises Top-1 over the SBFL order with an exact McNemar p below 0.05, and buggy lines in the window have higher entropy than clean ones (within-window AUC lower bound above 0.5). That would show entropy adds information once the scoring is equal.
- Tie: the 95% interval of the paired Top-1 difference lies inside plus or minus 3 percentage points. That would mean the reported Top-1 gain does not survive equal scoring.
- Failure: the re-rank loses Top-1 hits with p below 0.05, or fewer than 10 discordant bugs, which leaves the question open.
