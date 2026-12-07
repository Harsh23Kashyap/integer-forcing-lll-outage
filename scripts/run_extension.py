"""Sealed extension run: exact versus LLL integer-forcing on the evaluation cohort.

Primary: 50,000 draws at 20 dB, seed 20261202. Secondary: 10,000 draws per SNR point at
0, 2, ..., 20 dB, seed 20261203, all five receivers. Writes results/extension/ once.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import ifsim  # noqa: E402
from sealcheck import require_seal  # noqa: E402

PRIMARY = {"seed": 20261202, "draws": 50000, "snr_db": 20}
SECONDARY = {"seed": 20261203, "draws": 10000, "snr_db": list(range(0, 21, 2))}
SCHEMES = ["ml", "if_exact", "if_lll", "vblast2", "mmse"]


def draw_rates(seed, draws, snr_db, progress=None):
    rng = np.random.default_rng(seed)
    snr = 10 ** (snr_db / 10)
    out = np.empty((draws, len(SCHEMES)))
    for i in range(draws):
        r = ifsim.all_rates(ifsim.real_channel(rng, 2, 2), snr)
        out[i] = [r[s] for s in SCHEMES]
        if progress and (i + 1) % 5000 == 0:
            progress({"snr_db": snr_db, "done": i + 1, "of": draws, "t": round(time.time(), 1)})
    return out


def main(pkg=PKG, primary=PRIMARY, secondary=SECONDARY, check_seal=True):
    if check_seal:
        require_seal(pkg)
    outdir = os.path.join(pkg, "results", "extension")
    if os.path.exists(outdir):
        sys.exit(f"refusing to overwrite {outdir}")
    os.makedirs(outdir)
    log = os.path.join(outdir, "progress.jsonl")

    def progress(rec):
        with open(log, "a") as f:
            f.write(json.dumps(rec) + "\n")

    started = time.time()
    prim = draw_rates(primary["seed"], primary["draws"], primary["snr_db"], progress)
    np.save(os.path.join(outdir, "primary-rates.npy"), prim)
    sec = {}
    for snr_db in secondary["snr_db"]:
        sec[str(snr_db)] = draw_rates(secondary["seed"] + snr_db, secondary["draws"], snr_db, progress)
    np.savez(os.path.join(outdir, "secondary-rates.npz"), **sec)
    meta = {"label": "actual local execution", "schemes": SCHEMES, "primary": primary, "secondary": secondary,
            "seconds": round(time.time() - started, 1)}
    with open(os.path.join(outdir, "run.json"), "x") as f:
        json.dump(meta, f, indent=1)


if __name__ == "__main__":
    main()
