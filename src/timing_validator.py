"""Reject any model feature that the predictor timing table does not allow.

A column is allowed only if docs/predictor_timing_table.csv lists it with
available_by_T in {yes, conditional} and a `use` that is not excluded/outcome.
Columns missing from the mapping below are rejected too, so a new feature can
never enter a model without being classified first.
"""
from pathlib import Path
import pandas as pd

TABLE_PATH = Path(__file__).resolve().parents[1] / "docs" / "predictor_timing_table.csv"

# model column -> variable name in predictor_timing_table.csv
COLUMN_TO_TABLE = {
    "age": "age", "male": "sex", "spo2": "SpO2 first reading",
    "on_oxygen": "oxygen device", "rr": "respiratory rate", "hr": "heart rate",
    "sbp": "systolic blood pressure", "temp": "temperature",
    "altered_avpu": "AVPU or GCS", "work_of_breathing": "work of breathing",
    "accessory_muscle": "accessory muscle use",
    "copd": "COPD", "asthma": "asthma", "heart_failure": "heart failure",
    "prior_niv": "previous NIV or intubation", "home_oxygen": "home oxygen",
    "smoker": "smoking status", "prior_icu": "previous ICU admission",
    "oxygen_before_T": "oxygen therapy given before T",
    "bronchodilator_before_T": "bronchodilator given before T",
    "steroid_before_T": "steroid given before T",
    "ecg_rate": "ECG heart rate", "arrhythmia": "ECG rhythm",
    "st_change": "ECG ischaemia features",
    "etco2": "EtCO2 first value", "capno_obstructive": "capnography waveform pattern",
    "b_lines": "B-lines", "lung_sliding_absent": "lung sliding absent",
    "pleural_effusion": "pleural effusion", "consolidation": "consolidation",
    "lv_reduced": "LV function category", "ivc_plethoric": "IVC assessment",
    "wheeze": "wheeze", "crackles": "crackles",
    "diminished_air_entry": "diminished air entry", "silent_chest": "silent chest",
    "ph": "point-of-care pH", "pco2": "point-of-care PCO2",
    "lactate": "point-of-care lactate", "hco3": "point-of-care HCO3",
    "news2": "NEWS2 score",
    # Known leaking column, kept in the map so the table (not the map) rejects it
    "leak_niv_after_T": "NIV or CPAP or BiPAP after T",
}

BLOCKED_USE = {"excluded", "outcome", "secondary outcome only"}


class LeakageError(ValueError):
    """Raised when a feature is not allowed at the prediction time."""


def load_table(path=TABLE_PATH):
    return pd.read_csv(path).set_index("variable")


def validate_features(columns, table=None):
    table = load_table() if table is None else table
    problems = []
    for col in columns:
        name = COLUMN_TO_TABLE.get(col)
        if name is None:
            problems.append(f"{col}: not classified in the timing table mapping")
            continue
        if name not in table.index:
            problems.append(f"{col}: '{name}' is missing from predictor_timing_table.csv")
            continue
        row = table.loc[name]
        if row["available_by_T"] == "no":
            problems.append(f"{col}: '{name}' is not available by the prediction time")
        elif row["use"] in BLOCKED_USE:
            problems.append(f"{col}: '{name}' is marked '{row['use']}'")
    if problems:
        raise LeakageError("Leakage check failed:\n  " + "\n  ".join(problems))
    return True
