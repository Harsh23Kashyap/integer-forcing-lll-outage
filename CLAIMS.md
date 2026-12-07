# Claims

Every sentence and number that may appear on the site or in the email. Machine copy: claims.json.

| id | claim | label | evidence |
|---|---|---|---|
| C1 | On 50,000 channel draws at 20 dB, the 1 percent outage rate was 6.215 bits per complex channel use for exact integer-forcing and 6.208 for LLL integer-forcing. | actual local execution | results/extension-summary.json /primary/if_exact, /primary/if_lll, /primary/draws |
| C2 | The difference (exact minus LLL) was 0.0071 bits, with a paired bootstrap 95 percent interval of 0.000 to 0.031 (2,000 resamples). | actual local execution | results/extension-summary.json /primary/value, /primary/ci95, /primary/bootstrap |
| C3 | The upper end is below the 0.1 bit equivalence margin fixed in the sealed protocol, so the verdict is a tie: LLL costs less than 0.1 bits here. | locally frozen | results/extension-summary.json /primary/verdict, /primary/margin; PROTOCOL.md; results/freeze.json |
| C4 | LLL was strictly below exact on 4,597 of 50,000 draws (9.2 percent), but on only 4 of the 501 draws in the 1 percent tail (0.8 percent). | actual local execution | results/extension-summary.json /mechanism |
| C5 | On a separate 10,000 draws at 20 dB, the 1 percent outage rates were joint ML 6.72, exact integer-forcing 6.03, LLL integer-forcing 6.01, V-BLAST II 4.33 and linear MMSE 1.90. | actual local execution | results/extension-summary.json /secondary/20/outage_rate_1pct |
| C6 | An independent validator passed 21 of 21 checks and rejected 6 of 6 planted corruptions; recomputing 200 draws from the seed matched to within 7e-13. | separately implemented local validation | results/extension-validation.json |
| C7 | A clean rerun of all 5 receivers matched the first run with 0 differences. | clean rerun | results/rerun.json |
| C8 | Our integer-forcing curve sits about 0.3 bits below the paper's Fig. 7 at 20 dB (5.99 against about 6.3 read by eye, 5,000 draws), possibly from setup details the paper does not state. | actual local execution | results/baseline-dev.json; BASELINE_FIDELITY.md |
| C9 | V-BLAST III and IV, larger antenna counts and finite-blocklength codes were not run. | unrun | PROTOCOL.md |
