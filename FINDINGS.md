# Findings: does LLL cost integer-forcing outage rate on 2 by 2 Rayleigh channels?

Paper: Zhan, Nazer, Erez, Gastpar, "Integer-Forcing Linear Receivers", IEEE Transactions on Information Theory, 2014 (arXiv 1003.5966v4), Section VI.C. The figures do not say how the integer matrix A was searched. We asked how much 1 percent outage rate an LLL-chosen A gives up against the exact choice (the successive minima) on the paper's 2 by 2 complex Rayleigh setting at 20 dB.

## Primary result

- On 50,000 channel draws at 20 dB (seed 20261202), the 1 percent outage rate was 6.215 bits per complex channel use for exact integer-forcing and 6.208 for LLL integer-forcing (actual local execution).
- The difference D (exact minus LLL) was 0.0071 bits, with a paired bootstrap 95 percent interval of 0.000 to 0.031 (2,000 resamples, seed 7).
- The upper end, 0.031, is below the 0.1 bit equivalence margin fixed in the sealed protocol, so the verdict is a tie: the hypothesis holds. The interval is also tighter than the 0.025 bit precision floor requires (half-width about 0.015).
- Of the 50,000 draws, LLL was strictly below exact on 4,597 (9.2 percent), well above the floor of 100 discordant draws. Among the 501 draws at or below the exact 1 percent outage rate, LLL was worse on 4 (0.8 percent). So LLL does lose on some draws, but almost none of them are in the tail that sets the 1 percent outage rate.

## Control and comparison receivers

Exact integer-forcing on the same draws is the control. The paper's other receivers, on a separate 10,000 draws at 20 dB (seed 20261223), gave these 1 percent outage rates: joint ML 6.72, exact integer-forcing 6.03, LLL integer-forcing 6.01, V-BLAST II 4.33, linear MMSE 1.90. The order matches the paper's Fig. 7: joint ML first, then integer-forcing, V-BLAST II and linear MMSE. Curves for 11 SNR points from 0 to 20 dB are in results/extension-summary.json.

## Checks

- A separately implemented local validation (validate/validate_extension.py, NumPy and the standard library only) passed 21 of 21 checks. It recomputed D, the interval, the verdict and the mechanism counts, and rejected 6 of 6 planted corruptions. For the first 200 of the 50,000 primary draws it recomputed joint ML, exact integer-forcing, V-BLAST II and linear MMSE from the seed with its own code; the largest absolute difference was 7e-13.
- A clean rerun of all 5 receivers matched with 0 differences, including an identical sha256 for the per-draw primary rates.
- The sealed protocol files were unchanged before and after the run (0 of 8 changed).

## What did not match or failed

- Against the paper's Fig. 7, read by eye, our integer-forcing curve sits about 0.3 bits low at 20 dB (baseline slice, 5,000 draws: 5.99 against about 6.3). The joint ML minus integer-forcing gap there was 0.86 bits against a by-eye gap of about 0.4. On the larger 10,000 draw slice the gap is 0.68 bits. We did not test the cause; candidates are the paper's draw count, its A search, and its SNR normalization, none of which the paper states. This is a difference in setup, not a finding against the paper.
- In development, a first test run failed 2 of 8 tests on an enumeration radius tolerance bug, fixed before the seal. The validator's first brute-force range, entries in [-3, 3], missed the exact optimum on 1 of 30 dry-check draws, so it was widened to [-8, 8].

## Limits

- One setting only: 2 by 2 complex channels with i.i.d. Rayleigh entries, real-valued integer matrices, rates from the paper's closed forms rather than simulated codes.
- The validator checks LLL rates only against the exact bound; it does not re-derive them.
- The LLL parameter was fixed at delta 0.75. Other values were not tried.

## Unrun

- V-BLAST III and V-BLAST IV, because the paper does not give the rate split optimizer (Definition 9).
- Larger antenna counts, complex-structured integer matrices and finite-blocklength codes.
- A literature search for whether this comparison has been published (quick depth).
