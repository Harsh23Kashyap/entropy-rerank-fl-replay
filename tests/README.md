# tests

`test_fl_replay.py`: 12 unit tests for `src/fl_replay.py` and `scripts/run_extension.py`: first and last hit, stable order on ties, the re-rank score, Top-5 not changing under a 4-line window, the released shadowed variable, tie collapsing in `find_top`, McNemar and its interval, the development split, the verdict rules, the preflight refusals, the arm summary and bootstrap, and the 250-bug cohort.

Run from the package folder after building the environment:

```
PYTHONPATH=../../toolkit environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

Expected: `12 passed`. The toolkit path is needed because `run_extension.py` imports `prt.integrity`. The file is sealed in `results/freeze.json`.
