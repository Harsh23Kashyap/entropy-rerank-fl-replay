# Findings

Paper: "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models" (arXiv 2404.15236v1, ICSE 2025). Inputs: the authors' replication package, Zenodo 10.5281/zenodo.10851256 (CC-BY-4.0). Evidence type for everything below: released-output replay. No InCoder entropy was computed here; every entropy value is the authors' released one.

## Primary result

Question: when the SBFL order and the InCoder entropy re-rank are scored by one rule (rank of the first buggy line, no counter constants), does re-ranking the SBFL top 4 lines by 0.6 x suspiciousness + 0.4 x entropy put a buggy line at rank 1 more often?

On the sealed 250-bug held-out cohort (250 of 368 bugs with a released entropy file), at the 4-line window:

- Re-rank Top-1: 32 of 250 bugs (12.8%).
- Control, the SBFL order over the same lines and scores: 19 of 250 bugs (7.6%).
- Paired difference: +5.2 percentage points, Wald 95% CI +1.5 to +8.9. Discordant bugs: 18 where only the re-rank hits, 5 where only the SBFL order hits. Exact two-sided McNemar p = 0.0106.
- The 23 discordant bugs clear the floor of 10 set in PROTOCOL.md, so the result is not below the precision floor.
- Floor: a uniform shuffle of each 4-line window gives 18.6 expected Top-1 hits of 250, close to the SBFL order's 19.
- Mechanism check: inside the 4-line window, buggy lines have higher released entropy than clean lines with a mean AUC of 0.75 over the 52 windows that hold both kinds of line (bootstrap 95% CI 0.663 to 0.827, 2,000 resamples, seed 0).
- Verdict under the sealed rules: supported (difference above 0, p below 0.05, AUC lower bound above 0.5).
- The paper's Table II gap for this setting, (55 minus 24) of 395 bugs, is 7.8 points. That value lies inside our 95% CI.

Two checks back this result. A separately implemented local validation recomputed it from the raw entropy files (26 of 26 checks passed, 6 of 6 planted corruptions rejected). A clean rerun from a fresh copy of the sealed files reproduced summary.json and per_bug.jsonl byte for byte.

## Per project

The Top-1 difference is positive in 5 of 6 Defects4J projects and negative in Mockito (re-rank 2, SBFL order 3, of 19 bugs). No single project reaches p below 0.05. One project with the opposite sign is under the PROTOCOL.md flag threshold of 3. The primary test does not adjust for project.

## Secondary measures (same cohort and rule; p values unadjusted)

- 4-line window, Top-3: re-rank 53, SBFL order 46, of 250 (8 and 1 discordant, p = 0.039).
- 4-line window, Top-5: 59 and 59, equal by construction, so it is not a test of the question.
- 9-line window: Top-1 38 and 19 (p = 0.0019), Top-3 64 and 46 (p = 0.0009), Top-5 75 and 59 (p = 0.0009), re-rank first in each pair.

## Full-scale replay against Table II (methods note, no pass or fail threshold)

This replay ran the unmodified released rq1_fl.py and a reimplementation on all released files: 368 entropy files and 369 SBFL score files, against 395 bugs in Table II. The two agree on all 15 counts they share.

- SBFL Top-1/3/5 from the released find_top: 24/61/94, the same as Table II.
- Re-rank counts under the released rules, with the per-tool counter constants: 28/65/75 at the released filter 5 setting and 27/60/80 at filter 10. Table II's InCoder re-rank rows are 55/117/141 (labelled 6-filter) and 50/98/133 (10-filter). Without the constants the replay gives 30/71/83 and 29/66/88.
- Entropy-only counts printed by the released script: 25/61/76, against Table II's 38/90/116.
- Even if all 27 bugs with no released entropy file were hits, the filter 5 Top-3 count with constants would be 92, below Table II's 117.

This is a difference in setup that the replay cannot resolve: it used the files and script as published on Zenodo, and it cannot show which inputs or script version produced Table II. The Table II comparison is outside the primary endpoint and does not change the primary result.

## What failed

- On the 70-bug development slice, under the released rules without constants, the Table II ordering did not appear: re-rank 3/13/17 against SBFL 4/13/20 at filter 5. The two arms there use different counting rules, which is why the sealed design scores both arms by one rule.
- Two of three development-slice baseline attempts failed in my own driver and reimplementation before the third ran; receipts are kept.
- The first input fetch failed on a dropped connection; the second, with resumable retries, finished.
- In the released script's re-rank branch, a reused variable name makes the SBFL-side counters print 3/222/220 for Top-1/3/5 at filter 5 (Top-3 above Top-5), so they are not ranks. They are not used in any result here.

## Limits

- Only 105 of 250 cohort bugs can score for either arm: 96 have an empty released entropy file and 49 flag no buggy line, so both arms miss those 145.
- The cohort is 250 of 368 released bugs, not the paper's 395 bugs. The 48 reserve bugs were not scored.
- The claims cover the released InCoder entropy for SBFL lists only. Nothing here covers a fresh entropy computation, StarCoder or Code-Llama2, TransferFL or LLMAO, or the patch ranking results.
- The clean rerun used the same locked environment rather than a new build. The released-script subprocess received only PATH, so the bytecode settings did not reach it.
- The full-scale counts without the constants are checked only by my reimplementation, not by the separate validator.

## Unrun

- Fresh InCoder 6.7B entropy computation: out of scope on this CPU; no command written.
- TransferFL and LLMAO inputs, and the StarCoder and Code-Llama2 entropy files: `python3 scripts/fetch_inputs.py --out private/third_party/entropy-apr-replication-partial --cd-cache private/third_party/entropy-apr-replication-partial/_central_directory.bin --manifest environment/inputs-manifest-more.json entropy-apr-replication/fl_entropy_results/ entropy-apr-replication/fl_scores/score_transferfl/ entropy-apr-replication/fl_scores/score_llmao/`
- A tie-aware Top-N and the Table IV patch replay on the 1,290 Shibboleth patches (IDEAS.md candidates 2 and 3): not designed; no command.
- A project-adjusted test of the primary endpoint: not in the sealed protocol.
