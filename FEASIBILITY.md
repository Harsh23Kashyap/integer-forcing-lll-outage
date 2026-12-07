# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop, CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv.
- numpy 2.3.5 and pytest 8.4.2, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 30b3faedf27d25b026c2790ff6ee37dc3faccca999c13efff8c6a210e0e704fd).
- No compiled third-party code, no upstream code (the authors release none), no data download.

## Install commands actually used

```
cd environment
uv lock
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
```

## Pinned inputs

- Paper PDF arXiv 1003.5966v4, sha256 ebdfbceaeecd305f1e462e1aac4896c28c4c9bce0706b2b697cf5b214f07778b (read only; not needed to run).
- Channels are drawn from numpy.random.default_rng with fixed seeds: 1 for the development slice, 20261202 and 20261203 plus the SNR in dB for the sealed evaluation cohort.

## Preflight

- Exact integer-forcing rate matched a brute-force search over integer vectors with entries in [-3, 3] on 30 of 30 draws at 20 dB (authored diagnostic, seed 99), and on 15 of 15 draws in tests/test_ifsim.py.
- Time per draw for all five rates: about 1.8 ms over 600 draws at 0 and 20 dB (authored diagnostic). The sealed run is 50,000 plus 11 times 10,000 draws, about 160,000 draws, so about 5 minutes; with the clean rerun about 10 minutes.
- Unit tests: 8 of 8 passed before the seal (results/logs/pytest-presealed-2.log). A first run failed 2 of 8 because the enumeration radius had no floating-point slack and missed the LLL vectors on the boundary; the fix is in src/ifsim.py and that log is kept as results/logs/pytest-presealed.log.
