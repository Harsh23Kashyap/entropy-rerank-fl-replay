"""Check a bench export (case-<bug>.json) against the site's data file and the claims.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Accepts the export only if its provenance matches the data file, its claim ids exist, its window equals the
published window for that bug, and the two orders and first-hit ranks recompute from the exported line values.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ALPHA, BETA = 0.6, 0.4
MISS = 99


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        fail("usage: check_export.py <export.json> [data.json]")
    export = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(
        (p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json found; build the site first")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "case", "rule"):
        if key not in export:
            fail(f"export lacks {key}")
    if export["schema"] != 1 or export["package_version"] != data["package_version"]:
        fail("schema or package version differs from the data file")
    if export["data_sha256"] != data["data_sha256"]:
        fail("export was made from a different data file")
    known = {c["id"] for c in data["claims"]}
    if not export["claim_ids"] or not set(export["claim_ids"]) <= known:
        fail(f"unknown claim ids {sorted(set(export['claim_ids']) - known)}")
    case = export["case"]
    published = next((c for c in data["cases"] if c["bug"] == case["bug"]), None)
    if published is None:
        fail(f"{case['bug']} is not a published case")
    if case["window"] != published["window"] or case["source_sha256"] != published["source_sha256"]:
        fail("window or source hash differs from the published case")
    window = case["window"]
    sbfl = sorted(window, key=lambda l: l["sbfl_slot"])
    if [l["sus"] for l in sbfl] != sorted((l["sus"] for l in window), reverse=True):
        fail("SBFL slots are not in descending sus order")
    rerank = sorted(sbfl, key=lambda l: ALPHA * l["sus"] + BETA * l["entropy"], reverse=True)
    if [l["rerank_slot"] for l in rerank] != list(range(1, len(window) + 1)):
        fail("re-rank slots do not follow the released weights")
    hits = case["first_hit"]
    for name, order in (("sbfl", sbfl), ("rerank", rerank)):
        inside = next((i for i, l in enumerate(order, 1) if l["buggy"]), None)
        expected = [published["k4"][0], published["k4"][1]][0 if name == "sbfl" else 1]
        if hits[name] != expected or (inside is not None and hits[name] != inside) or (inside is None and hits[name] <= len(window)):
            fail(f"{name} first-hit rank {hits[name]} does not recompute")
    print(f"PASS {case['bug']}: {len(window)} lines, first hit SBFL {hits['sbfl']}, re-rank {hits['rerank']}, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
