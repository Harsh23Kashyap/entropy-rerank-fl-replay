"""Write build/windows.json: each cohort bug's SBFL top-4 window quoted from the released entropy files.

Each released file is checked against environment/inputs-manifest.json before it is read, and every window's
first-hit ranks must equal the validated results/extension/per_bug.jsonl row, so the bench can only show windows
that agree with the validated run. Run once on a machine that holds the range-extracted inputs; the output is
CC-BY-4.0 data from Zenodo 10.5281/zenodo.10851256 (Yang, Kolak, Hellendoorn, Martins and Le Goues).
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(PKG, "private", "third_party", "entropy-apr-replication-partial")
OUT = os.path.join(os.path.dirname(__file__), "windows.json")
K = 4
# Weights from get_e_rank in the released rq1_fl.py.
ALPHA, BETA = 0.6, 0.4
MISS = 99


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_lines(path):
    order, original = [], {}
    with open(path) as f:
        for raw in f:
            if not raw.strip():
                continue
            rec = json.loads(raw)
            if rec["line_number"] not in order:
                order.append(rec["line_number"])
            if rec["line_type"] == "original":
                original[rec["line_number"]] = rec
    return [original[n] for n in order]


def first_hit(lines):
    return next((i for i, rec in enumerate(lines, 1) if rec["is_bug_line"]), MISS)


def main():
    manifest = {e["path"]: e["sha256"] for e in json.load(open(os.path.join(PKG, "environment", "inputs-manifest.json")))["entries"]}
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "per_bug.jsonl"))]
    cases = []
    for row in rows:
        project, num = row["bug"].split("-")
        rel = f"fl_entropy_results/results_sbfl_incoder/{project}/{num}/entropy.json"
        path = os.path.join(RAW, rel)
        assert sha256(path) == manifest[rel], f"{rel} does not match the inputs manifest"
        lines = read_lines(path)
        if not lines:
            continue
        by_sus = sorted(lines, key=lambda r: float(r["sus_score"]), reverse=True)
        window = by_sus[:K]
        rerank = sorted(window, key=lambda r: ALPHA * float(r["sus_score"]) + BETA * float(r["entropy"]), reverse=True)
        ranks = [first_hit(by_sus), first_hit(rerank + by_sus[K:])]
        assert ranks == row["k4"], f"{row['bug']}: window ranks {ranks} differ from per_bug.jsonl {row['k4']}"
        cases.append({
            "bug": row["bug"], "project": project, "k4": row["k4"], "source_sha256": manifest[rel],
            "window": [{"code": rec["code"].strip(), "sbfl_slot": window.index(rec) + 1, "rerank_slot": rerank.index(rec) + 1,
                        "buggy": bool(rec["is_bug_line"]), "sus": float(rec["sus_score"]), "entropy": float(rec["entropy"])} for rec in window],
        })
    with open(OUT, "w") as f:
        json.dump({"source": "Zenodo 10.5281/zenodo.10851256, CC-BY-4.0", "k": K, "cases": cases}, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "windows")


if __name__ == "__main__":
    main()
