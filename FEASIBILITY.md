# Feasibility

Checked 2026-12-01 on the CPU-only Apple laptop (macOS 26, arm64).

## Tools and versions

- Python 3.12.13 (uv-managed CPython), uv 0.11.31.
- Locked in environment/uv.lock (sha256 68f4f685093591388712d6f6eb8de5d3b843dbc2813bdadd4787a57da95dd495): numpy 2.5.5, pytest 9.2.0, pluggy 1.7.0, pygments 2.21.0, iniconfig 2.3.1, packaging 26.4, colorama 0.4.6.
- The authors' requirements.txt pins numpy 1.23.5, pandas 1.5.3, torch 2.0.1 and transformers 4.36.0. Only numpy is needed by the released rq1_fl.py (one `np.var` call for a printed variance). numpy 2.5.5 ran it without error on the development slice, and the variance line is not used in any comparison.

## Install commands used

```
cd environment
uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
```

## Inputs, pinned

- Source: Zenodo record 10.5281/zenodo.10851256, version 1.0, file entropy-apr-replication.zip, 850,351,085 bytes, md5 99a6ed4db164171941842c81d034f92f, CC-BY-4.0.
- Read by HTTP range requests with scripts/fetch_inputs.py: the zip64 end record, the 9,781,965-byte central directory (68,775 entries; kept at private/third_party/entropy-apr-replication-partial/_central_directory.bin, sha256 69efff40db7af9b489f8cad976f1c95b1a6a1adb2b48798df6ccbe9f510dcd87), then the members under two prefixes.
- Extracted: fl_entropy_results/results_sbfl_incoder/ and fl_scores/score_sbfl/, 1,106 files, 1,008,893 bytes compressed, every file checked against its CRC-32. Per-file sha256 and the aggregate sha256 6f651ee60f7ecfe8e8b1ff74a75784f943f43133652b116c1b49520c603016c7 are in environment/inputs-manifest.json. The sealed runner rechecks every file hash before it starts.
- Released script: analysis_notebooks/rq1_fl.py, sha256 31fc790717da9a0620d7fdedad63c53cbc1e27c6357d72b9bcfb2d252f3b75b8, run unmodified.
- Counts: 368 bugs have an entropy.json in results_sbfl_incoder; 369 bugs have sus.json and metadata.json in score_sbfl; 368 bugs are in both.

## Preflight results

- First fetch attempt failed with `http.client.IncompleteRead` on a central directory chunk (log overwritten by the second attempt; noted here). The second attempt, with resumable retries and 512 KiB chunks, finished with exit 0 (results/logs/fetch_inputs.log).
- Unit tests: `environment/.venv/bin/python -m pytest -q tests`, 10 passed.
- Baseline on the development slice: 3 attempts, receipts kept in results/receipts/. Attempts 1 and 2 failed for reasons in my driver and reimplementation, not in the released code (see BASELINE_FIDELITY.md). Attempt 3 ran to the end.
- Disk: 19 MB for the extracted inputs and the central directory copy; 121 MB for the whole package including environment/.venv. Nothing was written to the shared cache.

## Out of scope

- A fresh entropy computation (InCoder 6.7B, StarCoder 15.5B, Code-Llama2 7B) does not fit a CPU-only laptop in the time box: unrun.
- TransferFL and LLMAO inputs, and the StarCoder and Code-Llama2 entropy files, were not extracted: unrun. Command: `python3 scripts/fetch_inputs.py --out private/third_party/entropy-apr-replication-partial --cd-cache private/third_party/entropy-apr-replication-partial/_central_directory.bin --manifest environment/inputs-manifest-more.json entropy-apr-replication/fl_entropy_results/ entropy-apr-replication/fl_scores/score_transferfl/ entropy-apr-replication/fl_scores/score_llmao/`
