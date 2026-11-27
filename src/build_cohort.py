"""Safe scaffold for joining governed tables by ambulance_episode_id.

This module does not read patient data by default. A production version must run
inside an approved secure environment and enforce the label/leakage policy.
"""
from pathlib import Path
import pandas as pd

SCHEMA_DIR = Path(__file__).parents[1] / "data" / "schema"

def read_schema(name: str) -> pd.DataFrame:
    return pd.read_csv(SCHEMA_DIR / name)

def validate_episode_key(df: pd.DataFrame) -> None:
    if "ambulance_episode_id" not in df.columns:
        raise ValueError("Missing ambulance_episode_id")

def merge_demo_tables() -> pd.DataFrame:
    """Return an empty schema-level frame; no patient data is bundled."""
    frames=[]
    for name in ["ambulance_episode.csv", "ambulance_observations.csv", "ecg_capnography.csv", "pocus.csv", "lung_sounds.csv", "point_of_care_blood.csv", "interventions.csv", "hospital_outcomes.csv"]:
        df=read_schema(name)
        validate_episode_key(df)
        frames.append(df)
    return pd.DataFrame()

if __name__ == "__main__":
    merge_demo_tables()
    print("Schema validation scaffold completed. No patient data was loaded.")
