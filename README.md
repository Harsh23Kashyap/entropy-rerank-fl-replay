# Entropy re-rank replay for SBFL fault localization

An independent study of "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models" (Yang, Kolak, Hellendoorn, Martins and Le Goues; arXiv 2404.15236v1, ICSE 2025). It replays the paper's fault localization result (Table II, SBFL with InCoder entropy) from the authors' released files, then tests one question the paper's counting leaves open. It includes a static site with a bench for single bugs.

## The question

The paper re-ranks the SBFL top lines by 0.6 x suspiciousness + 0.4 x InCoder entropy. In the released script, the SBFL and re-rank counts start from different per-tool constants. When both orders are scored by one rule (rank of the first buggy line, no constants), does the re-rank still put a buggy line at rank 1 more often?

## The finding

On a sealed held-out cohort of 250 bugs (of 368 with a released entropy file), at the 4-line window:

- Re-rank Top-1: 32 of 250 bugs (12.8%).
- Control, the SBFL order over the same lines and scores: 19 of 250 bugs (7.6%).
- Paired difference +5.2 percentage points, Wald 95% CI +1.5 to +8.9, exact McNemar p = 0.0106 (18 bugs where only the re-rank hits, 5 where only the SBFL order hits).
- A random shuffle of each window gives 18.6 expected Top-1 hits of 250, close to the SBFL order's 19.
- Only 105 of 250 cohort bugs can score for either order: 96 have an empty released entropy file and 49 flag no buggy line.

The paper's Table II gap for this setting, 7.8 points, lies inside the 95% CI. Per project, the difference is positive in 5 of 6 Defects4J projects and negative in Mockito (2 against 3 of 19 bugs); no single project reaches p below 0.05. FINDINGS.md and CLAIMS.md have the full numbers.

## What was reproduced, extended and built

- Reproduced: the unmodified released `rq1_fl.py` ran on the released files, and a reimplementation agrees with it on all 15 counts they share. The SBFL counts match Table II (24, 61 and 94 for Top-1, Top-3 and Top-5). The re-rank counts under the released rules are 28, 65 and 75 against Table II's 55, 117 and 141. The released entropy files cover 368 of the paper's 395 bugs, and this replay cannot show which inputs or script version produced Table II, so it is reported as a difference in setup.
- Extended and measured: the sealed one-rule comparison above, with a within-window AUC as the mechanism check (0.75 over 52 windows, bootstrap 95% CI 0.663 to 0.827) and secondary Top-3, Top-5 and 9-line window counts.
- Built: a static site (website/) that states the paper's result and ours with the one chart, and a bench where a visitor picks a cohort bug, compares its SBFL order with the re-rank, plays the re-rank and exports the case as JSON with provenance.

No InCoder entropy was computed here. Every entropy value is the authors' released one.

## Install and run

Needs Python 3.12, uv 0.11 or later, Node with npm, and network access to zenodo.org. You do not need a GPU, Java or Docker.

```
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12 && cd ..
environment/.venv/bin/python scripts/fetch_inputs.py \
  --out private/third_party/entropy-apr-replication-partial \
  --cd-cache private/third_party/entropy-apr-replication-partial/_central_directory.bin \
  --manifest "$(mktemp -d)/inputs-manifest-check.json" \
  entropy-apr-replication/fl_entropy_results/results_sbfl_incoder/ \
  entropy-apr-replication/fl_scores/score_sbfl/
```

The fetch reads about 11 MB by HTTP range requests from Zenodo record 10851256 and checks each file's CRC-32. Compare the aggregate hash it writes with the one in `environment/inputs-manifest.json` (1,106 files). The released `analysis_notebooks/rq1_fl.py` is fetched by a second run of the same command with the prefix `entropy-apr-replication/analysis_notebooks/rq1_fl.py`; its sha256 is in FEASIBILITY.md.

- Tests: `environment/.venv/bin/python -m pytest -q tests` (12 tests). The tests and `scripts/run_extension.py` import a seal check (`prt.integrity`) from the study toolkit, which is not part of this repository, so they need that toolkit on `PYTHONPATH`.
- Validator: `python3 validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"` recomputes the results from the raw entropy files with the standard library only.
- Sealed run and rerun: `scripts/run_extension.py` refuses to start if a sealed file changed or `results/extension` exists. The clean rerun copied the sealed files to a fresh tree; `validate/compare_rerun.py` compared the two runs.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview`. `SITE_BASE` sets the base path at build time (default `./`).
- Bench export check: `python3 website/tools/check_export.py <case-export.json>`.

## Evidence labels

- `released-output replay`: computed here from the authors' released entropy and SBFL files.
- `separately implemented local validation`: recomputed by `validate/validate_extension.py`, which imports nothing from `src/` or `scripts/` (26 of 26 checks passed, 6 of 6 planted corruptions rejected).
- `clean rerun`: a second run from a fresh copy of the sealed files gave byte-identical `summary.json` and `per_bug.jsonl`.
- `actual local execution`: the unmodified released script, run here.
- `unrun`: a fresh InCoder 6.7B entropy run.

## Limits

- The main limit: 105 of 250 cohort bugs can score at all. The cohort is also 250 of 368 released bugs, not the paper's 395.
- The claims cover released InCoder entropy for SBFL lists only: no StarCoder or Code-Llama2, no TransferFL or LLMAO, no patch ranking.
- The replay takes the released entropy as given, so it tests the ranking rule, not whether InCoder produces those values.
- The clean rerun used the same locked environment, not a new build.

## Licenses and credits

Our code is under the MIT license (LICENSE). The replication package is CC-BY-4.0 (Zenodo DOI 10.5281/zenodo.10851256); the site quotes released lines from it unchanged. Details: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models"; not affiliated with or endorsed by its authors.
