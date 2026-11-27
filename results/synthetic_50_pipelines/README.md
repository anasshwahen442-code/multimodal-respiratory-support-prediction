# Synthetic results: 50 pipeline demonstration

**These are synthetic technical demonstration results only. They are not clinical findings, do not establish safety or effectiveness, and must not guide patient care.**

Synthetic rows: 2400; train/test split: 75/25; random seed: 20261127; outcome prevalence: 0.244.

| ID | Pipeline | Modalities | AUROC | AUPRC | Brier | Accuracy |
|---:|---|---|---:|---:|---:|---:|
| 1 | prevalence_baseline | none | 0.5000 | 0.2439 | 0.1841 | 0.7567 |
| 2 | history_age_context | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 3 | first_structured_observations | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 4 | structured_trends | structured | 0.5570 | 0.2768 | 0.2008 | 0.7250 |
| 5 | history_structured_rf | history+structured | 0.6313 | 0.3254 | 0.2230 | 0.6417 |
| 6 | structured_gradient_boosting | structured | 0.5570 | 0.2768 | 0.2008 | 0.7250 |
| 7 | structured_explainable_logistic | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 8 | structured_decision_tree_style | structured | 0.6108 | 0.3102 | 0.2265 | 0.6317 |
| 9 | calibrated_structured_logistic | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 10 | structured_missingness_indicators | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 11 | history_only | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 12 | history_prior_support | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 13 | history_icu_support | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 14 | history_home_medication_context | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 15 | history_scene_context | history+structured | 0.6362 | 0.3355 | 0.2319 | 0.6250 |
| 16 | full_history | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 17 | history_without_copd | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 18 | history_without_prior_support | history | 0.5554 | 0.2801 | 0.2480 | 0.6250 |
| 19 | history_structured_interaction | history+structured | 0.6362 | 0.3355 | 0.2319 | 0.6250 |
| 20 | history_blines_context | history+pocus_lung | 0.5630 | 0.3016 | 0.2476 | 0.5700 |
| 21 | spo2_oxygen_device | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 22 | respiratory_effort | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 23 | heart_bp | structured | 0.6334 | 0.3196 | 0.2356 | 0.6150 |
| 24 | ecg_structured | ecg+structured | 0.6282 | 0.3145 | 0.2372 | 0.6233 |
| 25 | capno_level_trend | capno+structured | 0.6250 | 0.3172 | 0.2350 | 0.6133 |
| 26 | capno_waveform_quality | capno | 0.5077 | 0.2707 | 0.2490 | 0.4967 |
| 27 | ecg_capno | ecg+capno | 0.5046 | 0.2543 | 0.2507 | 0.5150 |
| 28 | monitoring_summary | structured+ecg+capno | 0.5711 | 0.2830 | 0.1987 | 0.7250 |
| 29 | time_aware_monitoring | structured+ecg+capno | 0.5711 | 0.2830 | 0.1987 | 0.7250 |
| 30 | dynamic_treatment_response | structured+capno+interventions | 0.5917 | 0.2961 | 0.1951 | 0.7250 |
| 31 | lung_pocus | pocus_lung | 0.5411 | 0.2776 | 0.2502 | 0.6133 |
| 32 | cardiac_pocus | pocus_cardiac | 0.5332 | 0.2631 | 0.2495 | 0.5217 |
| 33 | lung_cardiac_pocus | pocus_lung+pocus_cardiac | 0.5491 | 0.2819 | 0.2495 | 0.5683 |
| 34 | pocus_structured | pocus_lung+pocus_cardiac+structured | 0.5927 | 0.2977 | 0.1931 | 0.7250 |
| 35 | pocus_quality_aware | pocus_lung+pocus_cardiac | 0.5491 | 0.2819 | 0.2495 | 0.5683 |
| 36 | pocus_without_blines | pocus_lung | 0.5411 | 0.2776 | 0.2502 | 0.6133 |
| 37 | clinician_lung_sounds | lung_sounds | 0.5003 | 0.2490 | 0.2522 | 0.4717 |
| 38 | audio_feature_placeholder | lung_sounds | 0.5003 | 0.2490 | 0.2522 | 0.4717 |
| 39 | lung_sounds_pocus | lung_sounds+pocus_lung+pocus_cardiac | 0.5260 | 0.2631 | 0.1944 | 0.7433 |
| 40 | pocus_lung_sound_missingness | lung_sounds+pocus_lung | 0.5296 | 0.2722 | 0.2528 | 0.5500 |
| 41 | abg_vbg_sample_type | blood_gas | 0.5163 | 0.2841 | 0.2514 | 0.4900 |
| 42 | blood_gas_lactate_electrolyte | blood_gas | 0.5163 | 0.2841 | 0.2514 | 0.4900 |
| 43 | blood_gas_structured | blood_gas+structured | 0.5697 | 0.2912 | 0.1952 | 0.7300 |
| 44 | full_early_multimodal | history+structured+ecg+capno+pocus_lung+pocus_cardiac+lung_sounds | 0.6032 | 0.3346 | 0.1896 | 0.7350 |
| 45 | full_plus_blood_gas | history+structured+ecg+capno+pocus_lung+pocus_cardiac+lung_sounds+blood_gas | 0.5808 | 0.3130 | 0.1950 | 0.7233 |
| 46 | late_fusion_proxy | history+structured+ecg+capno+pocus_lung+pocus_cardiac+lung_sounds+blood_gas | 0.6447 | 0.3474 | 0.2161 | 0.6783 |
| 47 | stacked_fusion_proxy | history+structured+ecg+capno+pocus_lung+pocus_cardiac+lung_sounds+blood_gas | 0.5808 | 0.3130 | 0.1950 | 0.7233 |
| 48 | dynamic_multimodal_proxy | structured+ecg+capno+pocus_lung+interventions | 0.5978 | 0.2907 | 0.1971 | 0.7150 |
| 49 | missing_modality_stress_test | history+structured+ecg+capno+pocus_lung+lung_sounds | 0.6387 | 0.3325 | 0.2177 | 0.6633 |
| 50 | external_validation_proxy | history+structured+ecg+capno+pocus_lung+pocus_cardiac+lung_sounds+blood_gas | 0.5808 | 0.3130 | 0.1950 | 0.7233 |

## Interpretation

These results only confirm that the code can execute reproducible experiments on artificial data. The synthetic generator intentionally creates relationships between several features and the outcome, so performance must not be interpreted as evidence that any modality works in real patients. Real EMS-linked data, a locked outcome definition, temporal validation, external validation, and governance approval are required before any clinical interpretation.
