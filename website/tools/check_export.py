"""Check an exported receiver comparison against the site's data.json. Exit 1 on any mismatch."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if data_path is None:
        print("FAIL no data.json next to the checker")
        return 1
    data = json.load(open(data_path))
    record = json.load(open(path))
    bench = {r["key"]: r for r in data["bench"]}
    claim_ids = {c["id"] for c in data["claims"]}
    problems = []
    if record.get("schema") != 1:
        problems.append("schema is not 1")
    if record.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if record.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the saved data")
    if not record.get("claim_ids") or not set(record["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or unknown")
    receivers = record.get("receivers", [])
    if len(receivers) != 2:
        problems.append("expected 2 receivers")
    for r in receivers:
        src = bench.get(r.get("key"))
        if src is None:
            problems.append(f"unknown receiver {r.get('key')}")
            continue
        for field in ("name", "rate", "evidence"):
            if r.get(field) != src[field]:
                problems.append(f"{r['key']} {field} differs from the saved data")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
