# Multimodal Prediction of Advanced Respiratory Support During Ambulance Transport

**Status: protocol stage (v0.2).** No patient data have been analysed. No clinical performance claim is made.

## Primary research question

Among adults transported by ambulance with acute respiratory compromise, does adding ECG and capnography features to a model built from patient history and routine ambulance observations improve the prediction of advanced respiratory-support escalation (NIV/CPAP/BiPAP, intubation, or invasive ventilation) after a fixed prediction time?

POCUS, lung sounds, and point-of-care blood tests are secondary, exploratory questions.

## Start here

| Document | What it fixes |
|---|---|
| [Statistical analysis plan](docs/statistical_analysis_plan.md) | Question, population, prediction time, outcome, models, validation, metrics, sensitivity analyses |
| [Predictor timing table](docs/predictor_timing_table.csv) | Which variable is available before the prediction time, and which would leak the outcome |
| [Data audit checklist](docs/data_audit_checklist.md) | Minimum dataset, audit measures, and go/no-go gates for any data source |
| [Data audit checklist](docs/data_audit_checklist.md) | Minimum dataset, audit measures, and go/no-go gates for any data source |
| [Protocol pipeline](scripts/run_protocol_models.py) and [tests](tests/test_leakage.py) | Leakage validator, M0 to M6 comparison, planted-leakage demo |
| [Sample-size script](scripts/sample_size_pmsampsize.R) | Required number of patients and events (inputs are placeholders until confirmed from the literature) |
| [Label and leakage policy](docs/label_and_leakage_policy.md) | Rules for outcome definition and leakage prevention |
| [Governance](docs/multimodal_governance.md) | What may and may not be committed to this repository |

## Data status and staged scope

No patient-level data have been accessed, and data access has not yet been secured. The project is staged and data-first:

- **Phase 0:** audit candidate data sources against [docs/data_audit_checklist.md](docs/data_audit_checklist.md) (coverage, completeness, timestamps, linkage to hospital outcomes, event counts). No modelling starts until a source passes.
- **Primary question:** uses only variables that ambulance records and monitors typically hold (history, repeated observations, ECG, capnography).
- **Optional extensions:** POCUS, lung sounds, and point-of-care blood gas, only if the data exist.

## Synthetic demonstration (workflow checks only)

`scripts/run_protocol_models.py` runs the seven models of the SAP (M0 to M6) on a synthetic cohort and writes `results/protocol_synthetic/`. It shows the workflow end to end:

- a leakage validator that checks every feature against `docs/predictor_timing_table.csv` before any model is fitted
- availability of each modality at the prediction time T (results that arrive later are treated as missing)
- bootstrap optimism-corrected C-statistic, calibration, decision curves, and sensitivity to T
- a planted-leakage demonstration: the validator rejects it, and bypassing it gives a C-statistic of about 1.0

The synthetic generator plants the relationships (see `src/synth_cohort.py`), so the numbers show that the code works, **not** that any modality helps real patients. Run `pytest` to execute the leakage tests.

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-protocol.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\run_protocol_models.py
```

## Clinical safety boundary

This is a research prototype. Its output is a risk estimate for clinician review. It is not a medication recommender, an autonomous ventilator controller, or a diagnostic replacement.


## Project purpose

This project proposes an explainable, multimodal clinical decision-support framework to estimate whether a patient will require advanced respiratory support during ambulance transport or early emergency-department care.

The model is designed to support paramedic and emergency-clinician assessment. It does **not** prescribe medication, replace clinical judgement, or make autonomous treatment decisions.

## Modalities included

The project intentionally excludes X-ray and CT. It focuses on information that can plausibly be collected in an ambulance and linked to hospital outcomes:

1. **Patient history:** COPD, asthma, heart failure, prior NIV/intubation, home oxygen, smoking, allergies, home medications, previous ICU admission, and prior respiratory-support episodes.
2. **Structured ambulance observations:** SpO2, oxygen device and flow/FiO2, respiratory rate, heart rate, blood pressure, temperature, mental status, GCS/AVPU, work of breathing, ability to speak, accessory-muscle use, cyanosis, and repeated time-stamped measurements.
3. **ECG:** heart rate, rhythm, selected rhythm/ischemia features, and waveform metadata where available.
4. **Capnography:** EtCO2, respiratory rate, waveform quality, apnea/irregularity indicators, and trends. This is capnography, not an environmental CO detector.
5. **POCUS:** lung sliding, B-lines, pleural effusion, consolidation, suspected pneumothorax, cardiac motion, limited LV function category, pericardial effusion, IVC assessment, views obtained, image quality, operator level, and time.
6. **Lung sounds:** wheeze, crackles, diminished air entry, stridor, silence, symmetry, recording quality, auscultation locations, and—where approved—audio-derived features. Audio must remain de-identified and governed.
7. **Point-of-care blood testing:** pH, PaCO2/PvCO2, PaO2 where arterial, HCO3, base excess, lactate, electrolytes and glucose. The sample type must be recorded as arterial or venous; venous PO2 is not treated as an arterial oxygenation substitute.
8. **Interventions and response:** oxygen, bronchodilator, steroid, NIV/CPAP/BiPAP, airway procedures, ventilation settings, dose/time/route, and pre/post intervention response.
9. **ED and hospital linkage:** triage, ED blood gas, respiratory support escalation, ICU admission, disposition, and time-windowed outcomes.

## Primary outcome

The primary outcome is a clinically defined escalation composite, selected with the supervisory and clinical team. Candidate components include NIV/CPAP/BiPAP, intubation, invasive ventilation, or major respiratory-support escalation during transport or within a prespecified early-ED window.

The outcome definition must be fixed before model training. The prediction timestamp must also be fixed, for example: using only information available by 10 minutes after first clinical assessment. Treatment variables given after that timestamp must not leak into the baseline model.

## Data linkage

The intended linkage is:

```text
patient_id (secure institutional key)
  -> ambulance_episode_id
      -> time-stamped ambulance observations and modalities
      -> hospital_encounter_id
          -> ED data, admission, treatment, ICU and outcome
```

Identifiers must be linked inside a secure approved environment. GitHub must contain only schemas, synthetic examples, documentation, and de-identified reproducible code. No patient-level data, raw ECG, raw POCUS video, lung-sound recordings, credentials, or restricted MIMIC files may be committed.

## Dataset strategy

MIMIC-IV/MIMIC-IV-ED can support a hospital/ED prototype with history, triage, medications, diagnoses, disposition, admissions and outcomes. They do not by themselves establish that full ambulance monitoring, POCUS, lung sounds, ECG waveforms, or capnography were recorded during transport. A true prehospital validation requires an EMS ePCR/monitor/POCUS/audio dataset linked to ED and hospital outcomes.

## Repository structure

```text
README.md
docs/statistical_analysis_plan.md
docs/predictor_timing_table.csv
docs/project_specification.md
docs/data_dictionary.md
docs/label_and_leakage_policy.md
docs/multimodal_governance.md
data/schema/*.csv
scripts/run_protocol_models.py
scripts/simulate_operating_characteristics.py
scripts/sample_size_pmsampsize.R
scripts/generate_synthetic_data.py
scripts/validate_schema.py
src/synth_cohort.py
src/timing_validator.py
src/build_cohort.py
src/feature_groups.py
src/README.md
tests/test_leakage.py
results/protocol_synthetic/
results/protocol_synthetic_device_shift/
notebooks/README.md
results/README.md
requirements.txt
requirements-protocol.txt
.github/workflows/ci.yml
run.ps1
.gitignore
LICENSE
CITATION.cff
```

## Status

Version 0.2.0: protocol stage. The statistical analysis plan is a draft and is not yet frozen. The repository contains the predictor timing table, a leakage validator, a synthetic-data pipeline for the seven models in the plan (M0 to M6), and tests. Sample-size inputs are placeholders until confirmed from the literature. No real patient data have been accessed, and no clinical performance claim is made.
