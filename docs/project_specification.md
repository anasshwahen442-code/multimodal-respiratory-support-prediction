# Project specification

## Working title

An Explainable Multimodal Model for Predicting Advanced Respiratory Support During Ambulance Transport

## Core research question

Among patients assessed by EMS for respiratory compromise, can information available early in the ambulance episode predict escalation to advanced respiratory support during transport or within an early ED window?

## Clinical role

The output should be a calibrated risk score with an explanation of the contributing observations. It may support monitoring intensity, early clinician consultation, destination and pre-alert decisions, and preparation for respiratory support. It must not issue an autonomous medication or airway order.

## Required timestamp design

The primary model timestamp should be specified before analysis. The recommended first version is 10 minutes after first patient contact or the earliest stable assessment, whichever is defined by the EMS data dictionary. Features must be restricted to observations available by that timestamp. A secondary dynamic model may use later trends, but it must have a separate label and evaluation plan.

## Modalities and planned representations

- Structured: age, sex, history, vital-sign trends, oxygen device, FiO2/flow, GCS/AVPU, work of breathing.
- ECG: heart rate, rhythm, selected quality-controlled summary features; raw waveform only in a secure environment.
- Capnography: EtCO2 level/trend, respiratory rate, waveform-quality indicators, apnea/irregularity flags.
- POCUS: structured protocol findings and image-quality metadata; raw clips only in an approved secure environment.
- Lung sounds: clinician labels first; audio-derived features only after governance, denoising, quality assessment, and external validation.
- Blood gas: pH, CO2, oxygen, bicarbonate, base excess, lactate and electrolytes, with arterial/venous sample type.
- Interventions: treatment exposure and response recorded as time-varying data, not as automatic recommendations.
- Hospital: ED confirmation, admission, ICU, respiratory support, disposition, and pre-specified outcome windows.

## Analysis plan outline

Compare interpretable baselines with selected multimodal models. Use patient-level splits, temporal validation, calibration curves, sensitivity analyses for missing modalities, subgroup analysis for COPD/asthma/heart failure, and external validation where possible. Report AUROC and AUPRC alongside calibration, sensitivity at clinically selected thresholds, decision-curve analysis, missingness, data drift, and failure modes.
