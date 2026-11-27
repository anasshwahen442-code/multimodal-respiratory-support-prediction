# Data dictionary and data contract

The CSV files in `data/schema/` define the minimum fields and data types. All clinical observations must carry a timestamp and source modality where possible.

## Tables

- `patient_history.csv`: one row per secure patient key and documented history.
- `ambulance_episode.csv`: one row per EMS episode, times, scene and transport metadata.
- `ambulance_observations.csv`: repeated vital signs, oxygen and respiratory-exam observations.
- `ecg_capnography.csv`: structured ECG and capnography summaries.
- `pocus.csv`: structured lung/cardiac POCUS findings and image quality.
- `lung_sounds.csv`: clinician labels and governed audio metadata; no raw audio in GitHub.
- `point_of_care_blood.csv`: ABG/VBG results with sample type and collection time.
- `interventions.csv`: medications, oxygen, NIV and airway interventions with time and response.
- `hospital_outcomes.csv`: ED, admission, ICU, support escalation and disposition.

A production implementation must add provenance, units, device identifiers, calibration status, operator role, missingness reason, and governance approval fields.
