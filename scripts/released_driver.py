"""Run the authors' released rq1_fl.py functions, unmodified, inside a directory laid out like the replication zip."""
import os
import sys

released_dir, tree = sys.argv[1], sys.argv[2]
sys.path.insert(0, released_dir)
import rq1_fl  # noqa: E402

os.chdir(tree)
print("== find_top score_sbfl")
rq1_fl.find_top("score_sbfl")
print("== entropy_only filter 5")
rq1_fl.get_samples("fl_scores/score_sbfl", "fl_entropy_results/results_sbfl_incoder", 5, True)
for filt in (5, 10):
    print(f"== rerank filter {filt}")
    rq1_fl.get_samples("fl_scores/score_sbfl", "fl_entropy_results/results_sbfl_incoder", filt, False)
