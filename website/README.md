# website

Static site for this study: the paper half (what it set out to do, its method, what the released script reproduces) and our half (the sealed extension, one chart, and the bench, where a visitor picks a cohort bug, compares its SBFL order with the re-rank and exports the case).

- `build/extract_windows.py` reads the range-extracted released entropy files (checked against `environment/inputs-manifest.json`) and writes `build/windows.json`. It needs the files under `private/third_party/`; `windows.json` is kept so the site builds without them.
- `build/project_data.py` writes `public/data.json` from claims.json, the validated results and `windows.json`. It stops if a validation did not pass, an input hash changed, the rerun did not match, or a window's ranks differ from `results/extension/per_bug.jsonl`.
- `build/check_projection.py` compares every field in `dist/data.json` with a fresh projection and with claims.json.
- `tools/check_export.py` accepts a bench export only if its provenance, claim ids, window and both orders recompute against the data file.

Commands, from this folder:

```
npm ci
npm run build
npm run check
python3 tools/check_export.py <case-export.json>
npm run preview
```

QA: `node <toolkit>/qa/qa.mjs <package folder>` with `qa.config.json` here. The base path comes from `SITE_BASE` at build time (default `./`).
