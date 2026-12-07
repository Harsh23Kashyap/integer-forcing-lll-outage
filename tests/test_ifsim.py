import itertools
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import ifsim  # noqa: E402
import run_extension  # noqa: E402


def brute_force_if(G, box=3):
    vecs = [np.array(v) for v in itertools.product(range(-box, box + 1), repeat=G.shape[0]) if any(v)]
    vecs.sort(key=lambda v: float(v @ G @ v))
    chosen, q = [], []
    for v in vecs:
        if np.linalg.matrix_rank(np.array(chosen + [v], float)) == len(chosen) + 1:
            chosen.append(v)
            q.append(float(v @ G @ v))
        if len(chosen) == G.shape[0]:
            break
    return G.shape[0] * max(-0.5 * np.log2(max(q)), 0.0)


def test_exact_matches_brute_force_and_bounds_lll():
    rng = np.random.default_rng(12345)
    for _ in range(15):
        H = ifsim.real_channel(rng, 2, 2)
        G = ifsim.if_gram(H, 100.0)
        r_lll, T = ifsim.rate_if_lll(G, 4)
        assert abs(round(np.linalg.det(T))) == 1
        rad = max(float(T[:, i] @ G @ T[:, i]) for i in range(4))
        ex = ifsim.rate_if_exact(G, 4, rad)
        assert ex == pytest.approx(brute_force_if(G), abs=1e-9)
        assert ex >= r_lll - 1e-9


def test_rate_ordering_per_draw():
    rng = np.random.default_rng(4321)
    for snr in (1.0, 10.0, 100.0):
        for _ in range(20):
            r = ifsim.all_rates(ifsim.real_channel(rng, 2, 2), snr)
            assert r["ml"] >= r["if_exact"] - 1e-6
            assert r["if_exact"] >= r["mmse"] - 1e-6
            assert r["vblast2"] >= r["mmse"] - 1e-6


def test_identity_channel_rates():
    H = np.eye(4)
    snr = 15.0
    expected = 4 * 0.5 * np.log2(1 + snr)
    r = ifsim.all_rates(H, snr)
    for k in ("ml", "if_exact", "if_lll", "vblast2", "mmse"):
        assert r[k] == pytest.approx(expected, rel=1e-9)


def test_outage_rate_definition():
    rates = np.arange(1, 101, dtype=float)
    assert ifsim.outage_rate(rates, 0.01) == 2.0
    assert ifsim.outage_rate(rates, 0.05) == 6.0


def test_verdict_bands():
    assert analyze.verdict(0.0, 0.05) == "tie (hypothesis holds)"
    assert analyze.verdict(0.12, 0.3) == "LLL loses"
    assert analyze.verdict(0.05, 0.2) == "inconclusive"


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        run_extension.main(pkg=str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "results" / "extension").mkdir(parents=True)
    with pytest.raises(SystemExit):
        run_extension.main(pkg=str(tmp_path), check_seal=False)


def test_runner_and_analysis_small(tmp_path):
    run_extension.main(pkg=str(tmp_path), primary={"seed": 1, "draws": 200, "snr_db": 20},
                       secondary={"seed": 2, "draws": 100, "snr_db": [0, 20]}, check_seal=False)
    analyze.main(pkg=str(tmp_path), check_seal=False)
    with pytest.raises(SystemExit):
        analyze.main(pkg=str(tmp_path), check_seal=False)
