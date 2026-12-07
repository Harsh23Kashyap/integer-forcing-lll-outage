"""Seal check shared by the runners: the protocol and code must match results/freeze.json."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

REQUIRED = ["PROTOCOL.md", "src/ifsim.py", "scripts/run_extension.py", "scripts/analyze.py", "scripts/sealcheck.py",
            "environment/uv.lock"]


def require_seal(pkg=PKG):
    path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(path):
        sys.exit("no seal at results/freeze.json; refusing to run")
    import json
    with open(path) as f:
        sealed = json.load(f)["files"]
    missing = [r for r in REQUIRED if r not in sealed]
    changed = integrity.check_seal(pkg)
    if missing or changed:
        sys.exit(f"seal check failed: not sealed {missing}, changed {changed}")
