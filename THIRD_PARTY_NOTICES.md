# Third-party notices

## Data quoted on the site

- Replication package for "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models" by Yang, Kolak, Hellendoorn, Martins and Le Goues. Zenodo record 10851256, DOI 10.5281/zenodo.10851256, license CC-BY-4.0. The site's bench quotes, for each of 154 cohort bugs, the SBFL top four lines from `fl_entropy_results/results_sbfl_incoder/<project>/<bug>/entropy.json`: the code text, `sus_score`, `entropy` and `is_bug_line`. They are copied unchanged into `website/build/windows.json` and `website/public/data.json`; only the selection of four lines per bug and the two orderings are ours.
- The quoted code lines come from the Defects4J subject projects (Closure Compiler, Apache Commons Lang, Apache Commons Math, JFreeChart, Mockito and Joda-Time). Each project keeps its own open source license; single lines are quoted for analysis only.

## Design method

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed CC BY 4.0, read at commit 620163e from the toolkit's reference copy: `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md`. The site's direction, its nine-pass review and `website/UNSLOP_REVIEW.md` follow that checklist. No Unslop code or images are shipped in the site.

## Build tools

- Vite (MIT license) and TypeScript (Apache License 2.0), installed from npm as development dependencies; versions are pinned in `website/package-lock.json`. Neither is bundled into the built pages beyond Vite's own module loader output.

## Analysis code and environment

- The released `analysis_notebooks/rq1_fl.py` from the same Zenodo record (CC-BY-4.0) is run unmodified by `scripts/released_driver.py`. It is fetched into `private/third_party/` and is not copied into this repository.
- Python packages locked in `environment/uv.lock` and installed by `uv sync`, not bundled: numpy 2.5.5 (BSD-3-Clause), pytest 9.2.0 (MIT), pluggy 1.7.0 (MIT), iniconfig 2.3.1 (MIT), packaging 26.4 (Apache-2.0 or BSD-2-Clause), pygments 2.21.0 (BSD-2-Clause) and colorama 0.4.6 (BSD-3-Clause).
