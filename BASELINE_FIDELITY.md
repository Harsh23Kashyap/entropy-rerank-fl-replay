# Baseline fidelity: Table II, SBFL with InCoder entropy

Written on 2026-12-01 before the baseline ran. The runner records this file's sha256 as it was when the run started.

## Reported

Table II of arXiv 2404.15236v1 (page 6, read from the page image). Counts are out of 395 Defects4J v1.2 bugs:

| Row | Top-1 | Top-3 | Top-5 |
|---|---|---|---|
| SBFL (Ochiai), no re-rank | 24 | 61 | 94 |
| SBFL with InCoder, 10-filter | 50 | 98 | 133 |
| SBFL with InCoder, 6-filter | 55 | 117 | 141 |
| InCoder entropy only | 38 | 90 | 116 |

The abstract's 50% Top-5 gain is 141 over 94.

## Ours

- Evidence label: released-output replay. No entropy is recomputed. The inputs are the authors' released InCoder entropy files (fl_entropy_results/results_sbfl_incoder, 368 bugs with an entropy.json) and processed SBFL scores (fl_scores/score_sbfl, 369 bugs), range-extracted from Zenodo 10.5281/zenodo.10851256 with CRC-32 checks. Aggregate sha256 of the 1,106 extracted files is in environment/inputs-manifest.json.
- Slice: the development slice only, 70 of the 368 bugs, chosen by `sha256("split-v1:<Project>-<Bug>")`, first 8 hex digits, mod 5 equal to 0 (src/fl_replay.py, `in_dev_slice`). The other 298 bugs are held out for the sealed protocol.
- Two pipelines on the same 70 bugs:
  1. The authors' released functions (`find_top`, `get_samples` from analysis_notebooks/rq1_fl.py, unmodified), run on a directory of links to the slice's files. Filters 5 and 10, as in the script's main block.
  2. My reimplementation (src/fl_replay.py) of the same rules.
- Differences from the paper's setting: 70 bugs instead of 395, so counts are not comparable to Table II in size. The per-tool constants in `get_samples` (SBFL: -2, -6, -8 for Top-1, Top-3, Top-5) are full-set adjustments, so the ordering check below uses counts without them; counts with them are also reported.
- A code-reading prediction, an authored diagnostic until this run tests it: in `get_samples` the loop `for sus in entire_sus` reuses the name `sus`, so the SBFL counters test the last line's suspiciousness score instead of a rank. If the scores are at most 1, the Top-3 and Top-5 "sus" counters will equal the number of bugs plus the constant.

## Tolerance

Stated before running:

1. Pipeline agreement: my reimplementation must give exactly the same counts as the released functions for every printed quantity (find_top Top-1/3/5; get_samples re-rank Top-1/3/5 at filters 5 and 10 with constants; entropy-only Top-1/3/5). Tolerance 0, since both are deterministic code on the same files.
2. Ordering: on the slice, under the released rules without constants, the re-rank count at filter 5 must be at least the find_top SBFL count for Top-1, Top-3 and Top-5, as Table II's direction implies. If one of the three fails, the ordering is not reproduced on the slice and the discrepancy goes to the protocol.
3. Full-scale counts are not compared here. They are a secondary measure of the sealed run, so the 298 held-out bugs stay unseen.

## Verdict

Filled after the run, below this line.

Run: `environment/.venv/bin/python scripts/run_baseline.py`, 2026-12-01, attempt 3 of 3. Output results/baseline-dev.json; receipt results/receipts/baseline-dev-released-attempt3.json.gz; progress results/logs/baseline-dev.jsonl. This file's sha256 at the start of attempt 3 was ac9c7ab77fbc8b1ca31177d1a0908f40d707f19ef516310cb67fbc2be9df6d82 (attempt 1 logged the same file before any results were known).

Failed attempts, kept:

- Attempt 1: the released `find_top` found no files because it walks with `os.walk`, which does not follow linked directories, and my output parser failed. Receipt renamed to baseline-dev-released-attempt1.json.gz.
- Attempt 2: my reimplementation crashed on empty entropy.json files. The released code handles them by keeping the bug rank 99.

Counts on the 70-bug development slice (Top-1 / Top-3 / Top-5):

| Quantity | Released functions | Reimplementation |
|---|---|---|
| find_top SBFL | 4 / 13 / 20 | 4 / 13 / 20 |
| Entropy only, filter 5 | 3 / 11 / 14 | 3 / 11 / 14 |
| In-script SBFL counters (shadowed `sus`), filter 5 and 10 | -1 / 40 / 38 | -1 / 40 / 38 |
| Re-rank, filter 5, with constants | 1 / 7 / 9 | 1 / 7 / 9 |
| Re-rank, filter 10, with constants | 1 / 6 / 11 | 1 / 6 / 11 |
| Re-rank, filter 5, without constants | not printed by the script | 3 / 13 / 17 |
| Re-rank, filter 10, without constants | not printed by the script | 3 / 12 / 19 |

1. Pipeline agreement: within tolerance. 6 of 6 printed quantities match exactly.
2. Ordering: not reproduced on the slice. At filter 5 without constants the re-rank gives 3 against 4 (Top-1), 13 against 13 (Top-3) and 17 against 20 (Top-5). Only Top-3 meets "at least the SBFL count", and it ties.
3. The code-reading prediction held: the in-script SBFL counters read 40 and 38 for Top-3 and Top-5, which is 46 bugs plus the constants -6 and -8. 46 of 70 slice files are non-empty; 24 are empty.

Decision: the reported ordering cannot be checked at full scale without exposing the held-out bugs, so the full-scale Table II replay moves into the sealed protocol as a secondary measure. The primary question changes from "does the replay match Table II" to "does the re-rank beat SBFL when both are scored by one rule" (PROTOCOL.md).
