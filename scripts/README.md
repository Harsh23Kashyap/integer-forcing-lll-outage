# scripts

- run_baseline_dev.py: baseline slice (5,000 draws, 6 SNR points, seed 1), written to results/baseline-dev.json.
- power_dev.py: power check at 20 dB (5,000 draws, seed 11), results/power-dev.json.
- run_extension.py and analyze.py: the sealed extension and its analysis, results/extension/ and results/extension-summary.json.
- rerun_clean.py: clean rerun of all 5 receivers into results/rerun/, compared in results/rerun.json.
- sealcheck.py: seal check used by the runners; it imports the project toolkit from ../../toolkit.

Each runner refuses to overwrite its saved output.
