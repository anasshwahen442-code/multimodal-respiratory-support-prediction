# Statistical Analysis Plan (SAP)

**Project:** Multimodal prediction of advanced respiratory support during ambulance transport
**Version:** 1.1-draft | **Date:** 2026-11-29 | **Author:** Anas Shawah’en
**Status:** DRAFT. Not frozen. No patient data have been analysed.

> Items in **[square brackets]** are placeholders that must be confirmed with the clinical team and published literature before this plan is frozen. Freeze it with a git tag (`SAP-v1.0`) **before** any real outcome data are accessed. After freezing, every change goes in `docs/sap_deviations.md` with a date and a reason.

This plan supersedes the model-comparison list in the README. Each modality is now added on top of the routine baseline (M2), because incremental value should be judged over the information a clinician already has.

---

## 1. Primary research question

Among adults transported by ambulance with acute respiratory compromise, does adding **ECG and capnography features** to a baseline model built from **patient history and routine ambulance observations** improve the prediction of advanced respiratory-support escalation after the prediction time?

Everything else (POCUS, lung sounds, point-of-care blood tests, explanation methods, machine-learning models) is **secondary or exploratory** and is reported as such.

**Population.** Adults (≥ 18 years) transported by ambulance with acute respiratory compromise **[inclusion criteria to be fixed with the clinical team, e.g. dyspnoea with abnormal SpO2 or respiratory rate]**.

**Exclusions.**
- Already receiving NIV/CPAP/BiPAP or invasive ventilation at or before the prediction time (they are no longer at risk of the outcome)
- Cardiac arrest at first assessment
- A documented treatment ceiling that rules out NIV or intubation **[definition to be fixed]**
- No linked hospital record, so the outcome cannot be ascertained
- Arrival at the ED before T (the model cannot apply). These patients are counted and described, not silently dropped, so readers can see who the model does not cover

### 1a. Intended use and decision pathway

The model is an early warning for paramedics at time T. It is only worth building if at least one of these decisions changes with the estimate, and the change does more good than harm:

- early consideration of NIV/CPAP according to local protocol
- pre-alerting the receiving ED or ICU
- requesting additional or advanced-skill crew
- choice of destination hospital

The thresholds for the decision curve (section 9) come from clinicians’ stated trade-off, meaning how many unnecessary alerts they accept for each additional timely escalation **[to be elicited from paramedics and emergency physicians before analysis]**. They are not chosen after seeing which threshold flatters the model.

The model applies only to patients who are still without NIV or invasive ventilation at T and still in the ambulance crew’s care. It says nothing about patients who are critically ill before T.

## 2. Prediction time

- **T0** = time of first clinical assessment by the EMS crew (first recorded set of observations).
- **T** = T0 + **[10] minutes**. Only information recorded at or before T may enter any model.
- Variables are classified in `docs/predictor_timing_table.csv`. Anything that occurs after T is excluded, including treatments, ED data, and hospital diagnosis codes.
- Sensitivity analyses use T0 + 5 and T0 + 15 minutes.

## 3. Outcome

**Primary outcome.** Any of the following **after T**, during transport or within **[60] minutes of ED arrival**:
- initiation of NIV/CPAP/BiPAP
- endotracheal intubation
- invasive mechanical ventilation

**Secondary outcome (physiological).** Acute hypercapnic acidosis on the first ED blood gas, **[pH < 7.35 and PaCO2 > 45 mmHg; thresholds to be confirmed by the clinical team]**.

**Known limitation.** The primary outcome reflects what clinicians decided to do, which depends on local protocols and practice, not only on physiological need. The secondary outcome and the alternative definitions in section 11 are used to check how much the conclusions depend on this.

Outcome data are extracted without access to model outputs.

**Competing events.** Death or cardiac arrest after T and before any escalation would otherwise be counted as “no event”. Their number is reported. The broader composite (primary outcome **or** death or cardiac arrest within the window) is a sensitivity outcome. **Pre-specified rule:** if such events exceed **[2]%** of at-risk patients, the broader composite becomes the primary outcome.

## 4. Predictors and model sets

Predictors, their source, and their availability relative to T are listed in `docs/predictor_timing_table.csv`.

| Model | Content |
|---|---|
| M0 | NEWS2 score computed from recorded observations (reference, not refitted) |
| M1 | Structured ambulance observations only |
| M2 | M1 + patient history + interventions given **before** T (**routine baseline**) |
| M3 | M2 + ECG + capnography |
| M4 | M2 + POCUS |
| M5 | M2 + lung sounds |
| M6 | M2 + all modalities + point-of-care blood gas where available |

**Primary comparison: M2 vs M3.**

Interventions before T (oxygen, bronchodilator, steroid) are treatment decisions that already reflect the crew’s suspicion of severity. M2 is therefore reported with and without them.

History variables must come from the pre-episode record. Diagnoses coded during or after the hospital admission are not allowed, because they leak the outcome.

## 5. Sample size

Calculated with `pmsampsize` (Riley et al.), see `scripts/sample_size_pmsampsize.R`. Criteria: expected shrinkage ≥ 0.90, optimism in Nagelkerke R² ≤ 0.05, and precise estimation of the overall outcome risk.

- Inputs (outcome prevalence, anticipated C-statistic, number of candidate parameters) come from published studies, cited in `docs/sample_size_inputs.md` **[to be written]**.
- Three scenarios are run: conservative, central, optimistic.
- The number of candidate parameters counts **all** coefficients considered before any selection, including spline terms.
- **Power for the primary comparison is assessed by simulation (section 15), not by `pmsampsize`.** `pmsampsize` targets the precision of a development model, not the ability to detect a small gain in C-statistic from added modalities. On the synthetic generator, detecting a gain of about +0.007 needed roughly 900 events. The real number depends on the real effect size and must be re-estimated from pilot data.
- **External validation** datasets are sized with `pmvalsampsize` (Riley et al.). As an absolute minimum, 100 events and 100 non-events; analyses below that are labelled exploratory.
- **If the available number of events is below the required number**, the candidate parameters are reduced in a pre-specified way (by clinical grouping, not by looking at the data) or the question is narrowed. Complex machine-learning models are not fitted as primary analyses.

## 6. Missing data

- **Multiple imputation by chained equations**, **[m ≥ 20]** imputations, with the outcome and all predictors in the imputation model. Imputation is repeated inside each bootstrap sample.
- **ECG and capnography** are expected to be recorded routinely. If more than **[30]%** are missing, the primary analysis is restricted to patients with the modality recorded and reported as such.
- **POCUS, lung sounds, and point-of-care blood tests** are performed selectively, often in sicker patients, so whether they were performed is itself informative. Models for M4 to M6 are therefore reported in two ways: (a) only in patients where the modality was recorded, and (b) with a “performed” indicator. No claim about added value is based on imputed POCUS, lung-sound, or blood-test values.
- **Crew capability** (basic versus advanced life support) is recorded as a covariate and used as a stratum, because which tests are performed depends on who is in the ambulance as well as on the patient.
- M3 to M6 are also reported **without** the “performed” indicators, to show how much of the apparent gain comes from the clinician’s decision to test.

## 7. Modelling

- **Primary:** penalised logistic regression (ridge or elastic net, `glmnet`), with pre-specified degrees of freedom for continuous predictors (restricted cubic splines with **[3]** knots) and **no data-driven variable selection**.
- **Secondary:** gradient-boosted trees as a flexible comparison. All tuning happens inside the resampling loop.
- All models are fitted at a single prediction time T.

## 8. Validation

1. **Internal:** bootstrap with **[500]** resamples and optimism correction, repeating the whole modelling process, including imputation, in each resample.
2. **Temporal:** the most recent **[20]%** of episodes held out, if the data allow it.
3. **Internal–external:** leave-one-site-out, if there are **[≥ 4]** sites.
4. **External:** only if a second dataset becomes available.

**Clustering.** Episodes are clustered within patients (repeat calls), crews, and sites. All splits and bootstrap resamples are done at **patient** level, and patient identifiers must be preserved through linkage. With **[≥ 4]** sites, site-specific calibration is reported and confidence intervals use a site-cluster bootstrap. Pooled discrimination is never reported without site-level calibration, because discrimination can stay unchanged while calibration drifts (see section 15).

## 9. Performance measures

- **Discrimination:** C-statistic with 95% confidence interval.
- **Calibration:** calibration slope, calibration-in-the-large, and a flexible calibration plot.
- **Overall:** Brier score and scaled Brier score.
- **Clinical utility:** decision curve analysis over thresholds **[agreed with clinicians]**, compared with “treat all”, “treat none”, and NEWS2. At the clinically chosen threshold, report sensitivity, PPV, and number of alerts per 100 patients.
- **Model comparison:** difference in optimism-corrected C-statistic, with a bootstrap 95% confidence interval. Calibration must also be reported, because a higher C-statistic alone does not show added value.
- **Comparators:** NEWS2 is scored with SpO2 Scale 1 for all patients **and** with Scale 2 for patients with a documented 88 to 92% target (for example hypercapnic COPD). Both are reported, and the model is judged against the stronger one. If the local protocol or the recorded paramedic impression gives an escalation rule, that is a comparator too.
- **Confidence intervals** for C-statistics and for differences between models come from a patient-level bootstrap of cross-validated predictions, centred on the optimism-corrected estimate. The simulation in section 15 showed that using only the spread of refitted bootstrap models gives intervals far too narrow.

## 10. Subgroups

COPD versus non-COPD, age (< 65 vs ≥ 65), sex, site, and data-completeness tertile. Calibration and discrimination are reported descriptively in each subgroup. They are not used for hypothesis-test claims.

## 11. Sensitivity analyses

- Prediction time at T0 + 5 and T0 + 15 minutes
- Outcome restricted to NIV/CPAP/BiPAP only, and to invasive ventilation only
- Secondary physiological outcome (section 3)
- Complete-case analysis
- Excluding patients who received any respiratory treatment before T
- Different imputation settings

## 12. Explanation methods

- Penalised logistic regression: coefficients with confidence intervals.
- Gradient-boosted trees: SHAP values, with stability of the top-ranked features checked across bootstrap samples.
- Explanations describe what the model uses. They do not show causes, and they are reviewed with paramedics and emergency clinicians before any claim about usefulness.

## 13. Reporting and governance

- Reporting follows **TRIPOD+AI**, and risk of bias is assessed with **PROBAST+AI**. Completed checklists are stored in `docs/`.
- All patient-level data stay inside an approved secure environment. The public repository holds only code, schemas, documentation, and synthetic examples.
- Ethics, data-governance, and information-security approvals are obtained before access to real data.

## 14. Amendments

Changes after freezing are recorded in `docs/sap_deviations.md` (date, what changed, why, and whether outcome data had been seen).

## 15. Pipeline validation by simulation (before any real data)

The analysis code is tested on synthetic data in which the truth is known. This validates the pipeline, not any clinical hypothesis. Results are in `results/protocol_synthetic/`.

- **Negative control for the primary comparison.** ECG and capnography are replaced by pure noise. The pipeline must not claim an improvement.
- **Power by sample size.** Planted improvement, increasing sample size.
- **Interval check.** Two interval rules were compared and the one with correct width was adopted.
- **Permutation test.** With shuffled outcomes the C-statistic must be near 0.5.
- **Planted leakage.** A column derived from the outcome must be rejected by the validator, and bypassing it must give an implausible C-statistic.
- **Site drift.** A device offset at one site is introduced. Discrimination at that site barely changes while calibration-in-the-large shifts, so site-level calibration is mandatory.
- **Table integrity tests.** The predictor timing table cannot silently allow an unavailable or outcome variable.

## 16. Limitations known in advance

- **Label is a decision.** Receiving NIV or intubation depends on protocols and crew practice, not only on physiology.
- **Restricted population.** Patients already treated, or already at the ED, before T are outside the model’s scope.
- **Timestamps.** Monitor and ePCR clocks may not be synchronised to the minute. Time alignment is audited before any variable is classified as available before T.
- **Measurement validity.** EtCO2 is unreliable with masks or mouth breathing and differs from PaCO2 in lung disease. Pulse oximetry can overestimate saturation depending on skin pigmentation and perfusion. POCUS and lung-sound quality depend on the operator and on ambulance noise.
- **Prediction is not benefit.** Even an accurate model proves nothing about patient outcomes. That needs a prospective impact study.

## 17. Changes from version 1.0-draft

Added: intended-use section (1a), competing events and the pre-specified rule for the outcome, ED-arrival-before-T exclusion, interventions-as-suspicion reporting, simulation-based power, validation sample size, crew capability and indicator-free models, clustering rule, NEWS2 Scale 2 comparator, validated interval rule, sections 15 to 17.
