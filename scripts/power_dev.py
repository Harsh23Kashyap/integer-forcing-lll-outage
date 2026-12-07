"""Discriminating-power check on a development slice (seed 11, 5,000 draws at 20 dB).

Writes results/power-dev.json once.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import analyze  # noqa: E402
import ifsim  # noqa: E402
from run_extension import SCHEMES, draw_rates  # noqa: E402

out = os.path.join(PKG, "results", "power-dev.json")
if os.path.exists(out):
    sys.exit(f"refusing to overwrite {out}")
n_dev, n_eval = 5000, 50000
r = draw_rates(11, n_dev, 20)
ex, ll = r[:, SCHEMES.index("if_exact")], r[:, SCHEMES.index("if_lll")]
point, lo, hi = analyze.quantile_diff_ci(ex, ll)
half = (hi - lo) / 2
ml_if = analyze.quantile_diff_ci(r[:, SCHEMES.index("ml")], ex)
if_vb = analyze.quantile_diff_ci(ex, r[:, SCHEMES.index("vblast2")])
rec = {"label": "authored diagnostic", "seed": 11, "draws": n_dev, "snr_db": 20,
       "exact_minus_lll_1pct": {"value": point, "ci95": [lo, hi], "half_width": half,
                                "projected_half_width_at_50000": half * math.sqrt(n_dev / n_eval)},
       "ml_minus_if_exact_1pct": {"value": ml_if[0], "ci95": [ml_if[1], ml_if[2]]},
       "if_exact_minus_vblast2_1pct": {"value": if_vb[0], "ci95": [if_vb[1], if_vb[2]]},
       "mechanism": analyze.mechanism(ex, ll),
       "outage_rate_1pct": {s: ifsim.outage_rate(r[:, i], 0.01) for i, s in enumerate(SCHEMES)}}
with open(out, "x") as f:
    json.dump(rec, f, indent=1)
print(json.dumps(rec, indent=1))
