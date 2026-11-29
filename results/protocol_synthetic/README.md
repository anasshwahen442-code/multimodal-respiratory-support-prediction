# Protocol-aligned synthetic results (M0 to M6)

**Synthetic data only. These are not clinical findings.** The generator plants the relationships: the outcome depends on a latent severity and a latent hypercapnia state; capnography and blood gas measure the hypercapnia state; POCUS and lung sounds are only weakly related to the outcome. Any added value seen below was put there by the generator. The purpose is to test the workflow, not to say what works in patients.

Prediction time T = 10 minutes after first assessment. 2870 episodes at risk, 429 events (14.9%). Bootstrap resamples: 200.

Known simplifications: median imputation with missingness indicators (the SAP specifies multiple imputation); approximate bootstrap confidence intervals; calibration and decision curves from 5-fold cross-validated predictions.

## Model performance

| model | description | n | events | c_corrected | ci_low | ci_high | optimism | brier_cv | cal_slope_cv | citl_cv |
|---|---|---|---|---|---|---|---|---|---|---|
| M0 | NEWS2 score (reference) | 2870 | 429 | 0.7551 | 0.7325 | 0.778 | 0.0 |  |  |  |
| M0b | NEWS2 with SpO2 Scale 2 for COPD patients (reference) | 2870 | 429 | 0.7296 | 0.706 | 0.7544 | 0.0 |  |  |  |
| M1 | Structured observations only | 2870 | 429 | 0.7774 | 0.7556 | 0.7997 | 0.0047 | 0.1098 | 0.9771 | 0.0024 |
| M2 | Structured + history + interventions before T (routine baseline) | 2870 | 429 | 0.7861 | 0.7652 | 0.809 | 0.0085 | 0.1073 | 1.0679 | 0.0043 |
| M3 | M2 + ECG + capnography (primary comparison) | 2870 | 429 | 0.7921 | 0.7711 | 0.8127 | 0.0107 | 0.1065 | 1.0809 | 0.0032 |
| M4 | M2 + POCUS | 2870 | 429 | 0.7851 | 0.7639 | 0.8072 | 0.0101 | 0.1075 | 1.0958 | 0.0041 |
| M5 | M2 + lung sounds | 2870 | 429 | 0.7858 | 0.7652 | 0.8075 | 0.0104 | 0.107 | 1.103 | 0.0023 |
| M6 | M2 + all modalities incl. point-of-care blood gas | 2870 | 429 | 0.7906 | 0.7698 | 0.8114 | 0.0143 | 0.1072 | 1.0482 | 0.0039 |

## Comparisons (optimism-corrected change in C-statistic)

| comparison | delta_c_corrected | ci_low | ci_high |
|---|---|---|---|
| M3 minus M2 | 0.0061 | 0.0001 | 0.0124 |
| M4 minus M2 | -0.001 | -0.0036 | 0.0018 |
| M5 minus M2 | -0.0003 | -0.0044 | 0.0039 |
| M6 minus M2 | 0.0046 | -0.002 | 0.0119 |
| M2 minus M1 | 0.0086 | 0.0 | 0.0174 |

## Sensitivity to prediction time (M2 vs M3)

| T_minutes | events | c_M2 | c_M3 | delta_M3_minus_M2 | ci_low | ci_high | ecg_available_pct | capno_available_pct |
|---|---|---|---|---|---|---|---|---|
| 5 | 429 | 0.7844 | 0.7859 | 0.0016 | -0.0027 | 0.0061 | 56.2 | 26.9 |
| 10 | 429 | 0.7844 | 0.7913 | 0.0069 | 0.0005 | 0.0134 | 82.0 | 58.0 |
| 15 | 429 | 0.7844 | 0.7933 | 0.009 | 0.0025 | 0.0155 | 86.9 | 66.7 |

## Internal-external validation (leave one site out)

EtCO2 device shift at site 4: 0.0 mmHg. Calibration slope far from 1 or calibration-in-the-large far from 0 at a held-out site means the model does not transport to that site without recalibration.

| model | held_out_site | n | events | c | cal_slope | citl |
|---|---|---|---|---|---|---|
| M2 | 1 | 723 | 105 | 0.7764 | 1.042 | -0.012 |
| M2 | 2 | 695 | 96 | 0.799 | 1.374 | -0.149 |
| M2 | 3 | 731 | 102 | 0.7513 | 0.784 | 0.25 |
| M2 | 4 | 721 | 126 | 0.8045 | 1.199 | -0.03 |
| M3 | 1 | 723 | 105 | 0.7822 | 1.056 | -0.019 |
| M3 | 2 | 695 | 96 | 0.8032 | 1.264 | -0.155 |
| M3 | 3 | 731 | 102 | 0.7584 | 0.887 | 0.217 |
| M3 | 4 | 721 | 126 | 0.8156 | 1.206 | -0.036 |

## Decision curve (net benefit)

| threshold | treat_all | treat_none | NEWS2_recalibrated | M2 | M3 |
|---|---|---|---|---|---|
| 0.05 | 0.1047 | 0.0 | 0.1095 | 0.111 | 0.1106 |
| 0.075 | 0.0805 | 0.0 | 0.0906 | 0.0961 | 0.0981 |
| 0.1 | 0.055 | 0.0 | 0.0794 | 0.083 | 0.0856 |
| 0.125 | 0.028 | 0.0 | 0.0688 | 0.0717 | 0.0727 |
| 0.15 | -0.0006 | 0.0 | 0.0546 | 0.0629 | 0.0635 |
| 0.175 | -0.0309 | 0.0 | 0.0484 | 0.0541 | 0.0529 |
| 0.2 | -0.0632 | 0.0 | 0.0419 | 0.0461 | 0.0489 |
| 0.225 | -0.0974 | 0.0 | 0.0331 | 0.0402 | 0.0426 |
| 0.25 | -0.134 | 0.0 | 0.0281 | 0.0374 | 0.0386 |
| 0.275 | -0.1731 | 0.0 | 0.025 | 0.0334 | 0.0346 |
| 0.3 | -0.215 | 0.0 | 0.0213 | 0.03 | 0.0291 |
| 0.325 | -0.26 | 0.0 | 0.0147 | 0.0256 | 0.0251 |
| 0.35 | -0.3085 | 0.0 | 0.0129 | 0.0191 | 0.0189 |
| 0.375 | -0.3608 | 0.0 | 0.0102 | 0.0163 | 0.016 |
| 0.4 | -0.4175 | 0.0 | 0.0071 | 0.0156 | 0.013 |

## Planted leakage demonstration

```
Planted leakage demonstration (synthetic data)
Feature set: M2 + leak_niv_after_T (NIV started after the prediction time)

Validator verdict: REJECTED by the validator:
Leakage check failed:
  leak_niv_after_T: 'NIV or CPAP or BiPAP after T' is not available by the prediction time

Cross-validated C-statistic, M2 clean : 0.784
Cross-validated C-statistic, M2 + leak: 1.000
If the validator is bypassed, the leaked model looks excellent and is useless.

```

## Operating characteristics of the primary comparison (M3 vs M2)

Produced by `scripts/simulate_operating_characteristics.py` (fast ridge model, 25 bootstrap
resamples per replication, 40 to 60 replications per row, so every rate carries a Monte Carlo
error of several percentage points). "Claim rate" is the share of replications whose 95%
interval for the improvement in C-statistic excludes zero.

- **Rule A:** spread of refitted bootstrap models evaluated on the original sample.
- **Rule B (used by the pipeline):** patient-level bootstrap of cross-validated predictions.

| scenario | n_generated | reps | mean_events | mean_delta_A | mean_ci_width_A | claim_rate_rule_A | mean_delta_B | mean_ci_width_B | claim_rate_rule_B |
|---|---|---|---|---|---|---|---|---|---|
| null (no true improvement) | 3000 | 60 | 442.8 | -0.0009 | 0.0034 | 0.033 | -0.0012 | 0.0058 | 0.0 |
| planted signal | 1500 | 60 | 223.6 | 0.0062 | 0.0088 | 0.55 | 0.0048 | 0.0217 | 0.05 |
| planted signal | 3000 | 60 | 446.2 | 0.0078 | 0.0047 | 0.967 | 0.0071 | 0.0143 | 0.417 |
| planted signal | 6000 | 40 | 885.3 | 0.0083 | 0.0023 | 1.0 | 0.0079 | 0.0098 | 0.925 |

What this shows, on this generator only:

- When ECG and capnography carry no information, neither rule produced many false claims
  (3% and 0% at 3000 patients).
- When the planted improvement is real (about +0.006 to +0.008 in C), **rule A's intervals were
  only about a fifth to a half of the true width** (at 3000 patients: mean width 0.005 against a sampling spread that implies 0.013),
  so it claimed an improvement far too often. It was replaced by rule B, whose mean width (0.014)
  matches the real spread.
- With rule B, detecting an improvement of this size needs roughly **900 events** (about 6000 patients
  at this event rate). At 220 events the claim rate was 5%, at 450 events 42%, at 885 events 92%.
  A development-sample calculation (`pmsampsize`) does not answer this question.
