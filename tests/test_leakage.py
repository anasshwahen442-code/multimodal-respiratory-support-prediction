"""Tests that protect the prediction-time rules in docs/statistical_analysis_plan.md."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.synth_cohort import (GROUPS, LEAK_COLUMN, MODALITY_TIME, MODEL_GROUPS, OUTCOME,  # noqa: E402
                              at_risk_cohort, available_at, feature_columns, make_cohort,
                              news2_score)
from src.timing_validator import COLUMN_TO_TABLE, LeakageError, validate_features  # noqa: E402


@pytest.fixture(scope="module")
def raw():
    return make_cohort(n=1500, seed=1)


@pytest.mark.parametrize("model", list(MODEL_GROUPS))
def test_every_model_passes_the_validator(model):
    assert validate_features(feature_columns(model))


def test_planted_leak_column_is_rejected():
    with pytest.raises(LeakageError):
        validate_features(feature_columns("M2") + [LEAK_COLUMN])


def test_unclassified_column_is_rejected():
    with pytest.raises(LeakageError):
        validate_features(feature_columns("M1") + ["brand_new_feature"])


def test_outcome_is_never_a_feature():
    for m in MODEL_GROUPS:
        assert OUTCOME not in feature_columns(m)
        assert LEAK_COLUMN not in feature_columns(m)


def test_every_feature_column_is_mapped_to_the_table():
    for cols in GROUPS.values():
        for c in cols:
            assert c in COLUMN_TO_TABLE, f"{c} has no timing-table mapping"


@pytest.mark.parametrize("T", [5, 10, 15])
def test_no_result_is_used_before_it_exists(raw, T):
    d = available_at(raw, T)
    for group, tcol in MODALITY_TIME.items():
        present = d[GROUPS[group]].notna().any(axis=1)
        assert (raw.loc[present, tcol] <= T).all(), f"{group} used after T={T}"


def test_patients_on_niv_before_T_are_excluded(raw):
    d = at_risk_cohort(raw, 10)
    assert len(d) == (raw["niv_before_T"] == 0).sum()
    assert (d["niv_before_T"] == 0).all()


def test_news2_known_values():
    normal = pd.DataFrame([{"rr": 16, "spo2": 97, "on_oxygen": 0, "sbp": 120, "hr": 70,
                            "altered_avpu": 0, "temp": 37.0}])
    sick = pd.DataFrame([{"rr": 24, "spo2": 92, "on_oxygen": 1, "sbp": 105, "hr": 112,
                          "altered_avpu": 0, "temp": 38.5}])
    assert news2_score(normal)[0] == 0
    assert news2_score(sick)[0] == 10


def test_generator_is_reproducible():
    a = make_cohort(n=200, seed=3)
    b = make_cohort(n=200, seed=3)
    pd.testing.assert_frame_equal(a, b)


def test_event_rate_is_plausible(raw):
    rate = raw[OUTCOME].mean()
    assert 0.05 < rate < 0.30


# ---------------------------------------------------------------------------
# Guards on the timing table itself, so a leak cannot be allowed by editing a cell
# ---------------------------------------------------------------------------
from src.timing_validator import load_table  # noqa: E402

BLOCKED = {"excluded", "outcome", "secondary outcome only"}
ALLOWED_USE = {"M0 only", "M1+", "M2+", "M3+", "M4+", "M5+", "M6"} | BLOCKED


def test_table_values_are_valid_and_unique():
    t = load_table()
    assert t.index.is_unique
    assert set(t["available_by_T"]) <= {"yes", "no", "conditional"}
    assert set(t["use"]) <= ALLOWED_USE


def test_unavailable_variables_are_never_usable():
    t = load_table()
    assert t.loc[t["available_by_T"] == "no", "use"].isin(BLOCKED).all()


def test_outcome_rows_are_never_available():
    t = load_table()
    assert (t.loc[t["use"].isin({"outcome", "secondary outcome only"}), "available_by_T"] == "no").all()


def test_interventions_are_never_unconditionally_available():
    t = load_table()
    assert not (t[t["group"] == "interventions"]["available_by_T"] == "yes").any()


# ---------------------------------------------------------------------------
# Negative controls and scenario switches
# ---------------------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_protocol_models as rpm  # noqa: E402


def test_shuffled_outcome_gives_chance_level_discrimination():
    rpm.FAST = True
    d = at_risk_cohort(make_cohort(n=1500, seed=2), 10)
    y = pd.Series(np.random.default_rng(0).permutation(d[OUTCOME].values))
    p = rpm.cv_predict(d[feature_columns("M3")], y)
    auc = rpm.roc_auc_score(y, p)
    assert 0.45 < auc < 0.55, auc


def test_null_scenario_removes_ecg_and_capnography_signal():
    null = make_cohort(n=3000, seed=4, null_ecg_capno=True)
    real = make_cohort(n=3000, seed=4)
    r_null = abs(null[["etco2", OUTCOME]].dropna().corr().iloc[0, 1])
    r_real = abs(real[["etco2", OUTCOME]].dropna().corr().iloc[0, 1])
    assert r_null < 0.08 and r_real > 0.10, (r_null, r_real)


def test_device_shift_moves_etco2_at_site_4_only():
    a = make_cohort(n=3000, seed=5, device_shift=0.0)
    b = make_cohort(n=3000, seed=5, device_shift=10.0)
    d4 = (b.loc[b.site_id == 4, "etco2"].mean() - a.loc[a.site_id == 4, "etco2"].mean())
    d1 = (b.loc[b.site_id == 1, "etco2"].mean() - a.loc[a.site_id == 1, "etco2"].mean())
    assert d4 > 5 and abs(d1) < 1e-9


def test_news2_scale2_does_not_penalise_target_range_saturation():
    row = pd.DataFrame([{"rr": 16, "spo2": 90, "on_oxygen": 0, "sbp": 120, "hr": 70,
                         "altered_avpu": 0, "temp": 37.0}])
    assert news2_score(row)[0] == 3                              # Scale 1: SpO2 90% scores 3
    assert news2_score(row, scale2=np.array([True]))[0] == 0     # Scale 2: 88-92% scores 0
    hyper = row.assign(spo2=97, on_oxygen=1)
    assert news2_score(hyper, scale2=np.array([True]))[0] == 5   # on oxygen and >=97%: 3 + 2
