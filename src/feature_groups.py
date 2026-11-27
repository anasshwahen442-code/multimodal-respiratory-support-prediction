"""Feature groups for the multimodal research prototype."""
FEATURE_GROUPS = {
    "history": ["copd", "asthma", "heart_failure", "prior_niv", "prior_intubation", "home_oxygen"],
    "structured": ["spo2", "fio2", "oxygen_flow_lpm", "respiratory_rate", "heart_rate", "sbp", "dbp", "gcs"],
    "ecg_capnography": ["ecg_rhythm", "etco2_mmHg", "capno_respiratory_rate", "waveform_quality"],
    "pocus": ["lung_sliding", "b_lines_category", "pleural_effusion", "consolidation", "pneumothorax_suspected", "lv_function_category"],
    "lung_sounds": ["wheeze", "crackles", "diminished_air_entry", "stridor", "recording_quality"],
    "blood_gas": ["sample_type", "ph", "pco2_mmHg", "po2_mmHg", "hco3_mmol_l", "base_excess", "lactate_mmol_l"],
}
