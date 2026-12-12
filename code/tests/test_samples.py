"""The deterministic rules must reproduce every sample worked plan exactly."""
import pytest

from ablate import ablate
from repro import check_samples, load_db


@pytest.fixture(scope="module")
def db():
    return load_db()


def test_repro_matches_all_37_samples(db):
    results = check_samples(db)
    assert len(results) == 37
    failed = [(r["case_id"], r["expected"], r["got"], r["metric_diffs"], r["missing"])
              for r in results if not r["ok"]]
    assert failed == []


def test_ablation_baseline_clean_and_rules_have_proving_cases(db):
    broken = ablate(db)
    assert broken["baseline"] == []
    assert "case_12" in broken["net_value rank by total"]
    assert {"case_16", "case_26", "case_35"} <= set(broken["no ad_limits"])
    assert "case_02" in broken["include ineligible scopes"]
    assert "case_01" in broken["report cutoff strict <"]
