"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
WINDOWS = os.path.join(os.path.dirname(__file__), "windows.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def outcome(k4):
    sbfl, rerank = k4
    if sbfl == 1 and rerank == 1:
        return "both"
    if rerank == 1:
        return "rerank_only"
    return "sbfl_only" if sbfl == 1 else "neither"


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert json.load(open(os.path.join(PKG, "results", "rerun.json")))["matched"] is True, "rerun did not match"
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    per_bug = {r["bug"]: r for r in map(json.loads, open(os.path.join(PKG, "results", "extension", "per_bug.jsonl")))}
    windows = json.load(open(WINDOWS))
    cases = []
    for case in windows["cases"]:
        assert case["k4"] == per_bug[case["bug"]]["k4"], f"{case['bug']} window disagrees with per_bug.jsonl"
        cases.append({**case, "outcome": outcome(case["k4"])})
    primary, cohort = summary["primary_top1_k4"], summary["cohort"]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "chart": {"n": cohort["n"], "rerank": primary["rerank"], "sbfl": primary["sbfl"],
                  "shuffle": round(summary["secondary"]["random_shuffle_expected_top1_k4"], 1),
                  "can_score": cohort["n"] - cohort["empty_entropy_files"] - cohort["no_buggy_line_flagged"]},
        "example": next(c["bug"] for c in cases if c["outcome"] == "rerank_only"),
        "cases": cases,
        "sources": {"paper": "https://arxiv.org/abs/2404.15236", "artifact": "https://doi.org/10.5281/zenodo.10851256"},
    }
    data["data_sha256"] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
