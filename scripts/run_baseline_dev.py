"""Development-slice baseline: outage rates of the paper's receivers at 6 SNR points.

Writes results/baseline-dev.json once; refuses to overwrite.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import ifsim  # noqa: E402

SEED = 1
DRAWS = 5000
SNR_DB = [0, 4, 8, 12, 16, 20]
SCHEMES = ["ml", "if_exact", "if_lll", "vblast2", "mmse"]


def main(out=os.path.join(PKG, "results", "baseline-dev.json")):
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    rng = np.random.default_rng(SEED)
    started = time.time()
    points = []
    for snr_db in SNR_DB:
        snr = 10 ** (snr_db / 10)
        rates = {s: [] for s in SCHEMES}
        for _ in range(DRAWS):
            r = ifsim.all_rates(ifsim.real_channel(rng, 2, 2), snr)
            for s in SCHEMES:
                rates[s].append(r[s])
        points.append({
            "snr_db": snr_db,
            "outage_rate_1pct": {s: ifsim.outage_rate(rates[s], 0.01) for s in SCHEMES},
            "outage_rate_5pct": {s: ifsim.outage_rate(rates[s], 0.05) for s in SCHEMES},
            "p_out_at_6": {s: float(np.mean(np.array(rates[s]) < 6.0)) for s in SCHEMES},
            "lll_below_exact_draws": int(sum(a < b - 1e-9 for a, b in zip(rates["if_lll"], rates["if_exact"]))),
        })
        print(json.dumps(points[-1]), flush=True)
    record = {"label": "actual local execution", "slice": "development", "seed": SEED, "draws_per_point": DRAWS,
              "snr_db": SNR_DB, "seconds": round(time.time() - started, 1), "points": points}
    with open(out, "x") as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
