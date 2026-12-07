"""Outage rates of integer-forcing and baseline MIMO receivers, written from the closed-form
rates in Zhan, Nazer, Erez, Gastpar, "Integer-Forcing Linear Receivers" (arXiv 1003.5966v4).

All rates are sum rates in bits per complex channel use, computed on the real-valued
representation of a complex channel (M = 2 * complex transmit antennas real streams).
"""
import itertools
import math

import numpy as np


def real_channel(rng, nt_c, nr_c):
    """Complex i.i.d. CN(0, 1) entries mapped to the real-valued representation.

    Real and imaginary parts each have variance 1/2 and the real noise has unit variance,
    so the SNR argument multiplies H^T H directly (complex SNR per transmit antenna).
    """
    re = rng.standard_normal((nr_c, nt_c)) * math.sqrt(0.5)
    im = rng.standard_normal((nr_c, nt_c)) * math.sqrt(0.5)
    return np.block([[re, -im], [im, re]])


def rate_ml(H, snr):
    """Equation (2): joint ML with equal rates per real stream."""
    m = H.shape[1]
    best = math.inf
    for size in range(1, m + 1):
        for s in itertools.combinations(range(m), size):
            hs = H[:, s]
            _, logdet = np.linalg.slogdet(np.eye(H.shape[0]) + snr * hs @ hs.T)
            best = min(best, logdet / math.log(2) / (2 * size))
    return m * best


def _sinr_rate(b, h_own, h_int, snr):
    sig = snr * float(b @ h_own) ** 2
    den = float(b @ b) + snr * sum(float(b @ h) ** 2 for h in h_int)
    return 0.5 * math.log2(1.0 + sig / den)


def rate_mmse(H, snr):
    """Equation (7): linear MMSE, equal rates, limited by the worst stream."""
    m = H.shape[1]
    B = snr * H.T @ np.linalg.inv(np.eye(H.shape[0]) + snr * H @ H.T)
    worst = min(_sinr_rate(B[i], H[:, i], [H[:, j] for j in range(m) if j != i], snr) for i in range(m))
    return m * worst


def rate_vblast2(H, snr):
    """Equation (11): MMSE-SIC, best decoding order, equal rates.

    The max-min order is found greedily: at each step decode the remaining stream with the
    highest MMSE-SIC rate. For SIC with a min-of-rates objective this greedy order is optimal
    (each stream's SINR depends only on the set still undecoded), so no permutation search.
    """
    m = H.shape[1]
    remaining = list(range(m))
    worst = math.inf
    n = H.shape[0]
    while remaining:
        hr = H[:, remaining]
        inv = np.linalg.inv(np.eye(n) + snr * hr @ hr.T)
        best_rate, best_k = -1.0, None
        for k in remaining:
            b = snr * inv @ H[:, k]
            r = _sinr_rate(b, H[:, k], [H[:, j] for j in remaining if j != k], snr)
            if r > best_rate:
                best_rate, best_k = r, k
        worst = min(worst, best_rate)
        remaining.remove(best_k)
    return m * worst


def if_gram(H, snr):
    """The quadratic form of Theorem 4: ||D^{-1/2} V^T a||^2 = a^T (I + snr H^T H)^{-1} a."""
    m = H.shape[1]
    return np.linalg.inv(np.eye(m) + snr * H.T @ H)


def _rate_from_norms(q_rows, m):
    worst = max(q_rows)
    return m * max(-0.5 * math.log2(worst), 0.0)


def lll(G, delta=0.75):
    """LLL on the lattice with Gram matrix G. Returns a unimodular integer matrix T whose
    columns are the reduced basis coefficient vectors."""
    m = G.shape[0]
    L = np.linalg.cholesky(G)
    basis = [L.T[:, i].copy() for i in range(m)]
    T = np.eye(m, dtype=np.int64)

    def gso():
        bstar, mu = [], np.zeros((m, m))
        for i in range(m):
            v = basis[i].copy()
            for j in range(i):
                mu[i, j] = float(basis[i] @ bstar[j]) / float(bstar[j] @ bstar[j])
                v = v - mu[i, j] * bstar[j]
            bstar.append(v)
        return bstar, mu

    bstar, mu = gso()
    k = 1
    guard = 0
    while k < m:
        guard += 1
        if guard > 10000:
            raise RuntimeError("LLL did not converge")
        for j in range(k - 1, -1, -1):
            c = round(mu[k, j])
            if c != 0:
                basis[k] = basis[k] - c * basis[j]
                T[:, k] -= c * T[:, j]
                bstar, mu = gso()
        bk1 = float(bstar[k - 1] @ bstar[k - 1])
        if float(bstar[k] @ bstar[k]) >= (delta - mu[k, k - 1] ** 2) * bk1:
            k += 1
        else:
            basis[k], basis[k - 1] = basis[k - 1], basis[k]
            T[:, [k, k - 1]] = T[:, [k - 1, k]]
            bstar, mu = gso()
            k = max(k - 1, 1)
    return T


def rate_if_lll(G, m):
    T = lll(G)
    q = [float(T[:, i] @ G @ T[:, i]) for i in range(m)]
    return _rate_from_norms(q, m), T


def _enumerate(G, radius2):
    """All nonzero integer a (one of each +/- pair) with a^T G a <= radius2 (Fincke-Pohst)."""
    m = G.shape[0]
    R = np.linalg.cholesky(G).T
    out = []
    a = [0] * m

    def rec(i, partial):
        center = -sum(R[i, j] * a[j] for j in range(i + 1, m)) / R[i, i]
        span = math.sqrt(max(radius2 - partial, 0.0)) / abs(R[i, i])
        for v in range(math.ceil(center - span - 1e-12), math.floor(center + span + 1e-12) + 1):
            a[i] = v
            t = R[i, i] * v + sum(R[i, j] * a[j] for j in range(i + 1, m))
            p = partial + t * t
            if p <= radius2 * (1 + 1e-12):
                if i == 0:
                    out.append((p, tuple(a)))
                else:
                    rec(i - 1, p)
        a[i] = 0

    rec(m - 1, 0.0)
    pts = []
    for p, vec in out:
        if not any(vec):
            continue
        first = next(x for x in vec if x != 0)
        if first > 0:
            pts.append((p, vec))
    pts.sort()
    return pts


def rate_if_exact(G, m, radius2):
    """Exact integer-forcing rate: the m-th successive minimum of the lattice.

    radius2 must be an upper bound on it (the LLL basis maximum is one). Taking enumerated
    vectors in increasing norm and keeping each that raises the rank attains the successive
    minima (the independent sets of vectors form a matroid).
    """
    pts = _enumerate(G, radius2 * (1 + 1e-9) + 1e-12)
    chosen = []
    q = []
    for p, vec in pts:
        trial = chosen + [vec]
        if np.linalg.matrix_rank(np.array(trial, dtype=float)) == len(trial):
            chosen.append(vec)
            q.append(p)
            if len(chosen) == m:
                break
    if len(chosen) < m:
        raise RuntimeError("enumeration radius below the m-th successive minimum")
    return _rate_from_norms(q, m)


def all_rates(H, snr):
    m = H.shape[1]
    G = if_gram(H, snr)
    r_lll, T = rate_if_lll(G, m)
    radius2 = max(float(T[:, i] @ G @ T[:, i]) for i in range(m))
    return {
        "ml": rate_ml(H, snr),
        "if_lll": r_lll,
        "if_exact": rate_if_exact(G, m, radius2),
        "vblast2": rate_vblast2(H, snr),
        "mmse": rate_mmse(H, snr),
    }


def outage_rate(rates, rho):
    """Definition 8 on an empirical sample: sup{R : fraction of draws with rate < R <= rho}."""
    r = np.sort(np.asarray(rates))
    k = int(math.floor(rho * len(r) + 1e-9))
    return float(r[min(k, len(r) - 1)])
