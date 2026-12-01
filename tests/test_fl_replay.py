import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import fl_replay as F  # noqa: E402
import run_extension as R  # noqa: E402

# (line_number, sus, entropy, is_bug)
LINES = [(10, 0.9, 1.0, False), (11, 0.8, 5.0, True), (12, 0.8, 0.5, False), (13, 0.5, 9.0, False), (14, 0.4, 0.1, True)]


def test_first_and_last_hit():
    ordered = F.by_sus(LINES)
    assert F.first_hit(ordered) == 2
    assert F.last_hit(ordered) == 5
    assert F.first_hit([]) == F.MISS and F.last_hit([]) == F.MISS


def test_stable_sort_keeps_file_order_on_ties():
    assert [x[0] for x in F.by_sus(LINES)] == [10, 11, 12, 13, 14]


def test_window_rerank_uses_combined_score():
    window, rest = F.window_rerank(LINES, 4)
    assert [x[0] for x in window] == [13, 11, 10, 12]
    assert [x[0] for x in rest] == [14]


def test_common_rule_cannot_change_top5_with_four_line_window():
    for lines in (LINES, LINES[::-1], [(1, 0.2, 3.0, False)] * 3 + [(9, 0.1, 0.0, True)] * 3):
        s, r = F.common_bug(lines, 4)
        assert (s <= 5) == (r <= 5)


def test_released_bug_reproduces_shadowed_variable():
    shadowed, _, rerank = F.released_bug(LINES, 5)
    assert shadowed == 0.4
    assert rerank == 2
    assert F.released_bug([], 5)[0] == F.MISS


def test_find_top_collapses_ties():
    sus = {"1": 0.9, "2": 0.5, "3": 0.5, "4": 0.1}
    assert F.find_top_bug(sus, [2]) == F.MISS
    assert F.find_top_bug(sus, [3]) == 2


def test_mcnemar_and_interval():
    assert F.mcnemar_exact(0, 0) == 1.0
    assert abs(F.mcnemar_exact(0, 6) - 2 / 64) < 1e-12
    d, lo, hi = F.paired_diff_ci(2, 8, 100)
    assert abs(d - 0.06) < 1e-12 and lo < d < hi


def test_dev_split_is_deterministic():
    assert F.in_dev_slice("Chart-1") == F.in_dev_slice("Chart-1")
    share = sum(F.in_dev_slice(f"Math-{i}") for i in range(1, 2001)) / 2000
    assert 0.15 < share < 0.25


def test_verdict_rules():
    top = {"rerank_only": 20, "sbfl_only": 5, "diff": 0.06, "mcnemar_p": 0.004, "ci95": [0.02, 0.10]}
    assert R.verdict(top, (0.55, 0.70)) == "supported"
    assert R.verdict(top, (0.45, 0.70)).startswith("gain without")
    assert R.verdict(dict(top, rerank_only=3, sbfl_only=2), (0.55, 0.7)).startswith("inconclusive")
    tie = {"rerank_only": 6, "sbfl_only": 6, "diff": 0.0, "mcnemar_p": 1.0, "ci95": [-0.02, 0.02]}
    assert R.verdict(tie, (0.4, 0.6)).startswith("tie")


def test_preflight_refuses_changed_seal_and_existing_results(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    from prt import integrity
    integrity.seal(str(tmp_path), ["a.txt"])
    assert R.preflight(str(tmp_path)) == []
    (tmp_path / "a.txt").write_text("y")
    assert any("changed" in p for p in R.preflight(str(tmp_path)))
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "extension").mkdir()
    assert any("never overwritten" in p for p in R.preflight(str(tmp_path)))
    assert json.loads((tmp_path / "results" / "freeze.json").read_text())["files"]


def test_arm_summary_and_bootstrap_on_synthetic_bugs():
    per_bug = [{"k4": (1, 2)}, {"k4": (2, 1)}, {"k4": (3, 1)}, {"k4": (99, 99)}]
    top1 = R.arm_summary(per_bug, 4)["top1"]
    assert (top1["sbfl"], top1["rerank"], top1["sbfl_only"], top1["rerank_only"]) == (1, 2, 1, 2)
    mean, lo, hi = R.bootstrap_mean([0.5, 1.0, 0.0, 1.0])
    assert mean == 0.625 and 0.0 <= lo <= mean <= hi <= 1.0
    assert R.bootstrap_mean([0.5, 1.0, 0.0, 1.0]) == (mean, lo, hi)


def test_cohort_is_250_held_out_bugs():
    if not os.path.isdir(R.RES):
        return
    bugs = R.cohort()
    assert len(bugs) == R.N_EVAL == 250
    assert not any(F.in_dev_slice(f"{p}-{b}") for p, b in bugs)
