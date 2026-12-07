# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

Zhan, Nazer, Erez, Gastpar, arXiv 1003.5966v4, Section VI.C, 2 by 2 complex MIMO, i.i.d. Rayleigh fading, receiver-only CSI. The authors release no code, outputs or logs, so this is a reimplementation check, not a replay.

- Fig. 7, 1 percent outage rate at 20 dB, read by eye from the rendered page (reading error about 0.2): joint ML about 6.7, integer-forcing about 6.3, V-BLAST II and V-BLAST III about 4.5, linear MMSE about 1.8 bits per complex channel use.
- Fig. 8, 5 percent outage rate at 20 dB, read by eye: joint ML about 8.8, integer-forcing about 8.0, V-BLAST II about 7.4, linear MMSE about 4.7.
- Text claims: integer-forcing nearly matches joint ML; V-BLAST II falls below integer-forcing from medium SNR onwards.

## Ours

- Same channel model, same rate formulas: equation (2) for joint ML, Theorem 4 (equation (31)) for integer-forcing, equation (7) for linear MMSE, equation (11) for V-BLAST II. Written in NumPy from the equations (src/ifsim.py).
- SNR normalization (not stated in the paper): complex entries CN(0, 1), so the real-valued representation has entries of variance 1/2 and unit-variance real noise; SNR multiplies H^T H directly.
- Integer matrix search for the baseline: LLL (delta 0.75). The paper does not say which search its figures used. The exact search (successive minima by enumeration) is computed on the same draws and reported beside it.
- V-BLAST II order: greedy max-SINR order, which attains the max-min order for MMSE-SIC; no permutation search.
- V-BLAST III is left out: it needs a statistics-based rate split (Definition 9) whose optimizer the paper does not give. Unrun.
- Development slice only: 5,000 draws per SNR point at 0, 4, 8, 12, 16, 20 dB, seed 1. The paper does not report its draw count.

## Tolerance

Stated before running.

- Ordering at 20 dB, for both the 1 percent and the 5 percent outage rate: joint ML >= integer-forcing > V-BLAST II > linear MMSE. Any inversion is a failure.
- Values at 20 dB within 0.5 bits of each by-eye value above (0.2 reading error plus Monte Carlo error at about 50 tail events per point for 1 percent outage). One value outside 0.5 but inside 1.0 is a partial match to be explained; any value off by more than 1.0, or two values outside 0.5, is a discrepancy.
- Gap between joint ML and integer-forcing at 20 dB, 1 percent outage, below 1.0 bit.

## Verdict

Run 2026-12-02, results/baseline-dev.json, receipt results/receipts/baseline-dev.json.gz, log results/logs/baseline-dev.log (actual local execution, 27.8 s, exit 0). It ran directly rather than through the heavy queue: the queue was held by other long jobs, and a 28-second script is under the few-minute line for heavy work. The queued attempt was cancelled before it started and left no output.

Within tolerance. Values at 20 dB, 5,000 draws, ours against the by-eye paper value:

- 1 percent outage rate: joint ML 6.85 against 6.7, integer-forcing (exact) 5.99 against 6.3, V-BLAST II 4.09 against 4.5, linear MMSE 2.01 against 1.8. All 4 within 0.5.
- 5 percent outage rate: joint ML 8.91 against 8.8, integer-forcing 8.16 against 8.0, V-BLAST II 7.05 against 7.4, linear MMSE 4.60 against 4.7. All 4 within 0.5.
- Ordering joint ML >= integer-forcing > V-BLAST II > linear MMSE holds at 20 dB for both outage levels.
- Joint ML minus integer-forcing at 1 percent outage: 0.86 bits, under the 1.0 limit but about twice the by-eye paper gap of about 0.4. Integer-forcing sits about 0.3 below the paper's curve. Possible causes, not tested: the paper's draw count and A search, or a different SNR normalization. This is a stated limit on how closely the curve is reproduced.
- At 0 to 8 dB, V-BLAST II equals joint ML to 1e-12 on our draws and integer-forcing is within 0.15 bits of both at 1 percent outage, consistent with the paper's overlap below about 8 dB.
- LLL and exact integer-forcing gave the same 1 percent outage rate to 1e-9 at 0, 4, 8, 12 and 20 dB and differed by 0.012 at 16 dB, though LLL was strictly worse on 377 to 504 of 5,000 draws per point.
