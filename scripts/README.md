# scripts

- `fetch_inputs.py`: reads the Zenodo zip by HTTP range requests and extracts the named members, checking each file's CRC-32 and writing a sha256 manifest. Arguments: `--out`, `--cd-cache`, `--manifest` and one or more member prefixes.
- `run_extension.py`: the sealed run. It checks the seal and the input hashes, then writes `results/extension/`. It refuses to start if a sealed file changed or `results/extension` exists. It imports `prt.integrity` from the study toolkit, so put the toolkit on `PYTHONPATH`.
- `released_driver.py`: runs the authors' released `rq1_fl.py` functions, unmodified, inside a folder laid out like the replication zip. `run_extension.py` and `run_baseline.py` call it in a subprocess and keep a receipt (exit code, stdout, stderr, input hashes).
- `run_baseline.py`: baseline fidelity on the 70-bug development slice, the released functions against `src/fl_replay.py` on the same files (receipts in `results/receipts/`).

`run_extension.py` and `released_driver.py` are sealed in `results/freeze.json`; do not edit them.
