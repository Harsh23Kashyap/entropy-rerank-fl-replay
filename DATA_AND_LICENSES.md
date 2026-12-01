# Data and licenses

| Item | Source | License | Where it is used | Shipped in the public release |
|---|---|---|---|---|
| Released InCoder entropy for SBFL lists (`fl_entropy_results/results_sbfl_incoder/`) and SBFL scores (`fl_scores/score_sbfl/`), 1,106 files | Zenodo record 10851256, DOI 10.5281/zenodo.10851256, by Yang, Kolak, Hellendoorn, Martins and Le Goues | CC-BY-4.0 | inputs to every result; hashes in `environment/inputs-manifest.json` | No. Fetched by `scripts/fetch_inputs.py` into `private/third_party/entropy-apr-replication-partial/` |
| Released `analysis_notebooks/rq1_fl.py` | same Zenodo record | CC-BY-4.0 | run unmodified for the full-scale replay; sealed in `results/freeze.json` | No. Fetched the same way; sha256 in FEASIBILITY.md |
| SBFL top four lines for 154 cohort bugs (code text, `sus_score`, `entropy`, `is_bug_line`) | copied unchanged from the released entropy files | CC-BY-4.0 | `website/build/windows.json`, `website/public/data.json` and the bench | Yes, with attribution in THIRD_PARTY_NOTICES.md |
| Quoted Java lines | Defects4J subject projects: Closure Compiler, Apache Commons Lang, Apache Commons Math, JFreeChart, Mockito, Joda-Time | each project's own open source license | single lines on the bench, quoted for analysis | Yes, as single lines |
| Paper texts | arXiv 2404.15236v1 (studied) and 2501.04811v1 (rejected candidate) | as distributed by arXiv; license not checked here | read for the method; the PDFs stay in `private/papers/` | No |
| codealign and codealigneval sources (rejected candidate) | their public repositories | no license found | read only, during selection | No. Kept in `private/third_party/` |
| Results, scripts, validators, tests, site code and documents written for this study | this study | MIT (LICENSE) | everything else | Yes |

The study's own outputs under `results/` are derived from CC-BY-4.0 data; reuse them with credit to the replication package above.
