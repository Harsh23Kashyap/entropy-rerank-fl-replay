# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access to zenodo.org. No GPU, no Java, no Docker.

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
cd ..
environment/.venv/bin/python scripts/fetch_inputs.py \
  --out private/third_party/entropy-apr-replication-partial \
  --cd-cache private/third_party/entropy-apr-replication-partial/_central_directory.bin \
  --manifest /tmp/inputs-manifest-check.json \
  entropy-apr-replication/fl_entropy_results/results_sbfl_incoder/ \
  entropy-apr-replication/fl_scores/score_sbfl/
```

Then compare the aggregate_sha256 in /tmp/inputs-manifest-check.json with the one in environment/inputs-manifest.json (6f651ee60f7ecfe8e8b1ff74a75784f943f43133652b116c1b49520c603016c7). The released analysis_notebooks/rq1_fl.py is fetched the same way with the prefix `entropy-apr-replication/analysis_notebooks/rq1_fl.py`; its sha256 is in FEASIBILITY.md.

Run the tests with `environment/.venv/bin/python -m pytest -q tests`. The sealed run is `environment/.venv/bin/python scripts/run_extension.py`; it refuses to start if any sealed file changed or if results/extension already exists.

The range fetch reads about 11 MB in total. If Zenodo drops a connection, the script resumes that range up to 6 times.
