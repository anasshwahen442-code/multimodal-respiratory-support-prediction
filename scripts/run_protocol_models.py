"""Run the SAP model set (M0 to M6) on SYNTHETIC data.

Outputs go to results/protocol_synthetic/. Nothing here is a clinical finding:
the synthetic generator plants the relationships (see src/synth_cohort.py).
What this script demonstrates is the workflow: timing-table leakage check,
bootstrap optimism correction, calibration, decision curves, sensitivity to T,
and a planted-leakage demonstration.

Simplifications versus the SAP (stated so nobody over-reads the output):
- Median imputation with missingness indicators, not multiple imputation.
- Confidence intervals are the percentile spread of a patient-level bootstrap of
  cross-validated predictions, centred on the optimism-corrected estimate. This rule
  was chosen after a simulation showed that the spread of refitted bootstrap models
  alone gave intervals only a fifth to a half of the true width when the effect is real.
- Calibration and decision curves use 5-fold cross-validated predictions.
"""
import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.synth_cohort import (LEAK_COLUMN, MODEL_DESCRIPTION, OUTCOME, at_risk_cohort,  # noqa: E402
                              feature_columns, make_cohort, news2_score)
from src.timing_validator import LeakageError, validate_features  # noqa: E402

warnings.filterwarnings("ignore")
MODELS = ["M1", "M2", "M3", "M4", "M5", "M6"]
FAST = False   # simulations switch this on: plain ridge logistic, no tuning


def make_model():
    if FAST:
        return Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)),
                         ("sc", StandardScaler()), ("lr", LogisticRegression(C=0.1, max_iter=500))])
    return Pipeline([
        ("imp", SimpleImputer(strategy="median", add_indicator=True)),
        ("sc", StandardScaler()),
        ("lr", LogisticRegressionCV(Cs=[0.01, 0.1, 1.0, 10.0], cv=3,
                                    scoring="neg_log_loss", max_iter=2000)),
    ])


def md_table(df):
    """Markdown table without the optional 'tabulate' dependency."""
    head = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "|".join("---" for _ in df.columns) + "|"
    body = ["| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v)
                              for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, sep] + body)


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def calibration(y, p):
    lp = logit(p)
    slope = LogisticRegression(C=1e6, max_iter=1000).fit(lp.reshape(-1, 1), y).coef_[0, 0]
    f = lambda a: np.sum(y - 1 / (1 + np.exp(-(a + lp))))
    citl = brentq(f, -10, 10)
    return slope, citl


def cv_predict(X, y, seed=1):
    cv = StratifiedKFold(5, shuffle=True, random_state=seed)
    return cross_val_predict(make_model(), X, y, cv=cv, method="predict_proba")[:, 1]


def bootstrap_models(d, y, models, B, seed):
    """Harrell optimism correction. The same bootstrap draws are used for every model."""
    cols = {m: feature_columns(m) for m in models}
    for m in models:
        validate_features(cols[m])          # leakage check before any fitting
    X = {m: d[cols[m]] for m in models}
    n = len(d)
    rng = np.random.default_rng(seed)
    app = {m: roc_auc_score(y, make_model().fit(X[m], y).predict_proba(X[m])[:, 1])
           for m in models}
    opt = {m: [] for m in models}
    test = {m: [] for m in models}
    for _ in range(B):
        idx = rng.integers(0, n, n)
        yb = y.iloc[idx]
        if yb.nunique() < 2:
            continue
        for m in models:
            mod = make_model().fit(X[m].iloc[idx], yb)
            a = roc_auc_score(yb, mod.predict_proba(X[m].iloc[idx])[:, 1])
            t = roc_auc_score(y, mod.predict_proba(X[m])[:, 1])
            opt[m].append(a - t)
            test[m].append(t)
    out = {}
    for m in models:
        o = float(np.mean(opt[m]))
        out[m] = {"apparent": app[m], "optimism": o, "corrected": app[m] - o,
                  "ci": o_ci(app[m] - o, test[m]), "test": np.array(test[m]),
                  "opt": np.array(opt[m])}
    return out


def o_ci(centre, draws):
    """Percentile interval of the bootstrap spread, centred on the corrected estimate."""
    draws = np.asarray(draws)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return np.array([centre + lo - draws.mean(), centre + hi - draws.mean()])


def delta(res, a, b):
    """Optimism-corrected difference in C-statistic, model b minus model a."""
    d = (res[b]["apparent"] - res[a]["apparent"]) - (res[b]["optimism"] - res[a]["optimism"])
    ci = o_ci(d, res[b]["test"] - res[a]["test"])
    return d, ci


def cv_delta_ci(y, p_a, p_b, B=1000, seed=0):
    """Bootstrap CI for the C-statistic difference (b minus a) from fixed cross-validated
    predictions. Resamples patients, so it reflects sampling variability of the data."""
    r = np.random.default_rng(seed)
    ya = np.asarray(y)
    d0 = roc_auc_score(ya, p_b) - roc_auc_score(ya, p_a)
    draws = []
    for _ in range(B):
        i = r.integers(0, len(ya), len(ya))
        if ya[i].min() == ya[i].max():
            continue
        draws.append(roc_auc_score(ya[i], p_b[i]) - roc_auc_score(ya[i], p_a[i]))
    return d0, np.percentile(draws, [2.5, 97.5])


def patient_boot(ya, preds, B=1000, seed=0):
    """Paired bootstrap over patients. Returns {name: array of C-statistics}."""
    r = np.random.default_rng(seed)
    ya = np.asarray(ya)
    out = {k: [] for k in preds}
    for _ in range(B):
        i = r.integers(0, len(ya), len(ya))
        if ya[i].min() == ya[i].max():
            continue
        for k, p in preds.items():
            out[k].append(roc_auc_score(ya[i], np.asarray(p)[i]))
    return {k: np.array(v) for k, v in out.items()}


def net_benefit(y, p, thresholds):
    n = len(y)
    rows = []
    for t in thresholds:
        treat = p >= t
        tp = np.sum(treat & (y == 1))
        fp = np.sum(treat & (y == 0))
        rows.append(tp / n - fp / n * t / (1 - t))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--B", type=int, default=200, help="bootstrap resamples (SAP: 500)")
    ap.add_argument("--B-sens", type=int, default=60)
    ap.add_argument("--T", type=int, default=10)
    ap.add_argument("--device-shift", type=float, default=0.0,
                    help="EtCO2 offset (mmHg) at site 4, to test calibration drift")
    ap.add_argument("--out", default=str(ROOT / "results" / "protocol_synthetic"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = make_cohort(n=args.n, device_shift=args.device_shift)
    d = at_risk_cohort(raw, args.T)
    y = d[OUTCOME].astype(int)
    d["news2"] = news2_score(d)
    n_ev = int(y.sum())

    # ---- Main analysis
    res = bootstrap_models(d, y, MODELS, args.B, seed=11)
    news_c = roc_auc_score(y, d["news2"])
    news2b = news2_score(d, scale2=(d["copd"] == 1).to_numpy())
    news2b_c = roc_auc_score(y, news2b)
    cvp = {m: cv_predict(d[feature_columns(m)], y) for m in MODELS}
    # Confidence intervals: patient-level bootstrap of cross-validated predictions.
    # The simulation (scripts/simulate_operating_characteristics.py) showed that the
    # spread of refitted bootstrap models alone is too narrow when the effect is real.
    draws = patient_boot(y.values, {**cvp, "M0": d["news2"].values, "M0b": news2b},
                         B=1000, seed=7)
    news_ci = o_ci(news_c, draws["M0"])
    news2b_ci = o_ci(news2b_c, draws["M0b"])

    rows = [{"model": "M0", "description": MODEL_DESCRIPTION["M0"], "n": len(d), "events": n_ev,
             "c_corrected": news_c, "ci_low": news_ci[0], "ci_high": news_ci[1],
             "optimism": 0.0, "brier_cv": np.nan, "cal_slope_cv": np.nan, "citl_cv": np.nan}]
    rows.append({"model": "M0b", "description": MODEL_DESCRIPTION["M0b"], "n": len(d),
                 "events": n_ev, "c_corrected": news2b_c, "ci_low": news2b_ci[0],
                 "ci_high": news2b_ci[1], "optimism": 0.0, "brier_cv": np.nan,
                 "cal_slope_cv": np.nan, "citl_cv": np.nan})
    for m in MODELS:
        p = cvp[m]
        slope, citl = calibration(y.values, p)
        rows.append({"model": m, "description": MODEL_DESCRIPTION[m], "n": len(d), "events": n_ev,
                     "c_corrected": res[m]["corrected"],
                     "ci_low": o_ci(res[m]["corrected"], draws[m])[0],
                     "ci_high": o_ci(res[m]["corrected"], draws[m])[1],
                     "optimism": res[m]["optimism"],
                     "brier_cv": brier_score_loss(y, p), "cal_slope_cv": slope, "citl_cv": citl})
    table = pd.DataFrame(rows).round(4)
    table.to_csv(out / "model_results.csv", index=False)

    comps = []
    for a, b in [("M2", "M3"), ("M2", "M4"), ("M2", "M5"), ("M2", "M6"), ("M1", "M2")]:
        dd, _ = delta(res, a, b)
        ci = o_ci(dd, draws[b] - draws[a])
        comps.append({"comparison": f"{b} minus {a}", "delta_c_corrected": round(dd, 4),
                      "ci_low": round(ci[0], 4), "ci_high": round(ci[1], 4)})
    comps = pd.DataFrame(comps)
    comps.to_csv(out / "comparisons.csv", index=False)

    # ---- Internal-external validation: leave one site out (M2 and M3)
    sv = []
    for m in ["M2", "M3"]:
        cols = feature_columns(m)
        for site in sorted(d["site_id"].unique()):
            tr, te = d[d["site_id"] != site], d[d["site_id"] == site]
            p_te = make_model().fit(tr[cols], tr[OUTCOME]).predict_proba(te[cols])[:, 1]
            slope, citl = calibration(te[OUTCOME].values, p_te)
            sv.append({"model": m, "held_out_site": int(site), "n": len(te),
                       "events": int(te[OUTCOME].sum()),
                       "c": round(roc_auc_score(te[OUTCOME], p_te), 4),
                       "cal_slope": round(slope, 3), "citl": round(citl, 3)})
    sv = pd.DataFrame(sv)
    sv.to_csv(out / "site_validation.csv", index=False)

    # ---- Decision curve (cross-validated predictions; NEWS2 recalibrated)
    ths = np.round(np.arange(0.05, 0.4001, 0.025), 3)
    p_news = cv_predict(d[["news2"]], y)
    dca = pd.DataFrame({"threshold": ths,
                        "treat_all": net_benefit(y.values, np.ones(len(y)), ths),
                        "treat_none": 0.0,
                        "NEWS2_recalibrated": net_benefit(y.values, p_news, ths),
                        "M2": net_benefit(y.values, cvp["M2"], ths),
                        "M3": net_benefit(y.values, cvp["M3"], ths)}).round(4)
    dca.to_csv(out / "decision_curve.csv", index=False)

    # ---- Sensitivity to the prediction time T (M2 vs M3)
    sens = []
    for T in [5, 10, 15]:
        dt = at_risk_cohort(raw, T)
        yt = dt[OUTCOME].astype(int)
        r = bootstrap_models(dt, yt, ["M2", "M3"], args.B_sens, seed=21)
        dd, _ = delta(r, "M2", "M3")
        pt = {m: cv_predict(dt[feature_columns(m)], yt) for m in ["M2", "M3"]}
        dr = patient_boot(yt.values, pt, B=500, seed=9)
        ci = o_ci(dd, dr["M3"] - dr["M2"])
        sens.append({"T_minutes": T, "events": int(yt.sum()),
                     "c_M2": round(r["M2"]["corrected"], 4), "c_M3": round(r["M3"]["corrected"], 4),
                     "delta_M3_minus_M2": round(dd, 4), "ci_low": round(ci[0], 4),
                     "ci_high": round(ci[1], 4),
                     "ecg_available_pct": round(100 * dt["ecg_rate"].notna().mean(), 1),
                     "capno_available_pct": round(100 * dt["etco2"].notna().mean(), 1)})
    pd.DataFrame(sens).to_csv(out / "sensitivity_T.csv", index=False)

    # ---- Planted leakage demonstration
    cols_leak = feature_columns("M2") + [LEAK_COLUMN]
    try:
        validate_features(cols_leak)
        verdict = "NOT REJECTED (this would be a bug)"
    except LeakageError as e:
        verdict = "REJECTED by the validator:\n" + str(e)
    X_leak = d[feature_columns("M2")].assign(**{LEAK_COLUMN: d[LEAK_COLUMN]})
    auc_clean = roc_auc_score(y, cvp["M2"])
    auc_leak = roc_auc_score(y, cv_predict(X_leak, y))
    (out / "leakage_demo.txt").write_text(
        "Planted leakage demonstration (synthetic data)\n"
        f"Feature set: M2 + {LEAK_COLUMN} (NIV started after the prediction time)\n\n"
        f"Validator verdict: {verdict}\n\n"
        f"Cross-validated C-statistic, M2 clean : {auc_clean:.3f}\n"
        f"Cross-validated C-statistic, M2 + leak: {auc_leak:.3f}\n"
        "If the validator is bypassed, the leaked model looks excellent and is useless.\n")

    # ---- README for the results folder
    md = ["# Protocol-aligned synthetic results (M0 to M6)", "",
          "**Synthetic data only. These are not clinical findings.** The generator plants the "
          "relationships: the outcome depends on a latent severity and a latent hypercapnia "
          "state; capnography and blood gas measure the hypercapnia state; POCUS and lung "
          "sounds are only weakly related to the outcome. Any added value seen below was "
          "put there by the generator. The purpose is to test the workflow, not to say "
          "what works in patients.", "",
          f"Prediction time T = {args.T} minutes after first assessment. "
          f"{len(d)} episodes at risk, {n_ev} events ({100 * n_ev / len(d):.1f}%). "
          f"Bootstrap resamples: {args.B}.", "",
          "Known simplifications: median imputation with missingness indicators (the SAP "
          "specifies multiple imputation); approximate bootstrap confidence intervals; "
          "calibration and decision curves from 5-fold cross-validated predictions.", "",
          "## Model performance", "", md_table(table), "",
          "## Comparisons (optimism-corrected change in C-statistic)", "",
          md_table(comps), "",
          "## Sensitivity to prediction time (M2 vs M3)", "",
          md_table(pd.DataFrame(sens)), "",
          "## Internal-external validation (leave one site out)", "",
          f"EtCO2 device shift at site 4: {args.device_shift} mmHg. Calibration slope far from 1 "
          "or calibration-in-the-large far from 0 at a held-out site means the model does not "
          "transport to that site without recalibration.", "", md_table(sv), "",
          "## Decision curve (net benefit)", "", md_table(dca), "",
          "## Planted leakage demonstration", "", "```", (out / "leakage_demo.txt").read_text(),
          "```", ""]
    oc_path = out / "operating_characteristics.csv"
    if oc_path.exists():
        md += ["## Operating characteristics of the primary comparison (M3 vs M2)", "",
               "Produced by scripts/simulate_operating_characteristics.py.", "",
               md_table(pd.read_csv(oc_path)), ""]
    (out / "README.md").write_text("\n".join(md), encoding="utf-8")
    print(table.to_string(index=False))
    print(comps.to_string(index=False))
    print(pd.DataFrame(sens).to_string(index=False))
    print(sv.to_string(index=False))
    print((out / "leakage_demo.txt").read_text())


if __name__ == "__main__":
    main()
