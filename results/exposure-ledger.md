# Exposure ledger

What has been looked at before the seal. The evaluation cohort seeds (20261202, 20261203 plus SNR in dB) have not been drawn.

- Seed 99: 600 draws at 0 and 20 dB for timing and 30 draws at 20 dB for the brute-force check (authored diagnostic, not kept as results).
- Seeds 12345 and 4321 and seeds 1 and 2 at 200 and 100 draws: unit tests only.
- Seed 1, 5,000 draws per point at 0, 4, 8, 12, 16, 20 dB: development-slice baseline (results/baseline-dev.json). This slice informed the cohort size and the precision check.
- Seed 11, 5,000 draws at 20 dB: discriminating-power check (results/power-dev.json, authored diagnostic). It showed the exact minus LLL difference at 1 percent outage as 0.005 bits (bootstrap 95 percent interval 0.000 to 0.114), so the direction of the dev result was seen before the seal.
