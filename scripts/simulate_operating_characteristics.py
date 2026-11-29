"""How often does the primary comparison (M3 vs M2) claim an improvement?

Negative control: ECG and capnography are pure noise, so the true improvement is zero.
The share of replications that still report a positive improvement is the false-positive rate.
Positive scenario: the generator's planted signal, which gives an estimate of power by sample size.

Two confidence-interval rules are compared:
  A  optimism-corrected difference with the bootstrap spread of refitted models
     evaluated on the original sample (what run_protocol_models.py used first)
  B  bootstrap over patients of the difference in cross-validated predictions

All replications use the fast model (ridge logistic, no tuning). The numbers are about the
pipeline on synthetic data, not about real patients.
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import run_protocol_models as rpm  # noqa: E402
from src.synth_cohort import OUTCOME, at_risk_cohort, feature_columns, make_cohort  # noqa: E402


def one_rep(args):
    n, seed, null, B = args
    rpm.FAST = True
    raw = make_cohort(n=n, seed=seed, null_ecg_capno=null)
    d = at_risk_cohort(raw, 10)
    y = d[OUTCOME].astype(int)
    res = rpm.bootstrap_models(d, y, ["M2", "M3"], B, seed=seed + 1)
    dA, ciA = rpm.delta(res, "M2", "M3")
    p2 = rpm.cv_predict(d[feature_columns("M2")], y)
    p3 = rpm.cv_predict(d[feature_columns("M3")], y)
    dB, ciB = rpm.cv_delta_ci(y, p2, p3, B=300, seed=seed + 2)
    return {"events": int(y.sum()), "delta_A": dA, "reject_A": ciA[0] > 0,
            "width_A": ciA[1] - ciA[0], "delta_B": dB, "reject_B": ciB[0] > 0,
            "width_B": ciB[1] - ciB[0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=60)
    ap.add_argument("--B", type=int, default=25)
    ap.add_argument("--sizes", type=int, nargs="+", default=[1500, 3000])
    ap.add_argument("--scenarios", choices=["both", "null", "planted"], default="both")
    ap.add_argument("--tag", default="operating_characteristics")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--out", default=str(ROOT / "results" / "protocol_synthetic"))
    a = ap.parse_args()
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        scen = {"both": (True, False), "null": (True,), "planted": (False,)}[a.scenarios]
        for null in scen:
            for n in a.sizes:
                jobs = [(n, 1000 + r, null, a.B) for r in range(a.reps)]
                out = list(ex.map(one_rep, jobs))
                df = pd.DataFrame(out)
                rows.append({"scenario": "null (no true improvement)" if null else "planted signal",
                             "n_generated": n, "reps": a.reps,
                             "mean_events": round(df.events.mean(), 1),
                             "mean_delta_A": round(df.delta_A.mean(), 4),
                             "sd_delta_A_across_reps": round(df.delta_A.std(), 4),
                             "mean_ci_width_A": round(df.width_A.mean(), 4),
                             "claim_rate_rule_A": round(df.reject_A.mean(), 3),
                             "mean_delta_B": round(df.delta_B.mean(), 4),
                             "sd_delta_B_across_reps": round(df.delta_B.std(), 4),
                             "mean_ci_width_B": round(df.width_B.mean(), 4),
                             "claim_rate_rule_B": round(df.reject_B.mean(), 3)})
                print(rows[-1], flush=True)
    res = pd.DataFrame(rows)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    res.to_csv(Path(a.out) / f"{a.tag}.csv", index=False)
    print(res.to_string(index=False))


if __name__ == "__main__":
    main()
