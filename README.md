# Multimodal Prediction of Advanced Respiratory Support During Ambulance Transport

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

## Suggested model comparisons

- Structured-only baseline.
- Structured + history + interventions.
- Structured + ECG/capnography.
- Structured + POCUS.
- Structured + lung sounds.
- Full multimodal model including ABG/VBG where available.

The study will report whether each modality improves discrimination, calibration, subgroup performance, clinical utility, and feasibility—not accuracy alone.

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

## Clinical safety boundary

This is a research prototype. The output is a risk estimate and explanation for clinician review. It is not a medication recommender, autonomous ventilator controller, or diagnostic replacement. Any future clinical use would require prospective validation, ethics approval, information governance, calibration in the target EMS system, human-factors testing, and local clinical authorisation.

## Synthetic demonstration results

A reproducible runner executes 50 technical experiments on clearly labelled artificial data. The outputs are stored in `results/synthetic_50_pipelines/` and are not clinical findings.

## Repository structure

```text
README.md
docs/project_specification.md
docs/data_dictionary.md
docs/label_and_leakage_policy.md
docs/multimodal_governance.md
data/schema/*.csv
scripts/generate_synthetic_data.py
scripts/validate_schema.py
src/build_cohort.py
src/feature_groups.py
src/README.md
notebooks/README.md
results/README.md
requirements.txt
run.ps1
.gitignore
LICENSE
CITATION.cff
```

## Status

Version 0.1.0: research concept, data contract, synthetic-data demonstration, and linkage/validation scaffold. No clinical performance claim is made.
