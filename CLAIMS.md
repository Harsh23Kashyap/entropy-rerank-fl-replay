# Claims

Each sentence below may appear on the site or in the email. claims.json holds the same text with evidence pointers and display values. Evidence type for every result: released-output replay of the authors' Zenodo package (10.5281/zenodo.10851256); no entropy was computed here.

| ID | Sentence | Label | Evidence |
|---|---|---|---|
| C1 | On 250 held-out bugs, re-ranking the SBFL top 4 lines with the authors' released InCoder entropy put a buggy line first for 32 bugs (12.8%), against 19 bugs (7.6%) for the SBFL order on the same lines and scores. | released-output replay; separately implemented local validation; clean rerun | results/extension/summary.json primary_top1_k4; results/extension-validation.json; results/rerun.json |
| C2 | The paired difference is +5.2 percentage points (Wald 95% CI +1.5 to +8.9; exact McNemar p = 0.0106, from 18 against 5 discordant bugs). | released-output replay; separately implemented local validation; clean rerun | summary.json primary_top1_k4; extension-validation.json recomputed |
| C3 | The paper's Table II gap for this setting, 7.8 points, lies inside that interval. | released-output replay; separately implemented local validation | PROTOCOL.md Primary endpoint; private/notes/reading-notes.md (Table II read from the page image) |
| C4 | Inside the 4-line window, buggy lines have higher released entropy than clean lines: mean AUC 0.75 over 52 windows (bootstrap 95% CI 0.663 to 0.827). | released-output replay; clean rerun | summary.json mechanism_within_window_auc_k4; rerun.json tolerances (1e-9) |
| C5 | Shuffling each 4-line window at random gives 18.6 expected Top-1 hits of 250, close to the SBFL order's 19. | released-output replay; separately implemented local validation; clean rerun | summary.json secondary.random_shuffle_expected_top1_k4 |
| C6 | Only 105 of 250 cohort bugs can score for either method: 96 have an empty released entropy file and 49 flag no buggy line. | released-output replay; separately implemented local validation; clean rerun | summary.json cohort; per_bug.jsonl |
| C7 | The Top-1 difference is positive in 5 of 6 Defects4J projects and negative in Mockito (2 against 3 of 19 bugs); no single project reaches p below 0.05. | released-output replay; separately implemented local validation; clean rerun | summary.json per_project_top1_k4, projects_with_opposite_sign |
| C8 | At the 9-line window, Top-1 is 38 against 19 bugs of 250 (unadjusted p = 0.0019). | released-output replay; separately implemented local validation; clean rerun | summary.json secondary.k9.top1 |
| C9 | Running the released script on the released files gives the same SBFL counts as Table II (24, 61 and 94 for Top-1, Top-3 and Top-5) but re-rank counts of 28, 65 and 75 against Table II's 55, 117 and 141; the released entropy files cover 368 of the paper's 395 bugs. | released-output replay; actual local execution; separately implemented local validation; clean rerun | summary.json secondary.full_scale_table2_replay; released-full-receipt.json.gz; reading-notes.md Table II |
| C10 | No entropy was computed here: a fresh InCoder 6.7B run is unrun on this laptop's CPU. | unrun | PROTOCOL.md Unrun |

## Handling notes

- C9 is a difference in setup, not a headline. It goes in methods or limits only, next to the reasons the replay cannot resolve it: 368 of 395 bugs have a released entropy file, and the replay cannot show which inputs or script version produced Table II. LOCAL_STATUS.json carries sensitive_finding for this reason.
- C8 is one of five secondary comparisons; none of their p values is adjusted for multiple comparisons.
- The full-scale counts without the counter constants are not claimed anywhere, because only my reimplementation checks them.
