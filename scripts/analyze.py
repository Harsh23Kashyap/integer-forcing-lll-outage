"""Primary endpoint and secondary measures from results/extension/. Writes results/extension-summary.json once."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import ifsim  # noqa: E402
from sealcheck import require_seal  # noqa: E402

MARGIN = 0.1
BOOT = 2000
BOOT_SEED = 7


def quantile_diff_ci(exact, lll, rho=0.01, boot=BOOT, seed=BOOT_SEED):
    """Paired bootstrap of outage_rate(exact) - outage_rate(lll); the draw is the unit."""
    point = ifsim.outage_rate(exact, rho) - ifsim.outage_rate(lll, rho)
    rng = np.random.default_rng(seed)
    n = len(exact)
    diffs = np.empty(boot)
    for b in range(boot):
        idx = rng.integers(0, n, n)
        diffs[b] = ifsim.outage_rate(exact[idx], rho) - ifsim.outage_rate(lll[idx], rho)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return float(point), float(lo), float(hi)


def verdict(lo, hi, margin=MARGIN):
    if hi < margin:
        return "tie (hypothesis holds)"
    if lo >= margin:
        return "LLL loses"
    return "inconclusive"


def mechanism(exact, lll, rho=0.01):
    """Share of LLL-worse draws in the whole cohort and among draws below the exact 1 percent outage rate."""
    worse = lll < exact - 1e-9
    cut = ifsim.outage_rate(exact, rho)
    tail = exact <= cut
    return {"lll_worse_draws": int(worse.sum()), "draws": int(len(exact)),
            "tail_draws": int(tail.sum()), "lll_worse_in_tail": int((worse & tail).sum())}


def main(pkg=PKG, check_seal=True):
    if check_seal:
        require_seal(pkg)
    out = os.path.join(pkg, "results", "extension-summary.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    d = os.path.join(pkg, "results", "extension")
    with open(os.path.join(d, "run.json")) as f:
        schemes = json.load(f)["schemes"]
    prim = np.load(os.path.join(d, "primary-rates.npy"))
    ex, ll = prim[:, schemes.index("if_exact")], prim[:, schemes.index("if_lll")]
    point, lo, hi = quantile_diff_ci(ex, ll)
    sec = np.load(os.path.join(d, "secondary-rates.npz"))
    curves = {k: {"outage_rate_1pct": {s: ifsim.outage_rate(sec[k][:, i], 0.01) for i, s in enumerate(schemes)},
                  "outage_rate_5pct": {s: ifsim.outage_rate(sec[k][:, i], 0.05) for i, s in enumerate(schemes)},
                  "p_out_at_6": {s: float(np.mean(sec[k][:, i] < 6.0)) for i, s in enumerate(schemes)}}
              for k in sorted(sec.files, key=int)}
    summary = {"label": "actual local execution",
               "primary": {"endpoint": "outage_rate_1pct(if_exact) - outage_rate_1pct(if_lll) at 20 dB",
                           "value": point, "ci95": [lo, hi], "margin": MARGIN, "verdict": verdict(lo, hi),
                           "if_exact": ifsim.outage_rate(ex, 0.01), "if_lll": ifsim.outage_rate(ll, 0.01),
                           "draws": int(len(ex)), "bootstrap": {"resamples": BOOT, "seed": BOOT_SEED}},
               "mechanism": mechanism(ex, ll),
               "secondary": curves}
    if not math.isfinite(point):
        sys.exit("non-finite primary endpoint")
    with open(out, "x") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
