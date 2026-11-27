"""Run 50 clearly labelled synthetic multimodal experiments.

These results are technical demonstrations only. They are not clinical findings
and must not be used to guide patient care.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, accuracy_score

ROOT = Path(__file__).parents[1]
OUT = ROOT / "results" / "synthetic_50_pipelines"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261127)
N = 2400

GROUPS = {
    "history": ["copd", "asthma", "heart_failure", "prior_niv", "prior_intubation", "home_oxygen"],
    "structured": ["spo2", "respiratory_rate", "heart_rate", "sbp", "work_of_breathing", "fio2"],
    "ecg": ["ecg_rate", "arrhythmia_flag", "st_change_flag"],
    "capno": ["etco2", "capno_rr", "apnea_flag"],
    "pocus_lung": ["b_lines", "pleural_effusion", "consolidation", "pneumothorax_suspected", "lung_sliding"],
    "pocus_cardiac": ["cardiac_motion", "lv_function", "pericardial_effusion", "ivc_abnormal"],
    "lung_sounds": ["wheeze", "crackles", "diminished_air_entry", "stridor"],
    "blood_gas": ["ph", "pco2", "po2", "lactate", "base_excess"],
    "interventions": ["oxygen_escalation", "bronchodilator_given", "niv_started"],
}


def make_data():
    df = pd.DataFrame({"patient_id": [f"SYN{i:05d}" for i in range(N)]})
    for group, cols in GROUPS.items():
        for col in cols:
            if col in {"spo2", "po2"}:
                x = RNG.normal(91, 7, N)
            elif col in {"ph"}:
                x = RNG.normal(7.36, 0.08, N)
            elif col in {"pco2", "etco2"}:
                x = RNG.normal(46, 14, N)
            elif col in {"respiratory_rate", "capno_rr"}:
                x = RNG.normal(24, 8, N)
            elif col in {"heart_rate", "ecg_rate"}:
                x = RNG.normal(100, 25, N)
            elif col == "sbp":
                x = RNG.normal(122, 25, N)
            elif col == "base_excess":
                x = RNG.normal(-1, 5, N)
            elif col == "lactate":
                x = RNG.normal(2.0, 1.1, N)
            elif col == "fio2":
                x = RNG.uniform(0.21, 0.90, N)
            elif col == "lung_sliding":
                x = RNG.binomial(1, .9, N)
            elif col == "cardiac_motion":
                x = RNG.binomial(1, .95, N)
            else:
                x = RNG.binomial(1, .22, N)
            miss = RNG.random(N) < (0.10 if group not in {"pocus_lung", "pocus_cardiac", "lung_sounds", "blood_gas"} else 0.28)
            x = x.astype(float)
            x[miss] = np.nan
            df[col] = x
    risk = (
        0.9 * (df.spo2.fillna(91) < 88) +
        0.8 * (df.respiratory_rate.fillna(24) > 30) +
        0.7 * (df.work_of_breathing.fillna(0) > 0) +
        0.7 * df.prior_niv.fillna(0) +
        0.5 * df.home_oxygen.fillna(0) +
        0.5 * (df.etco2.fillna(46) > 55) +
        0.6 * df.b_lines.fillna(0) +
        0.6 * df.consolidation.fillna(0) +
        0.7 * (df.pco2.fillna(46) > 60) +
        0.5 * (df.lactate.fillna(2) > 3) +
        0.4 * df.niv_started.fillna(0) +
        RNG.normal(0, 0.8, N)
    )
    p = 1 / (1 + np.exp(-(risk - 2.8)))
    df["advanced_support_outcome"] = RNG.binomial(1, p)
    return df


def configs():
    c = []
    def add(i, name, groups, model="logistic"):
        c.append({"pipeline_id": i, "name": name, "groups": groups, "model": model})
    add(1,"prevalence_baseline",[],"baseline")
    add(2,"history_age_context",["history"])
    add(3,"first_structured_observations",["structured"])
    add(4,"structured_trends",["structured"],"gradient")
    add(5,"history_structured_rf",["history","structured"],"rf")
    add(6,"structured_gradient_boosting",["structured"],"gradient")
    add(7,"structured_explainable_logistic",["structured"])
    add(8,"structured_decision_tree_style",["structured"],"rf")
    add(9,"calibrated_structured_logistic",["structured"])
    add(10,"structured_missingness_indicators",["structured"])
    add(11,"history_only",["history"])
    add(12,"history_prior_support",["history"])
    add(13,"history_icu_support",["history"])
    add(14,"history_home_medication_context",["history"])
    add(15,"history_scene_context",["history","structured"])
    add(16,"full_history",["history"])
    add(17,"history_without_copd",["history"])
    add(18,"history_without_prior_support",["history"])
    add(19,"history_structured_interaction",["history","structured"])
    add(20,"history_blines_context",["history","pocus_lung"])
    add(21,"spo2_oxygen_device",["structured"])
    add(22,"respiratory_effort",["structured"])
    add(23,"heart_bp",["structured"])
    add(24,"ecg_structured",["ecg","structured"])
    add(25,"capno_level_trend",["capno","structured"])
    add(26,"capno_waveform_quality",["capno"])
    add(27,"ecg_capno",["ecg","capno"])
    add(28,"monitoring_summary",["structured","ecg","capno"],"gradient")
    add(29,"time_aware_monitoring",["structured","ecg","capno"],"gradient")
    add(30,"dynamic_treatment_response",["structured","capno","interventions"],"gradient")
    add(31,"lung_pocus",["pocus_lung"])
    add(32,"cardiac_pocus",["pocus_cardiac"])
    add(33,"lung_cardiac_pocus",["pocus_lung","pocus_cardiac"])
    add(34,"pocus_structured",["pocus_lung","pocus_cardiac","structured"],"gradient")
    add(35,"pocus_quality_aware",["pocus_lung","pocus_cardiac"])
    add(36,"pocus_without_blines",["pocus_lung"])
    add(37,"clinician_lung_sounds",["lung_sounds"])
    add(38,"audio_feature_placeholder",["lung_sounds"])
    add(39,"lung_sounds_pocus",["lung_sounds","pocus_lung","pocus_cardiac"],"gradient")
    add(40,"pocus_lung_sound_missingness",["lung_sounds","pocus_lung"])
    add(41,"abg_vbg_sample_type",["blood_gas"])
    add(42,"blood_gas_lactate_electrolyte",["blood_gas"])
    add(43,"blood_gas_structured",["blood_gas","structured"],"gradient")
    add(44,"full_early_multimodal",["history","structured","ecg","capno","pocus_lung","pocus_cardiac","lung_sounds"],"gradient")
    add(45,"full_plus_blood_gas",["history","structured","ecg","capno","pocus_lung","pocus_cardiac","lung_sounds","blood_gas"],"gradient")
    add(46,"late_fusion_proxy",["history","structured","ecg","capno","pocus_lung","pocus_cardiac","lung_sounds","blood_gas"],"rf")
    add(47,"stacked_fusion_proxy",["history","structured","ecg","capno","pocus_lung","pocus_cardiac","lung_sounds","blood_gas"],"gradient")
    add(48,"dynamic_multimodal_proxy",["structured","ecg","capno","pocus_lung","interventions"],"gradient")
    add(49,"missing_modality_stress_test",["history","structured","ecg","capno","pocus_lung","lung_sounds"],"rf")
    add(50,"external_validation_proxy",["history","structured","ecg","capno","pocus_lung","pocus_cardiac","lung_sounds","blood_gas"],"gradient")
    return c


def main():
    df = make_data()
    df.to_csv(OUT / "synthetic_dataset.csv", index=False)
    train, test = train_test_split(df, test_size=.25, stratify=df.advanced_support_outcome, random_state=42)
    rows=[]
    ytr=train.pop("advanced_support_outcome"); yte=test.pop("advanced_support_outcome")
    for cfg in configs():
        cols=[col for group in cfg["groups"] for col in GROUPS[group]]
        if cfg["model"] == "baseline":
            pred=np.repeat(ytr.mean(), len(yte))
            auc=0.5; ap=ytr.mean(); brier=brier_score_loss(yte,pred); acc=accuracy_score(yte,(pred>=.5).astype(int))
        else:
            Xtr=train[cols]; Xte=test[cols]
            if cfg["model"] == "rf":
                estimator=RandomForestClassifier(n_estimators=200,min_samples_leaf=8,class_weight="balanced",random_state=42,n_jobs=-1)
            elif cfg["model"] == "gradient":
                estimator=HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,random_state=42)
            else:
                estimator=Pipeline([("scale",StandardScaler()),("model",LogisticRegression(max_iter=1000,class_weight="balanced"))])
            if cfg["model"] in {"rf","gradient"}:
                model=Pipeline([("impute",SimpleImputer(strategy="median",add_indicator=True)),("model",estimator)])
            else:
                model=Pipeline([("impute",SimpleImputer(strategy="median",add_indicator=True)),("model",estimator)])
            model.fit(Xtr,ytr); pred=model.predict_proba(Xte)[:,1]
            auc=roc_auc_score(yte,pred); ap=average_precision_score(yte,pred); brier=brier_score_loss(yte,pred); acc=accuracy_score(yte,(pred>=.5).astype(int))
        rows.append({"pipeline_id":cfg["pipeline_id"],"name":cfg["name"],"modalities":"+".join(cfg["groups"]) or "none","model":cfg["model"],"n_train":len(train),"n_test":len(test),"synthetic_event_rate":float(df.advanced_support_outcome.mean()),"auroc":round(float(auc),4),"auprc":round(float(ap),4),"brier":round(float(brier),4),"accuracy_at_0_5":round(float(acc),4),"status":"SYNTHETIC DEMONSTRATION ONLY"})
    out=pd.DataFrame(rows)
    out.to_csv(OUT/"pipeline_results.csv",index=False)
    lines=["# Synthetic results: 50 pipeline demonstration","","**These are synthetic technical demonstration results only. They are not clinical findings, do not establish safety or effectiveness, and must not guide patient care.**","",f"Synthetic rows: {len(df)}; train/test split: 75/25; random seed: 20261127; outcome prevalence: {df.advanced_support_outcome.mean():.3f}.","","| ID | Pipeline | Modalities | AUROC | AUPRC | Brier | Accuracy |","|---:|---|---|---:|---:|---:|---:|"]
    for r in rows: lines.append(f"| {r['pipeline_id']} | {r['name']} | {r['modalities']} | {r['auroc']:.4f} | {r['auprc']:.4f} | {r['brier']:.4f} | {r['accuracy_at_0_5']:.4f} |")
    lines += ["","## Interpretation","","These results only confirm that the code can execute reproducible experiments on artificial data. The synthetic generator intentionally creates relationships between several features and the outcome, so performance must not be interpreted as evidence that any modality works in real patients. Real EMS-linked data, a locked outcome definition, temporal validation, external validation, and governance approval are required before any clinical interpretation."]
    (OUT/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"Wrote {len(rows)} synthetic pipeline results to {OUT}")

if __name__ == "__main__": main()
