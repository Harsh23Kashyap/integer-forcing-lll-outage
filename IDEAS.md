# Ideas

## Candidates

1. LLL versus exact A search. Compute integer-forcing with an LLL-reduced A and with the exact successive minima (Fincke-Pohst enumeration inside the LLL radius) on the same channel draws, and measure the change in the 1 percent outage rate at 20 dB. Cheap: about 1.8 ms per draw for every rate together.
2. Gap to joint ML as a function of antenna count. Repeat the outage comparison at 3 by 3 and 4 by 4 complex to test whether integer-forcing stays within the 2 by 2 gap to joint ML as dimension grows. Costs grow with the 2^M subset search in equation (2) and the enumeration, so it is slower.
3. Complex-structured A. Restrict A to the real form of Gaussian-integer matrices and measure the outage rate lost against an unrestricted real A. Halves the search dimension.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the study paper itself: Section V.D proposes LLL as the polynomial-time approximation for choosing A and Corollary 2 bounds the exhaustive search, but no figure or table reports the outage-rate difference between the two. Candidate 1 may already be measured in later integer-forcing work; that was not checked, and no novelty claim is made.

## Chosen hypothesis

Candidate 1. Mechanism: the integer-forcing rate is set by the M-th successive minimum of the lattice with Gram matrix (I + SNR H^T H)^{-1}; LLL returns a basis whose longest vector can exceed that minimum, and the excess grows with the basis's ill-conditioning, which is concentrated in the outage tail.

Hypothesis: on 2 by 2 complex Rayleigh channels at 20 dB, the 1 percent outage rate of exact integer-forcing minus that of LLL integer-forcing is less than 0.1 bits per complex channel use.

Outcomes that can be told apart:
- Tie (hypothesis holds): the paired 95 percent bootstrap interval of the difference lies within [0, 0.1).
- LLL loses: the interval lies wholly at or above 0.1 bits.
- Inconclusive: the interval straddles 0.1.

The mechanism check: LLL can only lose on draws where its longest basis vector is longer than the 4th successive minimum. If the outage-rate difference is positive, those draws must be over-represented among the draws below the exact 1 percent quantile.
