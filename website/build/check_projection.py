"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    fresh = build()
    for key in ("chart", "example", "cases", "sources", "package_version", "schema"):
        if data.get(key) != fresh[key]:
            problems.append(f"{key} differs from a fresh projection of results/")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")
    backed = {v for c in claims.values() for v in c["display_values"]}
    for name, value in (("rerank", "C1"), ("sbfl", "C1"), ("n", "C1"), ("shuffle", "C5"), ("can_score", "C6")):
        if str(data["chart"][name]) not in claims[value]["display_values"]:
            problems.append(f"chart {name} {data['chart'][name]} is not a display value of {value}")
    per_bug = {r["bug"]: r["k4"] for r in map(json.loads, open(os.path.join(PKG, "results", "extension", "per_bug.jsonl")))}
    problems += [f"{c['bug']} ranks differ from per_bug.jsonl" for c in data["cases"] if per_bug.get(c["bug"]) != c["k4"]]
    print(f"checked {len(data['claims'])} claims, {len(data['cases'])} cases, {len(backed)} backed values")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
