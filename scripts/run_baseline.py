"""Baseline fidelity on the development slice: released rq1_fl.py functions against src/fl_replay.py, same files."""
import hashlib
import json
import os
import re
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import fl_replay as F  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "private/third_party/entropy-apr-replication-partial")
RES = os.path.join(DATA, "fl_entropy_results/results_sbfl_incoder")
SCORES = os.path.join(DATA, "fl_scores/score_sbfl")
OUT = os.path.join(PKG, "results/baseline-dev.json")
RECEIPT = next(p for p in (os.path.join(PKG, f"results/receipts/baseline-dev-released-attempt{i}.json.gz") for i in range(1, 100)) if not os.path.exists(p))
PROGRESS = os.path.join(PKG, "results/logs/baseline-dev.jsonl")


def link_tree(root, bugs):
    """Real directories with linked files, because the released find_top uses os.walk, which skips linked directories."""
    for proj, bug in bugs:
        for src, sub in ((RES, "fl_entropy_results/results_sbfl_incoder"), (SCORES, "fl_scores/score_sbfl")):
            bug_src = os.path.join(src, proj, bug)
            if not os.path.isdir(bug_src):
                continue
            dst = os.path.join(root, sub, proj, bug)
            os.makedirs(dst, exist_ok=True)
            for name in os.listdir(bug_src):
                os.symlink(os.path.join(bug_src, name), os.path.join(dst, name))


def parse_released(text):
    blocks = dict(re.findall(r"== ([^\n]+)\n(.*?)(?=\n== |\Z)", text, re.S))
    nums = lambda pat, s: [int(x) for x in re.search(pat, s, re.S).groups()]
    out = {"find_top": nums(r"top 1: (-?\d+)\s+top 3: (-?\d+)\s+top 5: (-?\d+)", blocks["find_top score_sbfl"]),
           "entropy_only_f5": nums(r"top-1 entropy:\s*(-?\d+), top-3 entropy:\s*(-?\d+), top 5 entropy:\s*(-?\d+)", blocks["entropy_only filter 5"])}
    for filt in (5, 10):
        b = blocks[f"rerank filter {filt}"]
        out[f"sus_shadowed_f{filt}"] = nums(r"top-1 fl_scores/score_sbfl:\s*(-?\d+), top-3 fl_scores/score_sbfl:\s*(-?\d+), top 5 fl_scores/score_sbfl:\s*(-?\d+)", b)
        out[f"rerank_f{filt}"] = nums(r"--entropy: (-?\d+), top-3 \S+--entropy: (-?\d+), top 5 \S+--entropy: (-?\d+)", b)
    return out


def main():
    with open(os.path.join(PKG, "BASELINE_FIDELITY.md"), "rb") as f:
        pre_sha = hashlib.sha256(f.read()).hexdigest()
    bugs = [b for b in F.list_bugs(RES) if F.in_dev_slice(f"{b[0]}-{b[1]}")]
    integrity.append_progress(PROGRESS, {"t": time.time(), "event": "start", "dev_bugs": len(bugs), "fidelity_doc_sha256": pre_sha})
    with tempfile.TemporaryDirectory() as tree:
        link_tree(tree, bugs)
        receipt = integrity.run_with_receipt(
            [os.path.join(PKG, "environment/.venv/bin/python"), os.path.join(PKG, "scripts/released_driver.py"),
             os.path.join(DATA, "analysis_notebooks"), tree],
            RECEIPT, timeout=600, env={"PATH": "/usr/bin:/bin"},
            inputs=[os.path.join(DATA, "analysis_notebooks/rq1_fl.py")])
    if receipt["returncode"] != 0:
        raise SystemExit(f"released driver failed: {receipt['stderr'][-2000:]}")
    released = parse_released(receipt["stdout"])
    mine = {"find_top": list(F.find_top_counts(SCORES, set(bugs))[0].values())}
    ent = []
    for proj, bug in bugs:
        ent.append(F.released_bug(F.load_lines(os.path.join(RES, proj, bug, "entropy.json")), 5)[1])
    mine["entropy_only_f5"] = list(F.top_counts(ent).values())
    no_const = {}
    for filt in (5, 10):
        c = F.released_counts(RES, bugs, filt, with_offsets=True)
        mine[f"sus_shadowed_f{filt}"] = list(c["sus_shadowed"].values())
        mine[f"rerank_f{filt}"] = list(c["rerank"].values())
        no_const[f"rerank_f{filt}"] = list(F.released_counts(RES, bugs, filt, with_offsets=False)["rerank"].values())
    agree = {k: released[k] == mine[k] for k in released}
    base = mine["find_top"]
    ordering = {f"top{n}": no_const["rerank_f5"][i] >= base[i] for i, n in enumerate(F.TOP_N)}
    record = {"slice": "dev", "dev_bugs": len(bugs), "bug_ids": [f"{p}-{b}" for p, b in bugs],
              "fidelity_doc_sha256_at_start": pre_sha, "released": released, "reimplementation": mine,
              "reimplementation_without_constants": no_const, "agreement": agree,
              "ordering_filter5_without_constants": ordering, "receipt": os.path.relpath(RECEIPT, PKG)}
    with integrity.open_new(OUT) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    integrity.append_progress(PROGRESS, {"t": time.time(), "event": "done", "agreement": all(agree.values()), "ordering": ordering})
    print(json.dumps({k: record[k] for k in ("dev_bugs", "released", "reimplementation", "reimplementation_without_constants", "agreement", "ordering_filter5_without_constants")}, indent=1))


if __name__ == "__main__":
    main()
