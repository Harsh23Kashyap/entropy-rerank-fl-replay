# Protocol: does the InCoder window re-rank beat the SBFL order under one scoring rule?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). Before the seal, only the 70-bug development slice was scored (results/exposure-ledger.md). The 298 held-out bugs have not been scored by any rule.

## Question

In Table II of arXiv 2404.15236v1, the SBFL baseline and the entropy re-rank are counted by different rules in the released rq1_fl.py: first buggy line over the whole tie-collapsed list for SBFL, last buggy line inside a `filter - 1` line window for the re-rank, plus fixed counter constants. When both arms are scored by one first-hit rule on the same lines and scores, does re-ranking the SBFL top 4 lines by 0.6 x suspiciousness + 0.4 x InCoder entropy put a buggy line at rank 1 more often than the SBFL order?

## Hypothesis

Buggy lines in the SBFL window have higher InCoder entropy than the clean lines beside them, so the re-rank raises Top-1 over the SBFL order under the common rule. Predictions and how they are told apart are in Analysis plan. Top-5 at a 4-line window is the same for both arms by construction (tests/test_fl_replay.py) and is not a test of the hypothesis.

## Data

- Released InCoder per-line entropy for the SBFL lists, fl_entropy_results/results_sbfl_incoder/<Project>/<Bug>/entropy.json, 368 bugs, from Zenodo 10.5281/zenodo.10851256 (CC-BY-4.0).
- Released processed SBFL scores, fl_scores/score_sbfl, 369 bugs (used only by the secondary full-scale replay).
- Hashes: environment/inputs-manifest.json, aggregate sha256 6f651ee60f7ecfe8e8b1ff74a75784f943f43133652b116c1b49520c603016c7. The runner rechecks every file before it starts.
- Each line record supplies `sus_score`, `entropy` and `is_bug_line`. Both arms read these same values, so neither arm has information the other lacks apart from entropy.

## Evaluation cohort

- Development slice (used before the seal): bugs with `sha256("split-v1:<Project>-<Bug>")` first 8 hex digits mod 5 equal to 0; 70 of 368.
- Held-out pool: the other 298.
- Cohort rule, fixed now: sort the held-out pool by `sha256("cohort-v1:<Project>-<Bug>")` and take the first 250. The other 48 are a reserve and are not scored for the primary endpoint.
- Size: 250 is the smallest n with a 95% half-width of at most 5 percentage points on the paired Top-1 difference, using the 90% one-sided upper bound (0.1624) of the development-slice discordance (7 discordant bugs of 70): 1.96 squared x 0.1624 / 0.05 squared = 249.6.
- Empty entropy files (24 of 70 on the slice) stay in the cohort. They count as misses for both arms, so they add concordant pairs and do not change the McNemar test.

## Methods

src/fl_replay.py, run by scripts/run_extension.py.

1. Load each line's original record in file order.
2. SBFL arm: stable sort by suspiciousness, descending, as the released `sort_once` does. File order breaks ties, the same for both arms.
3. Re-rank arm: the first 4 lines of the SBFL arm (the released `filter = 5` cut), sorted by 0.6 x sus + 0.4 x entropy, descending, followed by the remaining lines in SBFL order.
4. Rank of a bug: position of the first buggy line, 99 if none. No constants.

## Control

The SBFL order over the same lines and the same scores: the strongest equally informed comparison, since it differs from the re-rank only by not using entropy. A floor: the expected Top-1 if the 4-line window were shuffled uniformly (buggy lines in the window over window size), computed exactly per bug.

## Primary endpoint

Paired difference in Top-1 hit rate, re-rank minus SBFL, on the 250-bug cohort at the 4-line window. Numerical target for "supported": a difference above 0 with an exact two-sided McNemar p below 0.05. The paper's Table II gap for this setting is (55 - 24) / 395 = 7.8 points.

## Analysis plan

- Independent unit: the bug. Clustering: bugs sit in 6 Defects4J projects. The primary test does not adjust for project; per-project counts are reported, and a result whose sign flips in 3 or more of the 6 projects is flagged in the write-up.
- Test: exact two-sided McNemar (binomial on discordant bugs). Interval: Wald 95% for the paired difference.
- Minimum detectable effect at n = 250, two-sided alpha 0.05, power 0.8: 2.80 x sqrt(d / 250), which is 5.6 points at the slice discordance d = 0.10 and 7.1 points at its upper bound 0.1624. Both are below the paper's 7.8-point gap, so the design can show an effect of the reported size. Discriminating-power check done on the slice before the seal (results/logs/power-check-dev.txt).
- Design change recorded before the seal: the first design compared replay counts with Table II Top-5. With a 4-line window, Top-5 cannot differ between arms under one first-hit rule, so the primary endpoint moved to Top-1.
- Discordant-pair floor: fewer than 10 discordant bugs gives "inconclusive".
- Equivalence margin for a tie: the 95% interval lies inside plus or minus 3 points.
- Mechanism check: within-window AUC, the share of (buggy, clean) line pairs inside the 4-line window where the buggy line has higher entropy (ties count one half), averaged over cohort bugs whose window holds at least one of each. 95% interval by bootstrap over bugs, 2,000 resamples, seed 0.
- Verdict rules, applied in this order by `verdict()` in scripts/run_extension.py: fewer than 10 discordant bugs, inconclusive; difference above 0 with p below 0.05 and AUC lower bound above 0.5, supported; difference above 0 with p below 0.05 and AUC interval including 0.5, gain without the mechanism; difference below 0 with p below 0.05, refuted; interval inside the margin, tie; otherwise inconclusive.

## Secondary measures

- Top-3 at the 4-line window; Top-1, Top-3 and Top-5 at the 9-line window (the released `filter = 10` cut), same rule and cohort.
- Random-shuffle expected Top-1 at the 4-line window.
- Cohort counts of empty entropy files and of files with no buggy line flagged.
- Full-scale released-rule replay on all 368 or 369 bugs: find_top SBFL counts, and re-rank counts at filters 5 and 10 with and without the constants, from my reimplementation and from the unmodified released script (stdout kept in a gzip receipt). Compared with Table II with no pass or fail threshold, since 26 or 27 of the 395 bugs have no released file.

## Costs

Seconds of CPU on the laptop, no network (inputs are local and hash-checked), no model, under 1 MB of output.

## Rerun tolerance

Everything is deterministic except the bootstrap, which is seeded. A clean rerun in a new results directory must match every count exactly and the AUC interval to within 1e-9.

## Failure handling

- The runner refuses to start if any sealed file changed, if an input hash differs, or if results/extension or results/extension-run.json exists.
- A crash leaves results/extension/ and its progress.jsonl in place; the fix is written as AMENDMENT-1.md and run into a new results directory. Results are never overwritten.
- If the released script fails at full scale, its receipt is kept and the secondary replay reports only the reimplementation counts.

## Validation scope

Released-output replay. Claims cover the authors' released InCoder entropy for SBFL lists on 250 of 368 bugs. No claim about a fresh entropy computation, StarCoder or Code-Llama2, TransferFL or LLMAO, or the 395-bug set of the paper.

## Unrun

- The sealed run itself, not run in this stage: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A clean rerun of it into a second directory.
- Fresh entropy with InCoder 6.7B: out of scope on this CPU.
- TransferFL and LLMAO inputs (fetch command in FEASIBILITY.md), the tie-aware Top-N and the Table IV patch replay (IDEAS.md candidates 2 and 3).
