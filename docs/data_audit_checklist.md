# Data audit checklist (Phase 0)

No modelling starts until a candidate data source passes this audit. The audit answers four questions about any source (a host-region ambulance service, a national ePCR, or a hospital-linked dataset):

1. Do the required variables exist, and for which missions?
2. Are their timestamps trustworthy relative to the prediction time?
3. Can ambulance records be linked to hospital outcomes?
4. Are there enough events for the primary question?

All audit outputs must be **aggregate counts only**, computed inside the approved secure environment. Cells with fewer than 5 patients are suppressed. No patient-level data leave the environment.

Status of every source in this project is recorded in the table at the end. At the time of writing, **no patient-level data have been accessed**.

## 1. Minimum dataset for the primary question

The primary question (see `docs/statistical_analysis_plan.md`) needs only these groups. Each variable is classified in `docs/predictor_timing_table.csv`.

| Group | Needed | Notes |
|---|---|---|
| Identifiers | Episode ID; a patient ID for linkage | Linked inside the secure environment only |
| Time anchor | Time of first clinical assessment (T0) | Everything is measured relative to T0 |
| Demographics | Age, sex | |
| History | COPD, asthma, heart failure, prior NIV/intubation, home oxygen, previous ICU admission | From the pre-episode record, **not** from hospital discharge coding |
| Observations | SpO2, oxygen device, respiratory rate, heart rate, systolic BP, temperature, AVPU/GCS | At T0 and repeated, each with a timestamp |
| Interventions | Oxygen, bronchodilator, steroid, with administration times | Only those before T may be predictors |
| ECG | Rhythm and rate, with time recorded | |
| Capnography | EtCO2 value and waveform pattern, with time recorded; sampling method | Nasal, mask, or airway device |
| Outcome | NIV/CPAP/BiPAP start, intubation, invasive ventilation (with times); death or cardiac arrest | Ambulance record and ED/hospital record |
| Secondary outcome | First ED blood gas (pH, PaCO2) | |
| Crew and site | Site, crew capability (basic or advanced life support), device type | Needed for drift and missingness analyses |

**Optional extensions (not required):** POCUS findings, lung-sound findings or recordings, point-of-care blood gas, and the operator level and image quality for each.

## 2. Audit measures

Compute each measure overall and by site and year.

| Domain | Measure |
|---|---|
| Coverage | Number of missions in the period; number meeting the inclusion criteria; share of all respiratory missions captured |
| Completeness | Percentage recorded for each variable in section 1, at T0 and by T |
| Timestamps | Share with a valid time for each variable; clock agreement between monitor and ePCR; share of values recorded before T |
| Linkage | Share of ambulance episodes linked to a hospital record; linkage error checks; share lost to follow-up |
| Outcome | Number of events by component; number and share of death or arrest before escalation; number of patients on NIV or ventilation before T; number arriving at the ED before T |
| Quality | Out-of-range values; duplicate episodes; patients with several episodes; documented changes in devices or protocols over time |
| Prior description | Whether the source has been described, analysed, or validated before, with the reference |

## 3. Go and no-go gates

Thresholds are placeholders. Fix them with the supervisory team before the audit and record them in the SAP.

| Gate | Pass condition (to be fixed) | If it fails |
|---|---|---|
| G1 Linkage | Hospital outcome linkable for at least **[80]%** of included episodes | Change the source, or limit to the linked subset and report selection |
| G2 Timing | Timestamps usable for T0, ECG, capnography, and outcome in at least **[80]%** | Re-define T, or restrict to variables with valid times |
| G3 Completeness | ECG and capnography recorded before T in at least **[50]%** of included episodes | Restrict the primary comparison to episodes with the modality, and say so |
| G4 Events | Events at or above the number from the simulation-based power calculation for the expected gain | Narrow to an estimation question with precision targets, or pool sources |
| G5 Governance | Ethics, data-governance, and information-security approvals in place | No access, no analysis |

A source that fails G1 or G2 is not used for the primary analysis.

## 4. Source register

| Source | Description | Access status | Audit status | Prior validation |
|---|---|---|---|---|
| Host-region ambulance service linked to hospital records | To be agreed with the host institution | Not secured | Not started | Unknown |
| Jordanian ambulance records | Existence of electronic records and completeness unknown | Not secured | Not started | Unknown |
| Hospital-only public dataset (e.g. MIMIC-IV-ED, credentialed access) | History, triage, ED outcomes; no prehospital monitoring | Not applied for | Not started | Published |

Update this table as access and audits progress. It is the project's single record of what data exist.
