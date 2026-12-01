# src

`fl_replay.py`: the reimplementation used by the sealed run. It reads the released entropy and SBFL score files, builds each bug's SBFL top-k window (k = 4 for the primary endpoint, 9 for a secondary one), scores the SBFL order and the 0.6 x suspiciousness + 0.4 x entropy re-rank by one first-hit rule, and computes the McNemar test, the shuffle floor and the within-window AUC. It also reproduces the released script's counts at full scale. Standard library only.

It is sealed in `results/freeze.json`; do not edit it. Run it through `scripts/run_extension.py`, and test it with `tests/`.
