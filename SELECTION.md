# Paper selection: Claire Le Goues (CMU)

Checked 2026-12-01. I worked speed first: a shortlist of at most 2 papers, taking the first that passes the feasibility gate. She has not named or offered a paper. Both candidates are recent papers she co-authored, and both were already on file for her. The gate: CPU-only Apple laptop, free tools, pip-installable code, public data, a primary experiment under about 15 minutes per run (30 minutes with its clean rerun), no Docker bug benchmark, no Java or compile-from-source toolchain, no wall-clock timing study.

## Candidate 1: Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models

- Venue and year: ICSE 2025, DOI 10.1109/ICSE55347.2025.00089. OpenAlex lists that DOI's source as the ICSE Companion Proceedings, so I have not confirmed which volume it is in. Read version: arXiv 2404.15236v1 (23 Apr 2024), 12 pages.
- Authors: Aidan Z.H. Yang, Sophia Kolak, Vincent J. Hellendoorn, Ruben Martins, Claire Le Goues. Le Goues is author 5 of 5 (last). The PDF's first page gives Carnegie Mellon University for all five, and OpenAlex agrees.
- Open access: https://arxiv.org/abs/2404.15236
- Code and data: Zenodo record 10.5281/zenodo.10851256, version 1.0, published 2024-03-22. Record license: CC-BY-4.0, from the Zenodo record metadata. The zip has no top-level LICENSE file: its top level holds README.md, init_env.sh, requirements.txt and folders. The record is one file, entropy-apr-replication.zip, 850,351,085 bytes, md5 99a6ed4db164171941842c81d034f92f, with 68,775 entries. It also bundles a copy of Defects4J, which carries its own license.txt (not read; not on the reproduced path).
- What is released: the per-line LLM entropy outputs behind the fault localization result (fl_entropy_results/, 9 tool and model folders, 34.7 MB uncompressed), processed suspiciousness scores (fl_scores/score_sbfl, score_transferfl, score_llmao), per-patch entropy files for patch ranking (patches/patches_entropy_shibboleth, 1,290 files; patches_entropy_panther, 1,701 files), and the analysis scripts analysis_notebooks/rq1_fl.py (334 lines) and patch_analysis.ipynb (14 cells).
- Feasibility gate:
  - Authorship: pass (last author, CMU).
  - Access: pass (arXiv PDF).
  - Artifact: pass. The released analysis is plain Python (numpy, pandas, seaborn). The entropy files are released tool outputs, so the re-analysis needs no model.
  - Data: pass for re-analysis. It reads only the released JSON files, with no Defects4J checkout, no Java and no Docker.
  - Compute fit: pass for a released-output replay. This is an estimate, not a run: the RQ1 script loops over about 370 small JSON files per configuration, which should take seconds to a minute. A fresh entropy computation with InCoder 6.7B on a CPU does not fit the time box and is out of scope.
  - Download: the full zip would take hours at the measured 34 KB/s (a 2,000,000-byte range took about 59 s). Range requests let me extract single files, and each one passed its CRC-32 check (3 analysis files plus README.md and requirements.txt so far). RQ1 inputs: 12.6 MB compressed for all nine configurations, or about 1.0 MB for SBFL with InCoder alone. RQ3 Shibboleth inputs: 0.23 MB compressed.
  - Scale: the effect shows at full released scale, since the replay uses the released outputs for all bugs. Table II reports the SBFL Top-5 count rising from 94 to 141 of 395 bugs with InCoder re-ranking (6-filter).
  - Gate result: PASS.
- Substance scores (my quick judgment): scientific value 21/30, centrality 22/25, headroom 15/20, scale invariance 13/15, application and fit 8/10. Total 79/100.
  - Centrality: the paper sits in her core area, automated program repair, and she is the last author.
  - Headroom: the released script starts its Top-N counters at fixed per-tool constants (see READ_COVERAGE.json open questions), so a replay can test whether Table II follows from the released files alone.
  - Scale invariance: the replay runs at full scale. A fresh check would need a smaller model, and the effect may change with model size.

## Candidate 2: Fast, Fine-Grained Equivalence Checking for Neural Decompilers

- Venue and year: arXiv preprint 2501.04811v1 (8 Jan 2025), 23 pages. I verified no peer-reviewed venue.
- Authors: Luke Dramko and Claire Le Goues (Carnegie Mellon University), Edward J. Schwartz (Carnegie Mellon University Software Engineering Institute), per the PDF's first page. Le Goues is author 2 of 3.
- Open access: https://arxiv.org/abs/2501.04811
- Code: https://github.com/squaresLab/codealign, commit aba02f98c0c7e1b5f25334f5987d46ed542373a0. There is no LICENSE, LICENSE.md, LICENSE.txt or COPYING file, and setup.py has no license field. Evaluation repo: https://github.com/squaresLab/codealigneval, commit 499e4fdc0dbae7f3cbf5b9d228d85eb8bd26c5c8. It has no LICENSE or LICENSE.md at its root, and it bundles a modified KLEE that has its own LICENSE.TXT. Without a license, the code can only be used in private/.
- Data: POJ-104 from CodeXGLUE (a 52,000-line copy is in the repo) and the Idioms datasets on Zenodo record 15683630 (license not checked).
- Feasibility gate:
  - Authorship: pass. Access: pass.
  - Artifact: fails the license check for public use.
  - Compute fit: fail.
    - The main comparison, against symbolic execution, needs a modified KLEE built from source on LLVM 14 with uClibc. That is a compile-from-source toolchain.
    - The neural decompilation experiment fine-tunes CodeT5 models with fp16 on a GPU.
    - The runtime experiment is a wall-clock timing study.
  - Gate result: FAIL.
- Substance scores (my quick judgment; moot after the gate): scientific value 20/30, centrality 14/25, headroom 12/20, scale invariance 9/15, application and fit 5/10. Total 60/100.

## Decision

Chosen paper: Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models (Yang, Kolak, Hellendoorn, Martins, Le Goues; arXiv 2404.15236v1; ICSE 2025).

Why it won: it is the first candidate, and it passes the gate. Its main result, entropy re-ranking of fault localization in Table II, can be replayed from released tool outputs under CC-BY-4.0 with plain Python on a CPU. Candidate 2 fails the gate: its primary experiment needs a KLEE and LLVM build, and its code has no license.

Proposed primary experiment, labelled `proposed` until it runs: a released-output replay of Table II for SBFL with InCoder entropy (Top-1, Top-3, Top-5), with and without the script's built-in counter constants. A possible second check is the RQ3 entropy-delta ranking of the 1,290 Shibboleth patches (Table IV). The design stage decides.
