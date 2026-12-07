# Paper selection: Bobak Nazer, Boston University

Checked 2026-12-02. Speed-first shortlist: 2 candidates, taken in order, the first one that passes the feasibility gate wins. Candidates come from the publications page at https://bobaknazer.github.io/research. Neither paper was named or offered by the professor.

Gate for this package: runs on a CPU-only Apple laptop, free tools (Python with pip-installed NumPy), public or synthetic data, primary experiment under 30 minutes including its clean rerun (about 15 minutes per run, estimated conservatively), and the claimed effect still visible at the reduced scale.

## Candidate 1: Integer-Forcing Linear Receivers

- Venue and year: IEEE Transactions on Information Theory, vol. 60, no. 12, pp. 7661-7685, December 2014.
- Authors: Jiening Zhan, Bobak Nazer, Uri Erez, Michael Gastpar. Nazer is second author. The arXiv v4 author footnote gives his affiliation as the Department of Electrical and Computer Engineering, Boston University. Co-author affiliations in the same footnote: Zhan formerly UC Berkeley EECS, then Google; Erez at Tel Aviv University; Gastpar at EPFL.
- Open access: https://arxiv.org/abs/1003.5966 (v4, 5 Aug 2014, 26 pages).
- Code: none released for this paper. The publications page links MATLAB code only for a different paper (Fig. 4 of the 2016 compute-and-forward paper), and MATLAB is not free. No LICENSE file exists to read. The rate formulas are given in closed form (the paper's Section VI.C names equation (31) for integer-forcing and equations (2), (7), (11) and (34) for joint ML, linear MMSE, V-BLAST II and V-BLAST III), so a separate NumPy implementation from the equations is the plan.
- Data: none needed. The outage experiment draws synthetic i.i.d. complex Rayleigh channel matrices, so there is no data license.
- Feasibility gate:
  - Authorship: pass (verified in the arXiv v4 author block).
  - Access: pass (arXiv PDF and LaTeX source downloaded).
  - Artifact: no upstream code; reimplementation from closed-form rates. Pass for a NumPy simulation, with the caveat that the paper does not say how its figure searched for A (exhaustive or LLL).
  - Data: pass (synthetic).
  - Compute fit: pass. A throwaway pure-Python LLL prototype (authored diagnostic, not a result) took about 0.59 ms per 4 by 4 real channel at 20 dB over 2,000 draws. At 50,000 draws times 11 SNR points that is about 5.5 minutes per run, about 11 minutes with the clean rerun.
  - Scale: pass. A 1 percent outage rate from 50,000 draws rests on about 500 outage events per SNR point, enough to see the gap between integer-forcing and linear MMSE that the paper reports (about 6.3 versus 1.8 bits per complex symbol at 20 dB, read from Fig. 7).
- Substance scores: scientific value 26/30 (the paper that introduced the integer-forcing receiver; the outage gap is its headline finite-SNR evidence), centrality 23/25 (integer-forcing and compute-and-forward are the core of Nazer's research line), headroom 14/20 (the paper does not report the number of Monte Carlo draws, the A search method, or confidence intervals; LLL versus exact search is an open check), scale invariance 14/15 (2 by 2 complex is the paper's own scale), application and fit 8/10. Total 85/100.

## Candidate 2: Detecting Correlated Gaussian Databases

- Venue and year: IEEE International Symposium on Information Theory (ISIT 2022), Espoo, Finland, June 2022.
- Authors: Zeynep K and Bobak Nazer (arXiv metadata and the publications page). Nazer is the second and last author; the group page lists the first author as his PhD student in BU ECE since Sep. 2018. Paper affiliations were not read because candidate 1 passed first.
- Open access: https://arxiv.org/abs/2206.12011.
- Code, data, gate and scores: not evaluated. Candidate 1 passed the gate, so under the speed-first rule this candidate was not opened further.

## Chosen paper

Chosen paper: Integer-Forcing Linear Receivers (Zhan, Nazer, Erez, Gastpar, IEEE Transactions on Information Theory 2014, arXiv 1003.5966v4). It is the first candidate and it passed every gate item. The result to reproduce is the 2 by 2 complex Rayleigh outage comparison in Section VI.C: Fig. 7 (1 percent outage rate), Fig. 8 (5 percent outage rate) and Fig. 9 (outage probability at target sum rate 6), where integer-forcing stays close to joint ML and well above linear MMSE.
