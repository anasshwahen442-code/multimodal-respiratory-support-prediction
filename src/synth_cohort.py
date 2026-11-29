"""Synthetic ambulance cohort for testing the pipeline. NOT clinical data.

Design (all relationships below are planted by this generator):
- A latent overall severity z and a latent hypercapnia state h drive the outcome.
  Neither is observed directly. Observations measure them with noise.
- Structured observations mostly reflect z. Capnography and blood gas mostly
  reflect h, so they can carry information the structured data do not.
- Each modality has a time at which its result becomes available. At prediction
  time T, anything not yet available is set to missing.
- POCUS, capnography, ECG, lung sounds and blood gas are performed selectively,
  more often in sicker patients (missing not at random).
- The outcome happens after T. A deliberately leaking column is included so the
  leakage validator can be tested. It must never be used as a predictor.
"""
import numpy as np
import pandas as pd

OUTCOME = "advanced_support_after_T"
LEAK_COLUMN = "leak_niv_after_T"

GROUPS = {
    "structured": ["age", "male", "spo2", "on_oxygen", "rr", "hr", "sbp", "temp",
                   "altered_avpu", "work_of_breathing", "accessory_muscle"],
    "history": ["copd", "asthma", "heart_failure", "prior_niv", "home_oxygen",
                "smoker", "prior_icu"],
    "interventions": ["oxygen_before_T", "bronchodilator_before_T", "steroid_before_T"],
    "ecg": ["ecg_rate", "arrhythmia", "st_change"],
    "capno": ["etco2", "capno_obstructive"],
    "pocus": ["b_lines", "lung_sliding_absent", "pleural_effusion", "consolidation",
              "lv_reduced", "ivc_plethoric"],
    "lung_sounds": ["wheeze", "crackles", "diminished_air_entry", "silent_chest"],
    "blood_gas": ["ph", "pco2", "lactate", "hco3"],
}

# Models follow docs/statistical_analysis_plan.md. M3 to M5 each add one
# modality group on top of M2 (they are not cumulative).
MODEL_GROUPS = {
    "M1": ["structured"],
    "M2": ["structured", "history", "interventions"],
    "M3": ["structured", "history", "interventions", "ecg", "capno"],
    "M4": ["structured", "history", "interventions", "pocus"],
    "M5": ["structured", "history", "interventions", "lung_sounds"],
    "M6": ["structured", "history", "interventions", "ecg", "capno", "pocus",
           "lung_sounds", "blood_gas"],
}

MODEL_DESCRIPTION = {
    "M0": "NEWS2 score (reference)",
    "M0b": "NEWS2 with SpO2 Scale 2 for COPD patients (reference)",
    "M1": "Structured observations only",
    "M2": "Structured + history + interventions before T (routine baseline)",
    "M3": "M2 + ECG + capnography (primary comparison)",
    "M4": "M2 + POCUS",
    "M5": "M2 + lung sounds",
    "M6": "M2 + all modalities incl. point-of-care blood gas",
}

# Which time column controls availability of each modality
MODALITY_TIME = {
    "ecg": "ecg_time_min",
    "capno": "capno_time_min",
    "pocus": "pocus_time_min",
    "lung_sounds": "lung_time_min",
    "blood_gas": "bg_time_min",
}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def feature_columns(model):
    return [c for g in MODEL_GROUPS[model] for c in GROUPS[g]]


def make_cohort(n=3000, seed=20261128, null_ecg_capno=False, device_shift=0.0):
    """null_ecg_capno=True makes ECG and capnography pure noise (negative control).
    device_shift adds a constant to EtCO2 at site 4 (a miscalibrated device)."""
    rng = np.random.default_rng(seed)
    b = lambda p: rng.binomial(1, p)

    site = rng.integers(1, 5, n)
    site_shift = np.array([0.0, 0.15, -0.15, 0.30])[site - 1]
    age = np.clip(rng.normal(66, 15, n), 18, 100)
    male = b(0.52)
    z = rng.normal(0, 1, n) + site_shift          # latent overall severity

    # History
    copd = b(sigmoid(-1.6 + 0.035 * (age - 65)))
    asthma = b(0.10)
    hf = b(sigmoid(-2.1 + 0.03 * (age - 65)))
    smoker = b(sigmoid(-0.8 + 1.0 * copd))
    prior_niv = b(sigmoid(-3.2 + 1.6 * copd + 0.5 * hf))
    home_oxygen = b(sigmoid(-3.6 + 1.8 * copd))
    prior_icu = b(sigmoid(-3.0 + 0.8 * copd + 0.5 * prior_niv))

    # Latent hypercapnia state
    h = 0.55 * z + 0.9 * copd + 0.4 * home_oxygen + rng.normal(0, 0.8, n)

    # Structured observations at first assessment (T0)
    spo2 = np.clip(95 - 2.4 * z - 1.2 * copd - 0.8 * hf + rng.normal(0, 2.5, n), 60, 100)
    rr = np.clip(20 + 4.0 * z + 1.0 * asthma + rng.normal(0, 3.5, n), 8, 50)
    hr = np.clip(88 + 8 * z + 4 * hf + rng.normal(0, 12, n), 40, 180)
    sbp = np.clip(130 - 5 * z + rng.normal(0, 18, n), 60, 230)
    temp = rng.normal(36.9 + 0.1 * z, 0.6, n)
    altered = b(sigmoid(-2.8 + 0.9 * z + 0.7 * h))
    wob = np.clip(np.round(1.0 + 0.8 * z + rng.normal(0, 0.8, n)), 0, 3)
    accessory = b(sigmoid(-0.9 + 1.0 * z))
    on_oxygen = b(sigmoid(-0.8 + 0.9 * z + 1.2 * home_oxygen))

    # Interventions given before T
    oxy_before = b(sigmoid(-0.3 + 0.8 * z))
    bronch_before = b(sigmoid(-1.2 + 0.4 * z + 1.0 * copd + 0.8 * asthma))
    steroid_before = b(sigmoid(-2.0 + 0.3 * z + 0.9 * copd + 0.9 * asthma))
    niv_before = b(sigmoid(-4.2 + 0.9 * z + 0.6 * h))   # exclusion criterion

    # ECG (weakly informative)
    ecg_rate = hr + rng.normal(0, 5, n)
    arrhythmia = b(sigmoid(-3.0 + 0.04 * (age - 65) + 0.8 * hf))
    st_change = b(sigmoid(-3.2 + 0.5 * hf + 0.1 * z))

    # Capnography (reflects h)
    etco2 = np.clip(38 + 5.5 * h + rng.normal(0, 5, n), 15, 90)
    capno_obstructive = b(sigmoid(-1.5 + 0.9 * asthma + 0.9 * copd + 0.2 * z))

    if null_ecg_capno:   # negative control: no information about the outcome at all
        ecg_rate = np.clip(rng.normal(100, 25, n), 40, 180)
        arrhythmia = b(0.10)
        st_change = b(0.10)
        etco2 = np.clip(rng.normal(44, 8, n), 15, 90)
        capno_obstructive = b(0.30)
    etco2 = np.clip(etco2 + device_shift * (site == 4), 15, 90)

    # POCUS (weakly informative)
    b_lines = b(sigmoid(-2.0 + 0.9 * hf + 0.3 * z))
    sliding_absent = b(0.03)
    effusion = b(sigmoid(-3.0 + 0.8 * hf))
    consolidation = b(sigmoid(-2.5 + 0.3 * z))
    lv_reduced = b(sigmoid(-2.5 + 1.5 * hf))
    ivc = b(sigmoid(-2.0 + 1.0 * hf))

    # Lung sounds (weakly informative)
    wheeze = b(sigmoid(-1.8 + 1.2 * asthma + 0.9 * copd))
    crackles = b(sigmoid(-2.0 + 1.2 * hf + 0.3 * z))
    diminished = b(sigmoid(-2.0 + 0.5 * z + 0.5 * copd))
    silent = b(sigmoid(-4.0 + 0.9 * z + 0.5 * asthma))

    # Point-of-care blood gas (reflects h)
    pco2 = np.clip(42 + 9 * h + rng.normal(0, 5, n), 20, 120)
    ph = 7.40 - 0.0075 * (pco2 - 42) + rng.normal(0, 0.03, n)
    lactate = np.exp(rng.normal(0.4 + 0.2 * z, 0.4, n))
    hco3 = 24 + 0.25 * (pco2 - 42) + rng.normal(0, 2.5, n)

    # Result times (minutes after T0)
    times = {
        "ecg_time_min": 2 + rng.exponential(3, n),
        "capno_time_min": 3 + rng.exponential(4, n),
        "pocus_time_min": 8 + rng.exponential(6, n),
        "lung_time_min": 2 + rng.exponential(2, n),
        "bg_time_min": 10 + rng.exponential(8, n),
    }

    # Selective performance (more often in sicker patients)
    performed = {
        "ecg": b(sigmoid(2.0 + 0.2 * z)),
        "capno": b(sigmoid(0.9 + 0.4 * z)),
        "pocus": b(sigmoid(-1.8 + 0.9 * z)),
        "lung_sounds": b(sigmoid(1.2 + 0.3 * z)),
        "blood_gas": b(sigmoid(-1.6 + 0.9 * z)),
    }

    # Outcome after T (what the model must predict)
    lin = (-2.6 + 0.95 * z + 0.70 * h + 0.35 * copd + 0.35 * prior_niv
           + 0.25 * (age - 65) / 15)
    outcome = b(sigmoid(lin))
    leak = np.where(outcome == 1, b(0.97), b(0.01))

    df = pd.DataFrame({
        "episode_id": [f"SYN{i:05d}" for i in range(n)], "site_id": site,
        "age": age, "male": male, "spo2": spo2, "on_oxygen": on_oxygen, "rr": rr,
        "hr": hr, "sbp": sbp, "temp": temp, "altered_avpu": altered,
        "work_of_breathing": wob, "accessory_muscle": accessory,
        "copd": copd, "asthma": asthma, "heart_failure": hf, "prior_niv": prior_niv,
        "home_oxygen": home_oxygen, "smoker": smoker, "prior_icu": prior_icu,
        "oxygen_before_T": oxy_before, "bronchodilator_before_T": bronch_before,
        "steroid_before_T": steroid_before, "niv_before_T": niv_before,
        "ecg_rate": ecg_rate, "arrhythmia": arrhythmia, "st_change": st_change,
        "etco2": etco2, "capno_obstructive": capno_obstructive,
        "b_lines": b_lines, "lung_sliding_absent": sliding_absent,
        "pleural_effusion": effusion, "consolidation": consolidation,
        "lv_reduced": lv_reduced, "ivc_plethoric": ivc,
        "wheeze": wheeze, "crackles": crackles, "diminished_air_entry": diminished,
        "silent_chest": silent, "ph": ph, "pco2": pco2, "lactate": lactate,
        "hco3": hco3, **times, OUTCOME: outcome, LEAK_COLUMN: leak,
    })

    # Modalities that were never performed are missing, with no result time
    for group, flag in performed.items():
        notdone = flag == 0
        df.loc[notdone, GROUPS[group]] = np.nan
        df.loc[notdone, MODALITY_TIME[group]] = np.nan
    return df


def available_at(df, T):
    """Return a copy in which every result not available by T minutes is missing."""
    out = df.copy()
    for group, tcol in MODALITY_TIME.items():
        late = out[tcol].isna() | (out[tcol] > T)
        out.loc[late, GROUPS[group]] = np.nan
    return out


def at_risk_cohort(df, T):
    """Apply the SAP exclusion (already on NIV before T) and the availability mask."""
    d = df[df["niv_before_T"] == 0]
    return available_at(d, T).reset_index(drop=True)


def news2_score(df, scale2=None):
    """NEWS2. SpO2 Scale 1 for everyone, or Scale 2 where the boolean array `scale2`
    is True (patients with a documented 88-92% target, e.g. hypercapnic COPD).
    Structured inputs are never missing in this generator."""
    rr, sp, sbp, hr, t = df["rr"], df["spo2"], df["sbp"], df["hr"], df["temp"]
    on_o2 = (df["on_oxygen"] == 1).to_numpy()
    s = np.zeros(len(df))
    s += np.select([rr <= 8, rr <= 11, rr <= 20, rr <= 24], [3, 1, 0, 2], 3)
    spo2_s1 = np.select([sp <= 91, sp <= 93, sp <= 95], [3, 2, 1], 0)
    if scale2 is None:
        s += spo2_s1
    else:
        spo2_s2 = np.select([sp <= 83, sp <= 85, sp <= 87, sp <= 92,
                             (sp <= 94) & on_o2, (sp <= 96) & on_o2, on_o2],
                            [3, 2, 1, 0, 1, 2, 3], 0)
        s += np.where(np.asarray(scale2), spo2_s2, spo2_s1)
    s += 2 * on_o2
    s += np.select([sbp <= 90, sbp <= 100, sbp <= 110, sbp <= 219], [3, 2, 1, 0], 3)
    s += np.select([hr <= 40, hr <= 50, hr <= 90, hr <= 110, hr <= 130], [3, 1, 0, 1, 2], 3)
    s += 3 * (df["altered_avpu"] == 1)
    s += np.select([t <= 35.0, t <= 36.0, t <= 38.0, t <= 39.0], [3, 1, 0, 1], 2)
    return s
