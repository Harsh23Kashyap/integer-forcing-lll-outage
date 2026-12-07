"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


RECEIVERS = [
    ("ml", "Joint ML", "Decodes both streams jointly; the upper reference."),
    ("if_exact", "Integer-forcing, exact", "Integer matrix from the exact successive minima (the control)."),
    ("if_lll", "Integer-forcing, LLL", "Integer matrix from LLL lattice reduction, the fast search."),
    ("vblast2", "V-BLAST II", "Successive cancellation in the best greedy order."),
    ("mmse", "Linear MMSE", "One linear filter per stream, no integer step."),
]


def bench_rows(claims):
    """Receiver rows at 20 dB from the validated summary; each value must equal the C5 display value."""
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    rates = summary["secondary"]["20"]["outage_rate_1pct"]
    shown = next(c for c in claims if c["id"] == "C5")["display_values"][3:]
    rows = []
    for (key, name, how), value in zip(RECEIVERS, shown):
        assert f"{rates[key]:.2f}" == value, f"{key}: {rates[key]:.2f} != claim value {value}"
        rows.append({"key": key, "name": name, "how": how, "rate": value, "claim": "C5",
                     "evidence": "results/extension-summary.json#/secondary/20/outage_rate_1pct/" + key})
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["bench"] = bench_rows(claims)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
