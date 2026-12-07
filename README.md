# Integer-forcing receivers: what does LLL cost at 1 percent outage?

A local study of one paper: Zhan, Nazer, Erez and Gastpar, "Integer-Forcing Linear Receivers", IEEE Transactions on Information Theory, 2014 (arXiv 1003.5966v4). The code reimplements the paper's closed-form rates in NumPy on synthetic channels; no upstream code exists or was used.

## The question

The paper's figures do not say how the integer matrix A was searched. We asked how much 1 percent outage rate an LLL-chosen A gives up against the exact choice (the successive minima), on the paper's 2 by 2 complex Rayleigh setting at 20 dB. The hypothesis, fixed in PROTOCOL.md before the run: the difference is under 0.1 bits per complex channel use.

## The finding

- On 50,000 channel draws at 20 dB, the 1 percent outage rate was 6.215 bits per complex channel use for exact integer-forcing (the control) and 6.208 for LLL integer-forcing.
- The difference was 0.0071 bits, with a paired bootstrap 95 percent interval of 0.000 to 0.031 (2,000 resamples). The upper end is below the 0.1 bit margin, so the verdict is a tie: the hypothesis holds.
- LLL was strictly below exact on 4,597 of 50,000 draws (9.2 percent), but on only 4 of the 501 draws in the 1 percent tail (0.8 percent).
- On a separate 10,000 draws at 20 dB, the 1 percent outage rates were joint ML 6.72, exact integer-forcing 6.03, LLL integer-forcing 6.01, V-BLAST II 4.33 and linear MMSE 1.90.

Full write-up: FINDINGS.md. Every number on the site and here is listed in CLAIMS.md and claims.json with its evidence file.

## What was reproduced, extended and built

- Reproduced (baseline, 5,000 draws): the receiver order of the paper's Fig. 7. Our integer-forcing curve sits about 0.3 bits below the figure at 20 dB (5.99 against about 6.3 read by eye); the cause was not isolated. See BASELINE_FIDELITY.md.
- Extended and measured: the LLL versus exact comparison above, under a sealed protocol (results/freeze.json).
- The application: a static site with the paper summary, our result, and a receiver bench that compares any 2 of the 5 receivers at 20 dB on a rate ruler and exports the comparison as JSON, which website/tools/check_export.py checks against the site's data.

## How to run

Needs uv and Node.js with npm.

```
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python scripts/analyze.py
environment/.venv/bin/python validate/validate_extension.py
```

The run, the analysis, the validator and the clean rerun (scripts/rerun_clean.py) each refuse to overwrite their saved outputs in results/, so run them in a fresh copy of this folder to reproduce from scratch. The run and the analysis check the seal through scripts/sealcheck.py, which imports the project toolkit from ../../toolkit; the toolkit is not part of this folder. The extension took about 2.5 minutes and the clean rerun about 4 minutes on one laptop.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The preview binds 127.0.0.1.

## Evidence labels

- actual local execution: the extension run, the baseline slice and the tests.
- locally frozen: the protocol and code, sealed before the run (8 files, results/freeze.json).
- separately implemented local validation: validate/validate_extension.py, 21 of 21 checks passed, 6 of 6 planted corruptions rejected.
- clean rerun: all 5 receivers rerun with 0 differences (results/rerun.json).
- locally QA checked: the site, 39 of 39 automated checks (qa/qa-report.json).
- unrun: V-BLAST III and IV, larger antenna counts, finite-blocklength codes, a literature search.
- awaiting deployment: the hosted site.

## Limits

- One setting: 2 by 2 complex channels with i.i.d. Rayleigh entries, real-valued integer matrices, closed-form rates rather than simulated codes.
- LLL used delta 0.75 only.
- The validator checks LLL rates against the exact bound but does not re-derive them.
- The absolute integer-forcing rates sit below the paper's Fig. 7 for reasons not isolated; the paired difference uses the same draws for both receivers.

## Licenses and credits

Our code is MIT (LICENSE). Dependencies and data: DATA_AND_LICENSES.md. Credits: THIRD_PARTY_NOTICES.md. The paper is cited, not redistributed.

Written by Harsh Kashyap with AI assistance; every number comes from the saved outputs in results/.
Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
