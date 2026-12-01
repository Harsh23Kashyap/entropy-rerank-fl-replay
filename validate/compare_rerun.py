#!/usr/bin/env python3
"""Compare the first sealed run with the clean rerun under PROTOCOL.md Rerun tolerance.

Every count and value must match exactly; the mechanism AUC interval may differ by at most 1e-9.
Timings and absolute paths are excluded. Writes results/rerun.json and refuses to overwrite it.
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = os.path.join(PKG, "results/extension")
RERUN_ROOT = os.path.join(PKG, "results/rerun-1")
SECOND = os.path.join(RERUN_ROOT, "tree/results/extension")
TOL = {"summary.mechanism_within_window_auc_k4.ci95": 1e-9}
RECEIPT_EXCLUDED = {"cmd", "cwd", "seconds"}


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append({"path": f"{path}.{k}", "first": a.get(k), "rerun": b.get(k)})
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        tol = TOL.get(path)
        for i, (x, y) in enumerate(zip(a, b)):
            if tol is not None and isinstance(x, float) and isinstance(y, float):
                if abs(x - y) > tol:
                    out.append({"path": f"{path}[{i}]", "first": x, "rerun": y})
            else:
                diff(x, y, f"{path}[{i}]", out)
    elif a != b or type(a) is not type(b):
        out.append({"path": path, "first": a, "rerun": b})


def jsonl(path):
    with open(path) as f:
        return [json.loads(t) for t in f if t.strip()]


def main():
    out = os.path.join(PKG, "results/rerun.json")
    differences, compared = [], []
    with open(os.path.join(FIRST, "summary.json")) as f1, open(os.path.join(SECOND, "summary.json")) as f2:
        diff(json.load(f1), json.load(f2), "summary", differences)
    compared.append("results/extension/summary.json: every field")

    diff(jsonl(os.path.join(FIRST, "per_bug.jsonl")), jsonl(os.path.join(SECOND, "per_bug.jsonl")), "per_bug", differences)
    compared.append("results/extension/per_bug.jsonl: every row and field (250 rows)")

    strip_t = lambda rows: [{k: v for k, v in r.items() if k != "t"} for r in rows]
    diff(strip_t(jsonl(os.path.join(FIRST, "progress.jsonl"))), strip_t(jsonl(os.path.join(SECOND, "progress.jsonl"))), "progress", differences)
    compared.append("results/extension/progress.jsonl: events and inputs_aggregate_sha256")

    with gzip.open(os.path.join(FIRST, "released-full-receipt.json.gz"), "rt") as f1, \
            gzip.open(os.path.join(SECOND, "released-full-receipt.json.gz"), "rt") as f2:
        r1, r2 = json.load(f1), json.load(f2)
    for r in (r1, r2):
        r["input_sha256"] = sorted(r.get("input_sha256", {}).values())
    keep = sorted((set(r1) | set(r2)) - RECEIPT_EXCLUDED)
    diff({k: r1.get(k) for k in keep}, {k: r2.get(k) for k in keep}, "receipt", differences)
    compared.append("released-full-receipt.json.gz: " + ", ".join(keep) + " (input_sha256 by value; paths differ)")

    with open(os.path.join(PKG, "results/logs/extension-run.runner-original.json")) as f1, \
            open(os.path.join(RERUN_ROOT, "tree/results/extension-run.json")) as f2:
        e1, e2 = json.load(f1), json.load(f2)
    for k in ("ran", "exit_code", "outputs", "summary_sha256"):
        diff(e1.get(k), e2.get(k), f"extension-run.{k}", differences)
    compared.append("extension-run.json (runner's own record): ran, exit_code, outputs, summary_sha256")

    same_bytes = {name: hashlib.sha256(open(os.path.join(FIRST, name), "rb").read()).hexdigest()
                  == hashlib.sha256(open(os.path.join(SECOND, name), "rb").read()).hexdigest()
                  for name in ("summary.json", "per_bug.jsonl")}

    with open(os.path.join(RERUN_ROOT, "launch.txt")) as f:
        times = dict(line.strip().split(" ", 1) for line in f if line.strip())
    record = {
        "label": "clean rerun",
        "environment": ("the same locked venv (environment/.venv from uv.lock, no new build) run from a fresh copy of the 9 sealed files "
                        "in results/rerun-1/tree with inputs symlinked; python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an "
                        "empty directory so no cached bytecode was read, TMPDIR inside the rerun directory; code directories made read-only; "
                        "0 .pyc files found afterwards. The sealed runner starts the released-script subprocess with env PATH only, so the "
                        "bytecode settings did not reach it; its copied analysis_notebooks directory had no __pycache__ and was read-only, "
                        "but that subprocess may have read the venv's own site-packages bytecode"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONPYCACHEPREFIX=<pkg>/results/rerun-1/empty-pycache TMPDIR=<pkg>/results/rerun-1/tmp <pkg>/environment/.venv/bin/python -B "
            "<pkg>/results/rerun-1/tree/scripts/run_extension.py",
            "python3 -B validate/compare_rerun.py",
        ],
        "launched": times.get("launched"),
        "finished": times.get("finished"),
        "methods_rerun": ["SBFL order arm", "re-rank arm", "uniform-shuffle floor", "mechanism AUC and bootstrap",
                          "per-project counts", "full-scale reimplementation counts", "unmodified released script (receipt)"],
        "compared": compared,
        "excluded_fields": ["progress.jsonl t (timestamps)", "extension-run.json finished", "receipt cmd and cwd (absolute paths)", "receipt seconds (timing)"],
        "tolerances": {"summary.mechanism_within_window_auc_k4.ci95": 1e-9, "everything else": "exact"},
        "byte_identical": same_bytes,
        "matched": not differences,
        "differences": differences,
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1, default=str)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "differences": len(differences), "byte_identical": same_bytes}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
