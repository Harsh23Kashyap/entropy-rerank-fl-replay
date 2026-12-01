"""Extract selected members of the Zenodo replication zip by HTTP range requests, each checked against its CRC-32.

The full zip is 850 MB; the RQ1 SBFL plus InCoder inputs are about 1 MB compressed, so only those byte ranges are read.
"""
import argparse
import hashlib
import http.client
import json
import os
import struct
import time
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

URL = "https://zenodo.org/records/10851256/files/entropy-apr-replication.zip?download=1"
ZIP_SIZE = 850351085
CHUNK = 1 << 19


def get_range(start, end, attempts=6):
    data = b""
    for attempt in range(attempts):
        req = urllib.request.Request(URL, headers={"Range": f"bytes={start + len(data)}-{end}"})
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                data += resp.read()
        except http.client.IncompleteRead as exc:
            data += exc.partial
        except (OSError, http.client.HTTPException) as exc:
            print(f"retry {attempt + 1} for {start}-{end}: {exc}", flush=True)
            time.sleep(2 + attempt * 3)
        if len(data) == end - start + 1:
            return data
    raise IOError(f"range {start}-{end}: got {len(data)} bytes after {attempts} attempts")


def get_span(start, end, workers=8):
    parts = [(s, min(s + CHUNK - 1, end)) for s in range(start, end + 1, CHUNK)]
    with ThreadPoolExecutor(workers) as pool:
        return b"".join(pool.map(lambda p: get_range(*p), parts))


def central_directory(cache_path):
    if os.path.exists(cache_path):
        with open(cache_path, "rb") as f:
            return f.read()
    tail = get_range(ZIP_SIZE - 65536, ZIP_SIZE - 1)
    i = tail.rfind(b"PK\x06\x06")
    cd_size, cd_off = struct.unpack("<QQ", tail[i + 40:i + 56])
    cd = get_span(cd_off, cd_off + cd_size - 1)
    with open(cache_path, "wb") as f:
        f.write(cd)
    return cd


def parse_entries(cd):
    entries, pos = [], 0
    while pos + 46 <= len(cd) and cd[pos:pos + 4] == b"PK\x01\x02":
        (method, crc, csize, usize, nlen, xlen, clen) = struct.unpack("<H4xIIIHHH", cd[pos + 10:pos + 34])
        (offset,) = struct.unpack("<I", cd[pos + 42:pos + 46])
        name = cd[pos + 46:pos + 46 + nlen].decode("utf-8", "replace")
        extra = cd[pos + 46 + nlen:pos + 46 + nlen + xlen]
        q = 0
        while q + 4 <= len(extra):
            hid, hlen = struct.unpack("<HH", extra[q:q + 4])
            if hid == 1:
                vals, r = list(struct.unpack(f"<{hlen // 8}Q", extra[q + 4:q + 4 + (hlen // 8) * 8])), 0
                if usize == 0xFFFFFFFF:
                    usize, r = vals[r], r + 1
                if csize == 0xFFFFFFFF:
                    csize, r = vals[r], r + 1
                if offset == 0xFFFFFFFF:
                    offset = vals[r]
            q += 4 + hlen
        entries.append({"name": name, "method": method, "crc": crc, "csize": csize, "usize": usize, "offset": offset})
        pos += 46 + nlen + xlen + clen
    return entries


def extract(entries, out_dir):
    entries = sorted(entries, key=lambda e: e["offset"])
    start = entries[0]["offset"]
    end = min(ZIP_SIZE - 1, entries[-1]["offset"] + 30 + len(entries[-1]["name"].encode()) + entries[-1]["csize"] + 4096)
    buf = get_span(start, end)
    written = []
    for e in entries:
        p = e["offset"] - start
        if buf[p:p + 4] != b"PK\x03\x04":
            raise IOError(f"bad local header for {e['name']}")
        nlen, xlen = struct.unpack("<HH", buf[p + 26:p + 30])
        raw = buf[p + 30 + nlen + xlen:p + 30 + nlen + xlen + e["csize"]]
        data = zlib.decompress(raw, -15) if e["method"] == 8 else raw
        if zlib.crc32(data) != e["crc"] or len(data) != e["usize"]:
            raise IOError(f"CRC or size mismatch for {e['name']}")
        rel = e["name"].split("/", 1)[1]
        dest = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        written.append({"path": rel, "crc32": f"{e['crc']:08x}", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return written


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cd-cache", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("prefixes", nargs="+")
    args = ap.parse_args()
    entries = parse_entries(central_directory(args.cd_cache))
    chosen = [e for e in entries if any(e["name"].startswith(p) for p in args.prefixes) and not e["name"].endswith("/")]
    print(f"central directory entries: {len(entries)}; selected: {len(chosen)}; compressed bytes: {sum(e['csize'] for e in chosen)}")
    written, group = [], []
    for e in sorted(chosen, key=lambda e: e["offset"]):
        if group and e["offset"] - (group[-1]["offset"] + group[-1]["csize"]) > CHUNK:
            written += extract(group, args.out)
            group = []
        group.append(e)
    if group:
        written += extract(group, args.out)
    written.sort(key=lambda w: w["path"])
    digest = hashlib.sha256("".join(f"{w['sha256']}  {w['path']}\n" for w in written).encode()).hexdigest()
    with open(args.manifest, "w") as f:
        json.dump({"source": URL, "zip_bytes": ZIP_SIZE, "zip_md5": "99a6ed4db164171941842c81d034f92f",
                   "prefixes": args.prefixes, "files": len(written), "aggregate_sha256": digest, "entries": written}, f, indent=1)
        f.write("\n")
    print(f"extracted {len(written)} files, CRC-32 checked; aggregate sha256 {digest}")


if __name__ == "__main__":
    main()
