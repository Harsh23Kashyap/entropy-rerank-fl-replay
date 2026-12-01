#!/usr/bin/env python3
"""Independent validator for the sealed extension outputs.

Built from PROTOCOL.md, the raw released entropy files and the released script's own stdout.
It imports nothing from src/ or scripts/.

Usage: python3 validate/validate_extension.py [run_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private/third_party/entropy-apr-replication-partial")
ENT = os.path.join(DATA, "fl_entropy_results/results_sbfl_incoder")
K_PRIMARY, K_SECONDARY = 4, 9
N_COHORT = 250
# PROTOCOL.md says "Wald 95%" without the constant; the one the reported interval implies is recorded.
Z_CANDIDATES = {"1.96": 1.96, "1.959964": 1.959964, "1.959963984540054": 1.959963984540054}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def h8(text):
    return hashlib.sha256(text.encode()).hexdigest()


def load_raw():
    raw = {}
    for proj in sorted(os.listdir(ENT)):
        pdir = os.path.join(ENT, proj)
        if not os.path.isdir(pdir):
            continue
        for bug in os.listdir(pdir):
            path = os.path.join(pdir, bug, "entropy.json")
            if not os.path.isfile(path):
                continue
            lines = []
            with open(path) as f:
                for text in f:
                    if text.strip():
                        rec = json.loads(text)
                        if rec["line_type"] == "original":
                            lines.append((float(rec["sus_score"]), float(rec["entropy"]), bool(rec["is_bug_line"])))
            raw[f"{proj}-{bug}"] = lines
    return raw


def split(ids):
    dev = sorted(i for i in ids if int(h8("split-v1:" + i)[:8], 16) % 5 == 0)
    held = [i for i in ids if i not in set(dev)]
    cohort = sorted(held, key=lambda i: h8("cohort-v1:" + i))
    return dev, held, cohort[:N_COHORT], cohort[N_COHORT:]


def orders(lines, k):
    sbfl = sorted(range(len(lines)), key=lambda i: -lines[i][0])
    window = sorted(sbfl[:k], key=lambda i: -(0.6 * lines[i][0] + 0.4 * lines[i][1]))
    return sbfl, window + sbfl[k:]


def first_hit(lines, order):
    for pos, i in enumerate(order, 1):
        if lines[i][2]:
            return pos
    return 99


def window_auc(lines, k):
    sbfl, _ = orders(lines, k)
    win = sbfl[:k]
    bug = [lines[i][1] for i in win if lines[i][2]]
    clean = [lines[i][1] for i in win if not lines[i][2]]
    if not bug or not clean:
        return None
    s = sum(1.0 if b > c else 0.5 if b == c else 0.0 for b in bug for c in clean)
    return s / (len(bug) * len(clean))


def shuffle_top1(lines, k):
    sbfl, _ = orders(lines, k)
    win = sbfl[:k]
    return sum(1 for i in win if lines[i][2]) / len(win) if win else 0.0


def per_bug_row(bug, lines):
    row = {"bug": bug, "lines": len(lines), "buggy_lines": sum(1 for l in lines if l[2])}
    for k in (K_PRIMARY, K_SECONDARY):
        s, r = orders(lines, k)
        row[f"k{k}"] = [first_hit(lines, s), first_hit(lines, r)]
    row["auc_k4"] = window_auc(lines, K_PRIMARY)
    return row


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def paired(ranks_sbfl, ranks_rerank, top, z):
    n = len(ranks_sbfl)
    hs = [r <= top for r in ranks_sbfl]
    hr = [r <= top for r in ranks_rerank]
    b = sum(1 for x, y in zip(hs, hr) if y and not x)
    c = sum(1 for x, y in zip(hs, hr) if x and not y)
    diff = (b - c) / n
    se = math.sqrt(max((b + c) / n - diff ** 2, 0.0) / n)
    return {"sbfl": sum(hs), "rerank": sum(hr), "sbfl_only": c, "rerank_only": b,
            "mcnemar_p": mcnemar_exact(b, c), "diff": diff, "ci95": [diff - z * se, diff + z * se]}


def close(a, b, tol=1e-12):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    return abs(float(a) - float(b)) <= tol


def bootstrap_ci(values, reps=2000, seed=0):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return [means[int(0.025 * reps)], means[int(0.975 * reps) - 1]]


def released_stdout_counts(stdout):
    out = {}
    m = re.search(r"== find_top score_sbfl\ntop 1: (\d+)\ntop 3: (\d+)\ntop 5: (\d+)", stdout)
    if m:
        out["find_top"] = [int(x) for x in m.groups()]
    for filt in (5, 10):
        block = stdout.split(f"== rerank filter {filt}\n", 1)
        if len(block) < 2:
            continue
        body = block[1].split("==", 1)[0]
        sus = re.search(r"top-1 fl_scores/score_sbfl:\s+(\d+), top-3 fl_scores/score_sbfl:\s+(\d+), top 5 fl_scores/score_sbfl:\s+(\d+)", body)
        ent = re.search(r"top-1 fl_scores/score_sbfl--entropy: (\d+), top-3 fl_scores/score_sbfl--entropy: (\d+), top 5 fl_scores/score_sbfl--entropy: (\d+)", body)
        if sus and ent:
            out[f"filter{filt}"] = {"sus_shadowed": [int(x) for x in sus.groups()], "rerank": [int(x) for x in ent.groups()]}
    return out


def run_checks(rows, summary, raw, progress, ctx):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    ids = sorted(raw)
    dev, held, cohort, reserve = split(ids)
    add("368 bugs with an entropy file", len(ids) == 368, f"{len(ids)} found")
    add("development slice is 70 of 368", len(dev) == 70, f"{len(dev)} dev, {len(held)} held out")
    got = [r["bug"] for r in rows]
    add("cohort membership equals the sealed rule (first 250 held-out bugs by sha256 cohort-v1)",
        set(got) == set(cohort) and len(got) == len(set(got)) == N_COHORT,
        f"{len(set(got) & set(cohort))} of {N_COHORT} match; {len(set(got) - set(cohort))} outside the rule")
    add("no development-slice bug in the cohort", not (set(got) & set(dev)), f"{len(set(got) & set(dev))} overlap")
    add("per_bug.jsonl rows are in cohort order", got == cohort,
        "first mismatch at row %s" % next((i for i, (a, b) in enumerate(zip(got, cohort)) if a != b), "none"))

    bad = []
    for r in rows:
        exp = per_bug_row(r["bug"], raw.get(r["bug"], []))
        for key in ("lines", "buggy_lines", "k4", "k9", "auc_k4"):
            if not close(r.get(key), exp[key]):
                bad.append(f"{r['bug']}.{key}: reported {r.get(key)} recomputed {exp[key]}")
    add("every per-bug row recomputed from raw lines (lines, buggy_lines, k4 and k9 [sbfl, rerank] ranks, auc_k4)",
        not bad, f"{len(bad)} mismatches" + (": " + "; ".join(bad[:3]) if bad else f" over {len(rows)} rows"))

    ident = []
    for r in rows:
        s4, r4 = r["k4"]
        if (s4 <= 5) != (r4 <= 5):
            ident.append(f"{r['bug']} top5 differs at k4")
        if r["buggy_lines"] == 0 and (s4, r4) != (99, 99):
            ident.append(f"{r['bug']} no buggy line but rank < 99")
        if r["lines"] == 0 and r["buggy_lines"] != 0:
            ident.append(f"{r['bug']} empty file with buggy lines")
        for rank in r["k4"] + r["k9"]:
            if rank != 99 and not 1 <= rank <= r["lines"]:
                ident.append(f"{r['bug']} rank {rank} outside 1..{r['lines']}")
    add("per-bug identities (Top-5 equal at k4, 99 when no buggy line, ranks within 1..lines)", not ident,
        f"{len(ident)} violations" + (": " + "; ".join(ident[:3]) if ident else ""))

    z = ctx["z"]
    ranks = {k: ([r[f"k{k}"][0] for r in rows], [r[f"k{k}"][1] for r in rows]) for k in (K_PRIMARY, K_SECONDARY)}
    prim = paired(*ranks[K_PRIMARY], 1, z)
    rep = summary["primary_top1_k4"]
    add("primary endpoint: Top-1 counts, discordant counts, McNemar p, difference and Wald CI at k4",
        all(close(rep[key], prim[key]) for key in prim),
        f"recomputed sbfl {prim['sbfl']}/250, rerank {prim['rerank']}/250, discordant {prim['rerank_only']}+{prim['sbfl_only']}, "
        f"p {prim['mcnemar_p']:.6g}, diff {prim['diff']:.4f}, CI {prim['ci95'][0]:.6f} to {prim['ci95'][1]:.6f}")
    add("identity: rerank minus sbfl equals rerank_only minus sbfl_only (primary)",
        rep["rerank"] - rep["sbfl"] == rep["rerank_only"] - rep["sbfl_only"], "")

    sec_bad = []
    for k in (K_PRIMARY, K_SECONDARY):
        for top in (1, 3, 5):
            exp = paired(*ranks[k], top, z)
            got_s = summary["secondary"][f"k{k}"][f"top{top}"]
            for key in exp:
                if not close(got_s[key], exp[key]):
                    sec_bad.append(f"k{k}.top{top}.{key}")
    add("secondary Top-1/3/5 at k4 and k9 (counts, discordant, p, diff, CI)", not sec_bad,
        f"{len(sec_bad)} mismatched fields" + (": " + ", ".join(sec_bad[:5]) if sec_bad else " of 42"))
    add("primary block equals secondary k4 top1", summary["primary_top1_k4"] == summary["secondary"]["k4"]["top1"], "")
    mono = all(summary["secondary"][f"k{k}"]["top1"][a] <= summary["secondary"][f"k{k}"]["top3"][a] <= summary["secondary"][f"k{k}"]["top5"][a]
               for k in (K_PRIMARY, K_SECONDARY) for a in ("sbfl", "rerank"))
    add("Top-1 <= Top-3 <= Top-5 for both arms and windows", mono, "")

    proj_bad, opposite = [], 0
    by_proj = {}
    for r in rows:
        by_proj.setdefault(r["bug"].split("-")[0], []).append(r)
    for proj, prow in sorted(by_proj.items()):
        exp = paired([r["k4"][0] for r in prow], [r["k4"][1] for r in prow], 1, z)
        got_p = summary["per_project_top1_k4"].get(proj, {})
        if not all(close(got_p.get(key), exp[key]) for key in exp):
            proj_bad.append(proj)
        if prim["diff"] != 0 and exp["diff"] * prim["diff"] < 0:
            opposite += 1
    add("per-project Top-1 at k4 for 6 projects", not proj_bad and len(by_proj) == 6 and set(by_proj) == set(summary["per_project_top1_k4"]),
        f"{len(by_proj)} projects, mismatched: {proj_bad or 'none'}")
    add("projects with opposite sign and the 3-of-6 flag",
        summary["projects_with_opposite_sign"] == opposite and summary["project_flag"] == (opposite >= 3),
        f"recomputed {opposite} of 6, flag {opposite >= 3}")

    aucs = [r["auc_k4"] for r in rows if r["auc_k4"] is not None]
    raw_aucs = [a for a in (window_auc(raw.get(b, []), K_PRIMARY) for b in cohort) if a is not None]
    mech = summary["mechanism_within_window_auc_k4"]
    mean = sum(raw_aucs) / len(raw_aucs) if raw_aucs else float("nan")
    add("mechanism: window count and mean within-window AUC from raw lines",
        mech["windows"] == len(raw_aucs) == len(aucs) and close(mech["mean"], mean),
        f"{len(raw_aucs)} windows with both a buggy and a clean line, mean {mean:.6f}")
    ci = bootstrap_ci(raw_aucs)
    gap = max(abs(ci[0] - mech["ci95"][0]), abs(ci[1] - mech["ci95"][1]))
    add("mechanism CI from an independent bootstrap (2,000 resamples, seed 0) within Monte Carlo tolerance 0.03",
        gap <= 0.03, f"independent CI {ci[0]:.4f} to {ci[1]:.4f}, reported {mech['ci95'][0]:.4f} to {mech['ci95'][1]:.4f}, max gap {gap:.4f}")

    lo = mech["ci95"][0]
    disc = prim["sbfl_only"] + prim["rerank_only"]
    if disc < 10:
        verdict = "inconclusive"
    elif prim["diff"] > 0 and prim["mcnemar_p"] < 0.05 and lo > 0.5:
        verdict = "supported"
    elif prim["diff"] > 0 and prim["mcnemar_p"] < 0.05:
        verdict = "gain without the mechanism"
    elif prim["diff"] < 0 and prim["mcnemar_p"] < 0.05:
        verdict = "refuted"
    elif -0.03 <= prim["ci95"][0] and prim["ci95"][1] <= 0.03:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    add("verdict from the PROTOCOL.md rules in order", summary["verdict"] == verdict, f"recomputed '{verdict}'")

    cohort_lines = [raw.get(b, []) for b in cohort]
    empty = sum(1 for l in cohort_lines if not l)
    noflag = sum(1 for l in cohort_lines if l and not any(x[2] for x in l))
    c = summary["cohort"]
    add("cohort counts: n, empty entropy files, non-empty files with no buggy line flagged",
        c["n"] == N_COHORT and c["empty_entropy_files"] == empty and c["no_buggy_line_flagged"] == noflag,
        f"recomputed n {N_COHORT}, empty {empty}, no flag {noflag} (disjoint from empty)")
    rnd = sum(shuffle_top1(l, K_PRIMARY) for l in cohort_lines)
    add("uniform-shuffle expected Top-1 at k4", close(summary["secondary"]["random_shuffle_expected_top1_k4"], rnd, 1e-9),
        f"recomputed {rnd:.6f} of 250")

    full = summary["secondary"]["full_scale_table2_replay"]
    rel = released_stdout_counts(ctx["receipt_stdout"])
    rel_ok = (full["find_top"][0] == {"1": rel["find_top"][0], "3": rel["find_top"][1], "5": rel["find_top"][2]}
              and all(full[f"released_rules_filter{f}_with_constants"][arm] == dict(zip(("1", "3", "5"), rel[f"filter{f}"][arm]))
                      for f in (5, 10) for arm in ("sus_shadowed", "rerank")))
    add("full-scale with-constants and find_top counts equal the unmodified released script's stdout in the receipt",
        rel_ok and full["released_script_stdout"] == ctx["receipt_stdout"] and full["released_script_returncode"] == 0 == ctx["receipt_rc"],
        f"released stdout: find_top {rel.get('find_top')}, filter5 {rel.get('filter5')}, filter10 {rel.get('filter10')}")
    add("bugs_with_entropy_file equals the raw count", full["bugs_with_entropy_file"] == len(ids), f"{len(ids)}")

    starts = [p for p in progress if p.get("event") == "start"]
    add("progress.jsonl start event carries the manifest aggregate sha256",
        len(starts) == 1 and starts[0].get("inputs_aggregate_sha256") == ctx["manifest_aggregate"]
        and [p.get("event") for p in progress] == ["start", "primary done", "done"], "")
    return checks


def static_checks(ctx, run_dir):
    checks = []
    manifest = ctx["manifest"]
    bad = [e["path"] for e in manifest["entries"] if sha256_file(os.path.join(DATA, e["path"])) != e["sha256"]]
    checks.append({"name": "input files match inputs-manifest.json sha256", "ok": not bad and len(manifest["entries"]) == manifest["files"],
                   "detail": f"{len(manifest['entries']) - len(bad)} of {len(manifest['entries'])} match"})
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)
    changed = [rel for rel, d in seal["files"].items() if sha256_file(os.path.join(PKG, rel)) != d]
    checks.append({"name": "sealed files unchanged (results/freeze.json)", "ok": not changed,
                   "detail": f"{len(seal['files']) - len(changed)} of {len(seal['files'])} unchanged"})
    run_rec = os.path.join(os.path.dirname(os.path.dirname(run_dir)), "results/extension-run.json") if run_dir.endswith("results/extension") else None
    if run_rec and os.path.exists(run_rec):
        with open(run_rec) as f:
            rec = json.load(f)
        ok = rec.get("summary_sha256") == sha256_file(os.path.join(run_dir, "summary.json")) and rec.get("exit_code") == 0
        checks.append({"name": "extension-run.json summary_sha256 matches summary.json", "ok": ok, "detail": rec.get("summary_sha256", "")})
    return checks


def main():
    run_dir = os.path.abspath(os.path.join(PKG, sys.argv[1] if len(sys.argv) > 1 else "results/extension"))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results/extension-validation.json")
    with open(os.path.join(run_dir, "summary.json")) as f:
        summary = json.load(f)
    with open(os.path.join(run_dir, "per_bug.jsonl")) as f:
        rows = [json.loads(t) for t in f if t.strip()]
    with open(os.path.join(run_dir, "progress.jsonl")) as f:
        progress = [json.loads(t) for t in f if t.strip()]
    with gzip.open(os.path.join(run_dir, "released-full-receipt.json.gz"), "rt") as f:
        receipt = json.load(f)
    with open(os.path.join(PKG, "environment/inputs-manifest.json")) as f:
        manifest = json.load(f)
    raw = load_raw()

    rep = summary["primary_top1_k4"]
    z_used = None
    for name, z in Z_CANDIDATES.items():
        b, c, n = rep["rerank_only"], rep["sbfl_only"], N_COHORT
        d = (b - c) / n
        se = math.sqrt(((b + c) / n - d * d) / n)
        if close(rep["ci95"], [d - z * se, d + z * se]):
            z_used = name
    ctx = {"z": Z_CANDIDATES.get(z_used, 1.96), "receipt_stdout": receipt.get("stdout", ""), "receipt_rc": receipt.get("returncode"),
           "manifest_aggregate": manifest["aggregate_sha256"], "manifest": manifest}

    checks = static_checks(ctx, run_dir)
    checks.append({"name": "Wald CI z constant identified", "ok": z_used is not None, "detail": f"z = {z_used}"})
    checks += run_checks(rows, summary, raw, progress, ctx)

    corruptions = []

    def rejected(rows_c, summary_c, raw_c):
        return not all(c["ok"] for c in run_checks(rows_c, summary_c, raw_c, progress, ctx))

    r1 = copy.deepcopy(rows)
    r1[0], r1[1] = r1[1], r1[0]
    corruptions.append({"name": "reorder: swap per_bug rows 1 and 2", "rejected": rejected(r1, summary, raw)})

    r2 = copy.deepcopy(rows)
    i = next(i for i, r in enumerate(r2) if r["k4"][1] == 1)
    r2[i]["k4"][1] = 2
    corruptions.append({"name": f"score change: {r2[i]['bug']} k4 rerank rank 1 to 2", "rejected": rejected(r2, summary, raw)})

    s3 = copy.deepcopy(summary)
    s3["primary_top1_k4"]["rerank"] += 1
    corruptions.append({"name": "score change: primary rerank Top-1 count plus 1 in summary.json", "rejected": rejected(rows, s3, raw)})

    s4 = copy.deepcopy(summary)
    s4["mechanism_within_window_auc_k4"]["mean"] += 0.01
    corruptions.append({"name": "score change: mechanism mean AUC plus 0.01", "rejected": rejected(rows, s4, raw)})

    _, _, _, reserve = split(sorted(raw))
    r5 = copy.deepcopy(rows)
    r5[-1] = per_bug_row(reserve[0], raw[reserve[0]])
    corruptions.append({"name": f"membership change: last cohort bug replaced by reserve bug {reserve[0]} with its correct row",
                        "rejected": rejected(r5, summary, raw)})

    raw6 = copy.deepcopy(raw)
    target = next(r["bug"] for r in rows if r["k4"] == [1, 1])
    lines = raw6[target]
    first_bug = next(i for i in sorted(range(len(lines)), key=lambda i: -lines[i][0]) if lines[i][2])
    s_, e_, _ = lines[first_bug]
    lines[first_bug] = (s_, e_, False)
    corruptions.append({"name": f"label flip: first buggy line of {target} set to clean in the raw data",
                        "rejected": rejected(rows, summary, raw6)})

    inputs = {os.path.relpath(p, PKG): sha256_file(p) for p in (
        os.path.join(run_dir, "summary.json"), os.path.join(run_dir, "per_bug.jsonl"), os.path.join(run_dir, "progress.jsonl"),
        os.path.join(run_dir, "released-full-receipt.json.gz"), os.path.join(PKG, "environment/inputs-manifest.json"),
        os.path.join(PKG, "results/freeze.json"))}
    prim = paired([r["k4"][0] for r in rows], [r["k4"][1] for r in rows], 1, ctx["z"])
    result = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(c["rejected"] for c in corruptions),
        "checks": checks,
        "corruption_tests": corruptions,
        "recomputed": {"primary_endpoint": prim["diff"], "top1_k4_rerank": prim["rerank"], "top1_k4_sbfl": prim["sbfl"],
                       "discordant_rerank_only": prim["rerank_only"], "discordant_sbfl_only": prim["sbfl_only"],
                       "mcnemar_p": prim["mcnemar_p"], "ci95": prim["ci95"], "cohort_n": len(rows)},
        "not_recomputed": ["full-scale released-rule counts without the constants (released_rules_filter*_without_constants): "
                           "no independent reimplementation of the released get_samples rules in this stage",
                           "inputs aggregate sha256 formula: checked only as equal between progress.jsonl and the manifest; every per-file sha256 was recomputed",
                           "bit-identical bootstrap CI: checked here within 0.03; the clean rerun checks it to 1e-9"],
    }
    with open(out, "x") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": result["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_not_rejected": [c["name"] for c in corruptions if not c["rejected"]]}, indent=1))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
