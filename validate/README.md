# validate

- `validate_extension.py`: a separate check of the sealed run, written from PROTOCOL.md and the raw entropy files. Standard library only; it imports nothing from `src/` or `scripts/`. It recomputes the cohort, every per-bug row, the primary endpoint, the secondary measures, the per-project blocks and the floor, and it plants 6 corruptions that it must reject. Usage: `python3 -B validate/validate_extension.py [run dir] [output json]`, defaults `results/extension` and `results/extension-validation.json`. Pass an output path in a temporary folder to keep the first validation file unchanged.
- `compare_rerun.py`: compares the first run with the clean rerun in `results/rerun-1/` and writes `results/rerun.json`. It refuses to overwrite an existing `results/rerun.json`.
