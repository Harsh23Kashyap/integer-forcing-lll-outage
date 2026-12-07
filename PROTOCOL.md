# Protocol: does LLL cost integer-forcing outage rate on 2 by 2 Rayleigh channels?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`. The development slices (seeds 1, 11 and the test seeds) were looked at before the seal and are listed in results/exposure-ledger.md. The evaluation seeds below have not been drawn.

## Question

Zhan, Nazer, Erez, Gastpar (arXiv 1003.5966v4, Section VI.C) plot integer-forcing outage rates without saying how the integer matrix A was searched. On their 2 by 2 complex Rayleigh setting at 20 dB, how much 1 percent outage rate does an LLL-chosen A lose against the exact choice (the successive minima)?

## Hypothesis

The 1 percent outage rate of exact integer-forcing minus that of LLL integer-forcing at 20 dB is less than 0.1 bits per complex channel use. Mechanism: the rate is set by the longest of the 4 chosen lattice vectors; LLL loses only on draws where its longest basis vector exceeds the 4th successive minimum, and the 1 percent outage rate moves only if such draws sit in the lowest 1 percent of exact rates.

## Data

Synthetic. Each draw is a 2 by 2 complex channel with i.i.d. CN(0, 1) entries, mapped to its 4 by 4 real-valued representation (entries of variance 1/2, unit real noise, SNR multiplies H^T H). Generator: numpy.random.default_rng (numpy 2.3.5, environment/uv.lock).

## Evaluation cohort

- Primary: 50,000 draws at 20 dB, seed 20261202.
- Secondary: 10,000 draws at each of 0, 2, ..., 20 dB (11 points), seed 20261203 plus the SNR in dB.
- The rule is fixed now. Development slices used before the seal: seed 1 (5,000 draws at 6 SNR points, baseline fidelity) and seed 11 (5,000 draws at 20 dB, power check).
- Size: the seed 11 slice gave a bootstrap 95 percent half-width of 0.057 bits on the primary difference at 5,000 draws, which scales to about 0.018 at 50,000. 50,000 is the smallest round size whose projected half-width stays under the precision floor of 0.025 bits (a quarter of the 0.1 margin); 25,000 projects to about 0.026.

## Methods

- Rates from the paper's closed forms, in src/ifsim.py: joint ML (equation (2), equal rates over all subsets of the 4 real streams), linear MMSE (equation (7)), V-BLAST II (equation (11), greedy max-SINR order, which attains the max-min order), integer-forcing (Theorem 4).
- LLL integer-forcing: LLL with delta 0.75 on the lattice with Gram matrix (I + SNR H^T H)^{-1}; A is the reduced basis.
- Exact integer-forcing: Fincke-Pohst enumeration of every integer vector inside the LLL basis's longest norm, taken in increasing norm, keeping each that raises the rank, until rank 4. This attains the successive minima. Tests check it against a brute-force search over entries in [-3, 3].
- Runner: scripts/run_extension.py (checks the seal, refuses to overwrite results/extension/). Analysis: scripts/analyze.py (checks the seal, refuses to overwrite results/extension-summary.json).

## Control

Exact integer-forcing on the same draws is the control: it is the rate Theorem 4 defines, and it uses the same channel knowledge as LLL. Joint ML, V-BLAST II and linear MMSE on the same draws are the paper's own comparison receivers and anchor the reproduction.

## Primary endpoint

D = outage_rate_1pct(exact) minus outage_rate_1pct(LLL) at 20 dB, in bits per complex channel use, with outage rate as in the paper's Definition 8 applied to the empirical sample (the rate of the draw at position floor(0.01 N) plus 1 in sorted order). Numerical target: the upper end of the 95 percent interval below 0.1.

## Analysis plan

- Independent unit: one channel draw. No clustering; draws are i.i.d.
- Paired: both receivers are evaluated on the same draws. D is never negative per draw, since exact is at least LLL on every draw.
- Interval: paired percentile bootstrap, 2,000 resamples, seed 7.
- Equivalence margin for a tie: 0.1 bits. Tie (hypothesis holds) if the interval's upper end is below 0.1; LLL loses if the lower end is at or above 0.1; inconclusive otherwise.
- Minimum detectable effect: with a projected half-width of about 0.018, a true D of about 0.13 or more puts the lower end above 0.1 with about 80 percent power (normal approximation).
- Discordant-pair floor: at least 100 of 50,000 draws must have LLL strictly below exact, so that the comparison is not vacuous; the seed 11 slice had 469 of 5,000. If fewer than 100, D is reported but called inconclusive about the mechanism.
- Mechanism check: count draws with LLL strictly worse, overall and among draws at or below the exact 1 percent outage rate. If D is at least 0.05, the in-tail share must exceed the overall share; if it does not, the mechanism is reported as not supported.

## Secondary measures

- 1 percent and 5 percent outage rates and outage probability at sum rate 6 for all five receivers at 11 SNR points (Fig. 7, 8, 9 shapes, without V-BLAST III).
- The ML minus exact integer-forcing gap at 20 dB.

## Costs

About 1.8 ms per draw for all five rates; about 160,000 draws, so about 5 minutes on one CPU core, plus the analysis bootstrap (under 1 minute). Run through `python3 -m prt heavy`.

## Rerun tolerance

The clean rerun in a fresh environment from uv.lock must give identical per-draw rates up to 1e-9 absolute and an identical D, interval and verdict (same seeds, same bootstrap seed). Timings are excluded.

## Failure handling

A crash, a seal mismatch or a refused overwrite stops the run; the partial results/extension/ and its log are kept. A fix is written as AMENDMENT-1.md and run into a new directory. An "enumeration radius below the m-th successive minimum" error is a bug, not a result, and is handled the same way.

## Validation scope

A separate validator, written by a different agent, recomputes D and the interval from results/extension/primary-rates.npy without importing src/ifsim.py or scripts/, and recomputes outage rates for a sample of draws from the channel seed with its own rate code. The validation covers this 2 by 2 complex setting at the listed SNR points only.

## Unrun

- V-BLAST III and V-BLAST IV (rate split not given in the paper).
- Larger antenna counts, complex-structured A, finite-blocklength codes.
- Literature novelty search (quick depth).
- The sealed extension run, the analysis, the validator and the clean rerun.
