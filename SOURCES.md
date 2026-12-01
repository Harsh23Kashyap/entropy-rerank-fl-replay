# Sources

All checked or downloaded on 2026-12-01.

## Professor pages

- https://www.cs.cmu.edu/~clegoues/ (HTTP 301 to https://clairelegoues.com/). Used for title, department, email and contact note.
- https://s3d.cmu.edu/people/core-faculty/legoues-claire.html. Used for the directory title, office and email.

## Chosen paper

- Yang, Kolak, Hellendoorn, Martins, Le Goues. "Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models".
  - arXiv 2404.15236v1, https://arxiv.org/pdf/2404.15236v1, PDF sha256 c63762e882834ec1e74c403b9c203b267f90a5b2fec18c159aa957cd30aa4f6c, 12 pages. arXiv license not checked, so the PDF stays in private/papers/.
  - Used for: method, evaluation, limitations, reported numbers.
- https://arxiv.org/abs/2404.15236. Used for metadata (v1 submitted 23 Apr 2024, author list).
- OpenAlex record for DOI 10.1109/ICSE55347.2025.00089 (https://api.openalex.org/works/https://doi.org/10.1109/ICSE55347.2025.00089). Used for: author affiliations (all Carnegie Mellon University) and the venue label.

## Chosen paper's replication package

- Zenodo record 10.5281/zenodo.10851256, https://zenodo.org/records/10851256 (metadata from https://zenodo.org/api/records/10851256).
  - Version 1.0, published 2024-03-22, license CC-BY-4.0.
  - File: entropy-apr-replication.zip, 850,351,085 bytes, md5 99a6ed4db164171941842c81d034f92f.
  - I did not download the whole zip. I read its central directory (68,775 entries) by HTTP range requests and extracted single files by range, each checked against its CRC-32, into private/third_party/entropy-apr-replication-partial/:
    - README.md
    - requirements.txt
    - analysis_notebooks/rq1_fl.py
    - analysis_notebooks/patch_analysis.ipynb
    - analysis_notebooks/sorteddf.json
    - analysis_notebooks/plots/tested_ranking_edelta.pdf
  - Used for: the artifact and license check, and for reading the RQ1 and RQ3 analysis code path.

## Candidate 2 sources

- Dramko, Le Goues, Schwartz. "Fast, Fine-Grained Equivalence Checking for Neural Decompilers".
  - arXiv 2501.04811v1, https://arxiv.org/pdf/2501.04811v1, PDF sha256 073c3a9c179d4772c85ce3c545cf03b5279f45f6669adc8155028c173f356e7a.
  - Used for: authorship and the gate decision.
- https://github.com/squaresLab/codealign, commit aba02f98c0c7e1b5f25334f5987d46ed542373a0. No license file found. Shallow clone kept in private/third_party/. Used for: the gate decision only.
- https://github.com/squaresLab/codealigneval, commit 499e4fdc0dbae7f3cbf5b9d228d85eb8bd26c5c8. No root license file found; it bundles KLEE with its own LICENSE.TXT. Shallow clone kept in private/third_party/. Used for: the gate decision only.
