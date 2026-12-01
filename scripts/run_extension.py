"""Sealed run of PROTOCOL.md: common first-hit scoring of the InCoder window re-rank against the SBFL order."""
import hashlib
import json
import os
import random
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
OUT_DIR = os.path.join(PKG, "results/extension")
N_EVAL = 250
K_PRIMARY, K_SECONDARY = 4, 9
BOOT, SEED = 2000, 0


def preflight(pkg=PKG):
    problems = integrity.check_seal(pkg) if os.path.exists(os.path.join(pkg, "results/freeze.json")) else ["no seal"]
    if os.path.exists(os.path.join(pkg, "results/extension")) or os.path.exists(os.path.join(pkg, "results/extension-run.json")):
        problems.append("results/extension already exists; first results are never overwritten")
    return problems


def check_inputs():
    with open(os.path.join(PKG, "environment/inputs-manifest.json")) as f:
        manifest = json.load(f)
    bad = [e["path"] for e in manifest["entries"] if integrity.sha256_file(os.path.join(DATA, e["path"])) != e["sha256"]]
    return manifest["aggregate_sha256"], bad


def cohort():
    held_out = [b for b in F.list_bugs(RES) if not F.in_dev_slice(f"{b[0]}-{b[1]}")]
    return sorted(held_out, key=lambda b: F.cohort_order(f"{b[0]}-{b[1]}"))[:N_EVAL]


def arm_summary(per_bug, k):
    out = {}
    for n in F.TOP_N:
        hit_s = [r[f"k{k}"][0] <= n for r in per_bug]
        hit_r = [r[f"k{k}"][1] <= n for r in per_bug]
        b = sum(s and not r for s, r in zip(hit_s, hit_r))
        c = sum(r and not s for s, r in zip(hit_s, hit_r))
        d, lo, hi = F.paired_diff_ci(b, c, len(per_bug))
        out[f"top{n}"] = {"sbfl": sum(hit_s), "rerank": sum(hit_r), "sbfl_only": b, "rerank_only": c,
                          "mcnemar_p": F.mcnemar_exact(b, c), "diff": d, "ci95": [lo, hi]}
    return out


def bootstrap_mean(values, seed=SEED, reps=BOOT):
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(reps))
    return sum(values) / len(values), means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def verdict(top1, auc_ci, margin=0.03):
    lo, hi = top1["ci95"]
    if top1["rerank_only"] + top1["sbfl_only"] < 10:
        return "inconclusive: fewer than 10 discordant bugs"
    if top1["diff"] > 0 and top1["mcnemar_p"] < 0.05:
        return "supported" if auc_ci[0] > 0.5 else "gain without the mechanism: within-window AUC CI includes 0.5"
    if top1["diff"] < 0 and top1["mcnemar_p"] < 0.05:
        return "refuted: the re-rank loses Top-1 hits"
    if -margin < lo and hi < margin:
        return "tie: 95% CI inside the 3-point equivalence margin"
    return "inconclusive"


def main():
    problems = preflight()
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    aggregate, bad = check_inputs()
    if bad:
        raise SystemExit(f"input hash mismatch: {bad[:5]}")
    os.makedirs(OUT_DIR)
    progress = os.path.join(OUT_DIR, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.time(), "event": "start", "inputs_aggregate_sha256": aggregate})

    bugs = cohort()
    per_bug, aucs, rnd = [], [], 0.0
    for proj, bug in bugs:
        lines = F.load_lines(os.path.join(RES, proj, bug, "entropy.json"))
        rec = {"bug": f"{proj}-{bug}", "lines": len(lines), "buggy_lines": sum(1 for x in lines if x[3]),
               f"k{K_PRIMARY}": F.common_bug(lines, K_PRIMARY), f"k{K_SECONDARY}": F.common_bug(lines, K_SECONDARY),
               "auc_k4": F.within_window_auc(lines, K_PRIMARY)}
        rnd += F.random_top1_expectation(lines, K_PRIMARY)
        if rec["auc_k4"] is not None:
            aucs.append(rec["auc_k4"])
        per_bug.append(rec)
    with integrity.open_new(os.path.join(OUT_DIR, "per_bug.jsonl")) as f:
        for rec in per_bug:
            f.write(json.dumps(rec) + "\n")

    primary = arm_summary(per_bug, K_PRIMARY)
    projects = sorted({r["bug"].split("-")[0] for r in per_bug})
    per_project = {p: arm_summary([r for r in per_bug if r["bug"].split("-")[0] == p], K_PRIMARY)["top1"] for p in projects}
    against = sum(1 for v in per_project.values() if v["diff"] * primary["top1"]["diff"] < 0)
    auc = bootstrap_mean(aucs) if aucs else (None, None, None)
    summary = {
        "cohort": {"rule": "held-out bugs sorted by sha256('cohort-v1:<id>'), first 250", "n": len(bugs),
                   "empty_entropy_files": sum(1 for r in per_bug if r["lines"] == 0),
                   "no_buggy_line_flagged": sum(1 for r in per_bug if r["lines"] and not r["buggy_lines"])},
        "primary_top1_k4": primary["top1"],
        "mechanism_within_window_auc_k4": {"windows": len(aucs), "mean": auc[0], "ci95": [auc[1], auc[2]]},
        "verdict": verdict(primary["top1"], auc[1:]) if aucs else "inconclusive: no mixed windows",
        "per_project_top1_k4": per_project,
        "projects_with_opposite_sign": against,
        "project_flag": against >= 3,
        "secondary": {"k4": primary, "k9": arm_summary(per_bug, K_SECONDARY), "random_shuffle_expected_top1_k4": rnd},
    }
    integrity.append_progress(progress, {"t": time.time(), "event": "primary done", "verdict": summary["verdict"]})

    all_bugs = F.list_bugs(RES)
    full = {"bugs_with_entropy_file": len(all_bugs), "find_top": F.find_top_counts(SCORES)}
    for filt in (5, 10):
        full[f"released_rules_filter{filt}_with_constants"] = F.released_counts(RES, all_bugs, filt, True)
        full[f"released_rules_filter{filt}_without_constants"] = F.released_counts(RES, all_bugs, filt, False)
    with tempfile.TemporaryDirectory() as tree:
        os.symlink(os.path.join(DATA, "fl_entropy_results"), os.path.join(tree, "fl_entropy_results"))
        os.symlink(os.path.join(DATA, "fl_scores"), os.path.join(tree, "fl_scores"))
        receipt = integrity.run_with_receipt(
            [os.path.join(PKG, "environment/.venv/bin/python"), os.path.join(PKG, "scripts/released_driver.py"),
             os.path.join(DATA, "analysis_notebooks"), tree],
            os.path.join(OUT_DIR, "released-full-receipt.json.gz"), timeout=600, env={"PATH": "/usr/bin:/bin"},
            inputs=[os.path.join(DATA, "analysis_notebooks/rq1_fl.py")])
    full["released_script_stdout"] = receipt["stdout"]
    full["released_script_returncode"] = receipt["returncode"]
    summary["secondary"]["full_scale_table2_replay"] = full

    with integrity.open_new(os.path.join(OUT_DIR, "summary.json")) as f:
        json.dump(summary, f, indent=1, default=list)
        f.write("\n")
    outputs = ["results/extension/summary.json", "results/extension/per_bug.jsonl", "results/extension/progress.jsonl",
               "results/extension/released-full-receipt.json.gz"]
    with integrity.open_new(os.path.join(PKG, "results/extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": outputs, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                   "summary_sha256": hashlib.sha256(open(os.path.join(OUT_DIR, "summary.json"), "rb").read()).hexdigest()}, f, indent=1)
        f.write("\n")
    integrity.append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps({k: summary[k] for k in ("cohort", "primary_top1_k4", "mechanism_within_window_auc_k4", "verdict")}, indent=1))


if __name__ == "__main__":
    main()
