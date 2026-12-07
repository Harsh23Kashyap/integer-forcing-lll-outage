"""Separately implemented validation of the sealed extension.

Reads results/extension/ and results/extension-summary.json, recomputes the primary endpoint,
the interval, the verdict, the mechanism counts and the secondary curves with its own code, and
recomputes per-draw rates for the first SAMPLE draws of the primary seed from the paper's formulas
(joint ML, linear MMSE, V-BLAST II as the best of all 24 orders, integer-forcing with A from a
brute-force search over entries in [-8, 8]). Runs planted corruptions and checks each is rejected.
Writes results/extension-validation.json once.
"""
import hashlib
import itertools
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results")
SCHEMES = ["ml", "if_exact", "if_lll", "vblast2", "mmse"]
PRIMARY_SEED, PRIMARY_DRAWS, PRIMARY_SNR_DB = 20261202, 50000, 20
SEC_SEED, SEC_DRAWS, SEC_SNRS = 20261203, 10000, list(range(0, 21, 2))
MARGIN, BOOT, BOOT_SEED = 0.1, 2000, 7
SAMPLE = 200
TOL = 1e-9
INTS = np.array(list(itertools.product(range(-8, 9), repeat=4)), dtype=float)
INTS = INTS[np.any(INTS != 0, axis=1)]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def outage(rates, rho):
    """Definition 8 on the empirical sample: the value at sorted position floor(rho N) + 1."""
    r = np.sort(np.asarray(rates))
    return float(r[min(int(math.floor(rho * len(r))), len(r) - 1)])


def channel(rng):
    re = rng.standard_normal((2, 2)) * math.sqrt(0.5)
    im = rng.standard_normal((2, 2)) * math.sqrt(0.5)
    return np.vstack([np.hstack([re, -im]), np.hstack([im, re])])


def r_ml(H, snr):
    m = H.shape[1]
    per = math.inf
    for k in range(1, m + 1):
        for S in itertools.combinations(range(m), k):
            Hs = H[:, S]
            cap = 0.5 * math.log2(np.linalg.det(np.eye(k) + snr * Hs.T @ Hs))
            per = min(per, cap / k)
    return m * per


def stream_rate(H, j, others, snr):
    h = H[:, j]
    Hi = H[:, others]
    K = np.eye(H.shape[0]) + snr * Hi @ Hi.T if others else np.eye(H.shape[0])
    return 0.5 * math.log2(1 + snr * h @ np.linalg.solve(K, h))


def r_mmse(H, snr):
    m = H.shape[1]
    return m * min(stream_rate(H, j, [i for i in range(m) if i != j], snr) for j in range(m))


def r_vblast2(H, snr):
    m = H.shape[1]
    best = -math.inf
    for order in itertools.permutations(range(m)):
        worst = min(stream_rate(H, j, list(order[t + 1:]), snr) for t, j in enumerate(order))
        best = max(best, worst)
    return m * best


def r_if_exact(H, snr):
    m = H.shape[1]
    G = np.linalg.inv(np.eye(m) + snr * H.T @ H)
    q = np.einsum("ij,jk,ik->i", INTS, G, INTS)
    chosen = []
    for idx in np.argsort(q, kind="stable"):
        trial = chosen + [INTS[idx]]
        if np.linalg.matrix_rank(np.array(trial)) == len(trial):
            chosen = trial
            worst = q[idx]
            if len(chosen) == m:
                break
    return m * max(-0.5 * math.log2(worst), 0.0)


def bootstrap(ex, ll):
    rng = np.random.default_rng(BOOT_SEED)
    n = len(ex)
    d = np.empty(BOOT)
    for b in range(BOOT):
        idx = rng.integers(0, n, n)
        d[b] = outage(ex[idx], 0.01) - outage(ll[idx], 0.01)
    lo, hi = np.percentile(d, [2.5, 97.5])
    return float(lo), float(hi)


def verdict(lo, hi):
    return "tie (hypothesis holds)" if hi < MARGIN else ("LLL loses" if lo >= MARGIN else "inconclusive")


def sample_rates(n):
    rng = np.random.default_rng(PRIMARY_SEED)
    snr = 10 ** (PRIMARY_SNR_DB / 10)
    out = np.empty((n, 4))
    for i in range(n):
        H = channel(rng)
        out[i] = [r_ml(H, snr), r_if_exact(H, snr), r_vblast2(H, snr), r_mmse(H, snr)]
    return out


def check(prim, sec, schemes, summary, expected, do_boot=True):
    """All checks on one candidate set of outputs. expected holds the independently recomputed sample and hashes."""
    c = []

    def add(name, ok, detail=""):
        c.append({"name": name, "ok": bool(ok), "detail": detail})

    add("schemes and column order", schemes == SCHEMES, str(schemes))
    add("primary shape 50,000 by 5", prim.shape == (PRIMARY_DRAWS, 5), str(prim.shape))
    add("secondary has 11 SNR points of 10,000 by 5",
        sorted(sec, key=int) == [str(s) for s in SEC_SNRS] and all(sec[k].shape == (SEC_DRAWS, 5) for k in sec))
    add("all rates finite and non-negative", np.all(np.isfinite(prim)) and np.all(prim >= 0)
        and all(np.all(np.isfinite(v)) and np.all(v >= 0) for v in sec.values()))
    ix = {s: i for i, s in enumerate(SCHEMES)}
    allp = [prim] + list(sec.values())
    ident = {"if_exact >= if_lll": all(np.all(a[:, ix["if_exact"]] >= a[:, ix["if_lll"]] - TOL) for a in allp),
             "ml >= if_exact": all(np.all(a[:, ix["ml"]] >= a[:, ix["if_exact"]] - TOL) for a in allp),
             "ml >= vblast2": all(np.all(a[:, ix["ml"]] >= a[:, ix["vblast2"]] - TOL) for a in allp),
             "vblast2 >= mmse": all(np.all(a[:, ix["vblast2"]] >= a[:, ix["mmse"]] - TOL) for a in allp),
             "if_exact >= mmse (A = I is feasible)": all(np.all(a[:, ix["if_exact"]] >= a[:, ix["mmse"]] - TOL) for a in allp)}
    for k, v in ident.items():
        add(f"identity per draw: {k}", v)
    smp = expected["sample"]
    got = prim[:SAMPLE][:, [ix["ml"], ix["if_exact"], ix["vblast2"], ix["mmse"]]]
    err = float(np.max(np.abs(got - smp))) if got.shape == smp.shape else math.inf
    add(f"first {SAMPLE} primary draws recomputed from seed {PRIMARY_SEED} (ml, if_exact, vblast2, mmse)", err <= 1e-6,
        f"max abs difference {err:.3g}")
    add(f"first {SAMPLE} draws: if_lll <= recomputed if_exact", got.shape == smp.shape
        and np.all(prim[:SAMPLE, ix["if_lll"]] <= smp[:, 1] + 1e-6))
    add("primary-rates.npy sha256 matches the hash taken at validation start",
        expected["primary_sha"] == hashlib.sha256(np.ascontiguousarray(prim).tobytes()).hexdigest())

    ex, ll = prim[:, ix["if_exact"]], prim[:, ix["if_lll"]]
    D = outage(ex, 0.01) - outage(ll, 0.01)
    p = summary["primary"]
    add("D recomputed equals reported", abs(D - p["value"]) <= TOL, f"recomputed {D:.6f}, reported {p['value']:.6f}")
    add("exact and LLL 1 percent outage rates equal reported",
        abs(outage(ex, 0.01) - p["if_exact"]) <= TOL and abs(outage(ll, 0.01) - p["if_lll"]) <= TOL)
    add("draws count equals reported", p["draws"] == len(ex) == PRIMARY_DRAWS)
    rec = {"primary_endpoint": D, "if_exact_1pct": outage(ex, 0.01), "if_lll_1pct": outage(ll, 0.01)}
    if do_boot:
        lo, hi = bootstrap(ex, ll)
        add("bootstrap interval recomputed equals reported", abs(lo - p["ci95"][0]) <= TOL and abs(hi - p["ci95"][1]) <= TOL,
            f"recomputed [{lo:.6f}, {hi:.6f}]")
        add("verdict recomputed equals reported", verdict(lo, hi) == p["verdict"], verdict(lo, hi))
        rec["ci95"] = [lo, hi]
        rec["verdict"] = verdict(lo, hi)
    worse = ll < ex - 1e-9
    tail = ex <= outage(ex, 0.01)
    mech = {"lll_worse_draws": int(worse.sum()), "draws": int(len(ex)), "tail_draws": int(tail.sum()),
            "lll_worse_in_tail": int((worse & tail).sum())}
    add("mechanism counts equal reported", mech == summary["mechanism"], json.dumps(mech))
    add("discordant floor (at least 100 draws with LLL strictly below exact)", mech["lll_worse_draws"] >= 100)
    rec["mechanism"] = mech
    bad = []
    for k, a in sec.items():
        for i, s in enumerate(SCHEMES):
            rs = summary["secondary"].get(k, {})
            want = (outage(a[:, i], 0.01), outage(a[:, i], 0.05), float(np.mean(a[:, i] < 6.0)))
            have = (rs.get("outage_rate_1pct", {}).get(s), rs.get("outage_rate_5pct", {}).get(s), rs.get("p_out_at_6", {}).get(s))
            if any(h is None or abs(w - h) > TOL for w, h in zip(want, have)):
                bad.append(f"{k} dB {s}")
    add("secondary curves (11 SNR by 5 receivers by 3 measures) recomputed equal reported", not bad, ", ".join(bad[:5]))
    return c, rec


def main():
    out = os.path.join(RES, "extension-validation.json")
    if os.path.exists(out):
        sys.exit("refusing to overwrite results/extension-validation.json")
    paths = {r: os.path.join(PKG, r) for r in ("results/extension/primary-rates.npy", "results/extension/secondary-rates.npz",
                                               "results/extension/run.json", "results/extension-summary.json", "PROTOCOL.md")}
    inputs = {r: sha(p) for r, p in paths.items()}
    prim = np.load(paths["results/extension/primary-rates.npy"], allow_pickle=False)
    z = np.load(paths["results/extension/secondary-rates.npz"], allow_pickle=False)
    sec = {k: z[k] for k in z.files}
    with open(paths["results/extension/run.json"]) as f:
        run = json.load(f)
    with open(paths["results/extension-summary.json"]) as f:
        summary = json.load(f)
    meta_ok = (run["primary"] == {"seed": PRIMARY_SEED, "draws": PRIMARY_DRAWS, "snr_db": PRIMARY_SNR_DB}
               and run["secondary"] == {"seed": SEC_SEED, "draws": SEC_DRAWS, "snr_db": SEC_SNRS}
               and summary["primary"]["bootstrap"] == {"resamples": BOOT, "seed": BOOT_SEED}
               and summary["primary"]["margin"] == MARGIN)
    expected = {"sample": sample_rates(SAMPLE), "primary_sha": hashlib.sha256(np.ascontiguousarray(prim).tobytes()).hexdigest()}
    checks, recomputed = check(prim, sec, run["schemes"], summary, expected)
    checks.insert(0, {"name": "seeds, draw counts, SNR points, bootstrap and margin match PROTOCOL.md", "ok": bool(meta_ok), "detail": ""})

    ix = {s: i for i, s in enumerate(SCHEMES)}
    rng = np.random.default_rng(99)
    ll = prim[:, ix["if_lll"]]
    tail_row = int(np.argsort(ll, kind="stable")[int(0.01 * len(ll))])

    def reorder(p):
        q = p.copy()
        q[:SAMPLE] = q[rng.permutation(SAMPLE)]
        return q

    def score_change(p):
        q = p.copy()
        q[tail_row, ix["if_lll"]] -= 0.05
        return q

    def membership(p):
        q = np.delete(p, 7, axis=0)
        return np.vstack([q, p[[7]] * 1.0])

    def drop_rows(p):
        return p[:-10]

    def label_flip(p):
        q = p.copy()
        q[:, [ix["if_exact"], ix["if_lll"]]] = q[:, [ix["if_lll"], ix["if_exact"]]]
        return q

    corruptions = [("reorder the first 200 primary draws", reorder), ("lower one LLL rate at the 1 percent cut by 0.05", score_change),
                   ("membership change: move draw 8 to the end", membership), ("membership change: drop the last 10 draws", drop_rows),
                   ("label flip: swap the if_exact and if_lll columns", label_flip)]
    ctests = []
    for name, fn in corruptions:
        cc, _ = check(fn(prim), sec, run["schemes"], summary, expected, do_boot=False)
        failed = [x["name"] for x in cc if not x["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    flip = dict(summary, primary=dict(summary["primary"], verdict="LLL loses"))
    cc, _ = check(prim, sec, run["schemes"], flip, expected, do_boot=True)
    failed = [x["name"] for x in cc if not x["ok"]]
    ctests.append({"name": "label flip: reported verdict changed to 'LLL loses'", "rejected": bool(failed), "failed_checks": failed})

    rec = {"label": "separately implemented local validation", "validator": "validate/validate_extension.py",
           "inputs": inputs, "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in ctests),
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed,
           "scope": f"2 by 2 complex Rayleigh, primary 20 dB and secondary 0 to 20 dB; per-draw rates recomputed for the first {SAMPLE} of 50,000 primary draws; LLL rates checked only against the exact bound, not re-derived"}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print("passed" if rec["passed"] else "FAILED", [x["name"] for x in checks if not x["ok"]], [t["name"] for t in ctests if not t["rejected"]])


if __name__ == "__main__":
    main()
