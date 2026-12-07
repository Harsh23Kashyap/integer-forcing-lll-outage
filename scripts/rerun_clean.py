"""Clean rerun: the sealed runner and analysis into results/rerun/, then a comparison into results/rerun.json.

Run with the locked environment and bytecode off:
PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<empty temp dir> environment/.venv/bin/python -B scripts/rerun_clean.py
"""
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import analyze  # noqa: E402
import run_extension  # noqa: E402
from sealcheck import require_seal  # noqa: E402

ATOL = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    require_seal(PKG)
    out_json = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out_json):
        sys.exit("refusing to overwrite results/rerun.json")
    root = os.path.join(PKG, "results", "rerun")
    os.makedirs(os.path.join(root, "results"))
    started = time.time()
    run_extension.main(pkg=root, check_seal=False)
    analyze.main(pkg=root, check_seal=False)
    seconds = round(time.time() - started, 1)

    orig, new = os.path.join(PKG, "results"), os.path.join(root, "results")
    diffs, compared = [], []
    a = np.load(os.path.join(orig, "extension", "primary-rates.npy"))
    b = np.load(os.path.join(new, "extension", "primary-rates.npy"))
    compared.append("extension/primary-rates.npy (all 50,000 by 5 per-draw rates)")
    if a.shape != b.shape or not np.allclose(a, b, rtol=0, atol=ATOL):
        diffs.append({"field": "primary-rates.npy", "max_abs": float(np.max(np.abs(a - b))) if a.shape == b.shape else None})
    sa, sb = np.load(os.path.join(orig, "extension", "secondary-rates.npz")), np.load(os.path.join(new, "extension", "secondary-rates.npz"))
    for k in sa.files:
        compared.append(f"extension/secondary-rates.npz[{k}]")
        if k not in sb.files or sa[k].shape != sb[k].shape or not np.allclose(sa[k], sb[k], rtol=0, atol=ATOL):
            diffs.append({"field": f"secondary-rates.npz[{k}]"})
    with open(os.path.join(orig, "extension-summary.json")) as f:
        js_a = json.load(f)
    with open(os.path.join(new, "extension-summary.json")) as f:
        js_b = json.load(f)
    for field in ("value", "ci95", "verdict", "if_exact", "if_lll", "draws", "bootstrap"):
        compared.append(f"extension-summary.json:primary.{field}")
        if js_a["primary"][field] != js_b["primary"][field]:
            diffs.append({"field": f"primary.{field}", "original": js_a["primary"][field], "rerun": js_b["primary"][field]})
    compared.append("extension-summary.json:mechanism")
    if js_a["mechanism"] != js_b["mechanism"]:
        diffs.append({"field": "mechanism", "original": js_a["mechanism"], "rerun": js_b["mechanism"]})
    compared.append("extension-summary.json:secondary")
    if js_a["secondary"] != js_b["secondary"]:
        diffs.append({"field": "secondary"})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, numpy 2.3.5), no new build; "
                          "PYTHONDONTWRITEBYTECODE=1, python -B and PYTHONPYCACHEPREFIX set to an empty temp dir so existing __pycache__ is not read; fresh output directory results/rerun/",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<empty temp dir> <pkg>/environment/.venv/bin/python -B <pkg>/scripts/rerun_clean.py"],
           "methods_rerun": ["ml", "if_exact", "if_lll", "vblast2", "mmse"],
           "compared": compared, "excluded_fields": ["timings (run.json seconds)"],
           "tolerances": {"per-draw rates": f"absolute {ATOL}", "D, interval, verdict, mechanism, secondary": "exact"},
           "hashes": {"original primary-rates.npy": sha(os.path.join(orig, "extension", "primary-rates.npy")),
                      "rerun primary-rates.npy": sha(os.path.join(new, "extension", "primary-rates.npy"))},
           "seconds": seconds, "matched": not diffs, "differences": diffs}
    with open(out_json, "x") as f:
        json.dump(rec, f, indent=1)
    print("matched" if not diffs else f"NOT matched: {diffs}")


if __name__ == "__main__":
    main()
