# Gap

Paper: Zhan, Nazer, Erez, Gastpar, "Integer-Forcing Linear Receivers", IEEE Transactions on Information Theory 60(12), 2014, arXiv 1003.5966v4.

## Demonstrated

- The integer-forcing receiver decodes integer combinations of the transmitted lattice codewords and then inverts the integer matrix A. Theorem 4 gives its sum rate in closed form: the rate is set by the longest of the M rows of A under the quadratic form a^T (I + SNR H^T H)^{-1} a.
- Section VI.C simulates a 2 by 2 complex MIMO channel with i.i.d. Rayleigh fading and receiver-only CSI, 0 to 20 dB. Fig. 7 (1 percent outage rate), Fig. 8 (5 percent) and Fig. 9 (outage probability at sum rate 6) show integer-forcing close to joint ML and above V-BLAST II, V-BLAST III and linear MMSE from medium SNR onwards. At 20 dB, 1 percent outage, the by-eye values are about 6.3 bits for integer-forcing against about 6.7 for joint ML and about 1.8 for linear MMSE.
- Theorem 5 shows integer-forcing reaches the joint ML diversity-multiplexing tradeoff for independent streams when receive antennas are at least transmit antennas.
- Assumptions: lattice codes at large blocklength, equal rate per real stream, real-valued representation with 2N_T real streams, perfect CSI at the receiver.

## Reproducible here

- All rates are closed-form, the channel is synthetic, and one draw takes about 1.8 ms for all five rates on this laptop (authored diagnostic, 600 draws). Fig. 7 and Fig. 8 for joint ML, integer-forcing, V-BLAST II and linear MMSE can be recomputed on a CPU in minutes.
- Not reproducible from the paper alone: V-BLAST III, whose rate split comes from an optimization over channel statistics that the paper defines (Definition 9) but does not give a solver or the split it used.

## Weakness

- The paper does not say how the integer matrix A was found for the figures. Section V.D names LLL as a polynomial-time approximation and Corollary 2 bounds an exhaustive search, but the plotted curves could come from either. LLL returns a basis, not the successive minima, so an LLL-based receiver can sit below the Theorem 4 rate on some channels.
- No draw count, no confidence intervals. The 1 percent outage rate is a tail quantile and depends on the few channels where A search is hardest (ill-conditioned H), which is exactly where LLL is least tight.

## Prior work

- The paper itself names LLL as the practical search (Section V.D) and gives no measured gap between LLL and the exact rate.
- Later work met during reading: none read at quick depth. The closest known line is lattice-reduction-aided MIMO detection, where LLL is reported near-optimal in low dimension; whether that carries over to the integer-forcing outage tail was not checked in the literature (not searched, quick depth).

## Outcomes

- Useful: a measured, interval-bounded gap between the 1 percent outage rate of LLL-based and exact integer-forcing at 20 dB on the paper's own 2 by 2 setting, with the share of draws where LLL is strictly worse.
- Tie: the gap's 95 percent interval sits inside plus or minus 0.1 bits per complex channel use. That says the paper's curve does not depend on the search method in this setting.
- Failure: the baseline does not reproduce the paper's ordering (joint ML >= integer-forcing > V-BLAST II > linear MMSE at 20 dB), or the interval is too wide to tell a tie from a 0.1-bit loss.
