"""Per-bug fault localization ranks from the released RQ1 files, under the released rules and under one common rule.

Released rules mirror analysis_notebooks/rq1_fl.py (Zenodo 10.5281/zenodo.10851256, CC-BY-4.0, by Yang, Kolak,
Hellendoorn, Martins and Le Goues). Three behaviours of that script are reproduced on purpose so the replay can be
compared with it: get_bug_rank keeps the rank of the last buggy line, the re-rank keeps first_sort[:filter-1], and
get_samples reuses the name `sus` as a loop variable, so its SBFL counters test the last line's score, not a rank.
"""
import hashlib
import json
import math
import os

ALPHA, BETA = 0.6, 0.4
MISS = 99
SBFL_OFFSETS = {1: -2, 3: -6, 5: -8}
TOP_N = (1, 3, 5)


def in_dev_slice(bug_id):
    return int(hashlib.sha256(f"split-v1:{bug_id}".encode()).hexdigest()[:8], 16) % 5 == 0


def cohort_order(bug_id):
    return hashlib.sha256(f"cohort-v1:{bug_id}".encode()).hexdigest()


def list_bugs(results_dir):
    out = []
    for proj in sorted(os.listdir(results_dir)):
        pdir = os.path.join(results_dir, proj)
        if not os.path.isdir(pdir):
            continue
        for bug in sorted(os.listdir(pdir)):
            if os.path.exists(os.path.join(pdir, bug, "entropy.json")):
                out.append((proj, bug))
    return out


def load_lines(path):
    """Lines as (line_number, sus, entropy, is_bug) in first-appearance order, from the 'original' records."""
    order, original = [], {}
    with open(path) as f:
        for raw in f:
            if not raw.strip():
                continue
            rec = json.loads(raw)
            ln = rec["line_number"]
            if ln not in order:
                order.append(ln)
            if rec["line_type"] == "original":
                original[ln] = (float(rec["sus_score"]), float(rec["entropy"]), bool(rec["is_bug_line"]))
    return [(ln, *original[ln]) for ln in order]


def by_sus(lines):
    return sorted(lines, key=lambda x: x[1], reverse=True)


def combined(line):
    return ALPHA * line[1] + BETA * line[2]


def window_rerank(lines, k):
    first = by_sus(lines)
    return sorted(first[:k], key=combined, reverse=True), first[k:]


def last_hit(ordered):
    rank = MISS
    for i, line in enumerate(ordered, 1):
        if line[3]:
            rank = i
    return rank


def first_hit(ordered):
    for i, line in enumerate(ordered, 1):
        if line[3]:
            return i
    return MISS


def released_bug(lines, filt):
    """What get_samples counts for one bug: (shadowed sus value, entropy-only last-hit rank, re-rank last-hit rank)."""
    window, _ = window_rerank(lines, filt - 1)
    shadowed = lines[-1][1] if lines else last_hit(by_sus(lines))
    entropy_only = last_hit(sorted(lines, key=lambda x: x[2], reverse=True))
    return shadowed, entropy_only, last_hit(window)


def common_bug(lines, k):
    """Same lines, same scores, one first-hit rule for both arms; the reordered window is followed by the rest in SBFL order."""
    window, rest = window_rerank(lines, k)
    return first_hit(by_sus(lines)), first_hit(window + rest)


def top_counts(ranks, offsets=None):
    offsets = offsets or {}
    return {n: offsets.get(n, 0) + sum(1 for r in ranks if (r == 1 if n == 1 else r <= n)) for n in TOP_N}


def released_counts(results_dir, bugs, filt, with_offsets=True):
    offs = SBFL_OFFSETS if with_offsets else {}
    shadowed, rerank = [], []
    for proj, bug in bugs:
        s, _, r = released_bug(load_lines(os.path.join(results_dir, proj, bug, "entropy.json")), filt)
        shadowed.append(s)
        rerank.append(r)
    sus_counts = {n: offs.get(n, 0) + sum(1 for s in shadowed if (s == 1 if n == 1 else s <= n)) for n in TOP_N}
    return {"sus_shadowed": sus_counts, "rerank": top_counts(rerank, offs)}


def find_top_bug(sus_json, real_bugs):
    """Mirror of released find_top for one bug: ties collapse to one line per score, first-hit, rank in dict order."""
    temp = {val: key for key, val in sus_json.items()}
    collapsed = {val: key for key, val in temp.items()}
    for i, key in enumerate(collapsed, 1):
        if int(key) in real_bugs:
            return i
    return MISS


def find_top_counts(score_dir, bugs=None):
    ranks = []
    for subdir, _, files in os.walk(score_dir):
        for name in files:
            path = os.path.join(subdir, name)
            if "sus.json" not in path:
                continue
            rel = os.path.relpath(subdir, score_dir).split(os.sep)
            if bugs is not None and tuple(rel[:2]) not in bugs:
                continue
            with open(path.replace("sus", "metadata")) as f:
                real = json.load(f)["bug_line_number"]
            with open(path) as f:
                ranks.append(find_top_bug(json.load(f), real))
    return top_counts(ranks), len(ranks)


def mcnemar_exact(b, c):
    """Two-sided exact binomial p-value on discordant pairs b (arm A only) and c (arm B only)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def paired_diff_ci(b, c, n, z=1.959964):
    """Wald interval for the paired difference in hit rates (c - b) / n."""
    d = (c - b) / n
    var = ((b + c) / n - d * d) / n
    half = z * math.sqrt(max(var, 0.0))
    return d, d - half, d + half


def within_window_auc(lines, k):
    """Share of (buggy, non-buggy) pairs inside the SBFL window where the buggy line has higher entropy; ties count half."""
    window = by_sus(lines)[:k]
    bug = [x[2] for x in window if x[3]]
    clean = [x[2] for x in window if not x[3]]
    if not bug or not clean:
        return None
    wins = sum(1.0 if b > c else 0.5 if b == c else 0.0 for b in bug for c in clean)
    return wins / (len(bug) * len(clean))


def random_top1_expectation(lines, k):
    """Expected first-hit Top-1 if the SBFL window were shuffled uniformly: buggy lines in window over window size."""
    window = by_sus(lines)[:k]
    return sum(1 for x in window if x[3]) / len(window) if window else 0.0
