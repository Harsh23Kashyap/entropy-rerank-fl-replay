# Exposure ledger

What was seen before the seal, and by which step. Bug ids for the development slice are listed in results/baseline-dev.json.

| Date | Step | Bugs seen | What was seen |
|---|---|---|---|
| 2026-12-01 | Range extraction (scripts/fetch_inputs.py) | none scored | File names and counts only: 368 entropy files, 369 score folders |
| 2026-12-01 | Baseline fidelity, attempts 1 to 3 (scripts/run_baseline.py) | 70 development-slice bugs | Released-rule and reimplementation counts; empty-file count |
| 2026-12-01 | Discriminating-power check (results/logs/power-check-dev.txt) | the same 70 bugs | Common-rule Top-1 discordant pairs (3 and 4 at a 4-line window), within-window AUC, empty and no-buggy-line counts |
| 2026-12-01 | Structure check | 1 file (Closure-61, in the held-out pool) | Opened as text to read its keys; it was empty, so nothing was read. No score or label from the held-out pool was seen |

Held out until the sealed run: the 298 bugs outside the development slice. The full-scale Table II replay has not been run.
