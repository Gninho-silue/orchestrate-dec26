"""Baseline output and validator: real files pass, injected violations are caught."""
import csv
import json

import pytest

import main as main_mod
from agent.data import DATASET_DIR
from agent.engine import get_db
from agent.validate_output import validate

SAMPLE_REQ = DATASET_DIR / "sample_marketing_requests.csv"


@pytest.fixture(scope="module")
def db():
    return get_db()


@pytest.fixture(scope="module")
def sample_baseline(tmp_path_factory):
    out = tmp_path_factory.mktemp("out") / "sample_baseline.csv"
    assert main_mod.main(["--requests", str(SAMPLE_REQ), "--out", str(out), "--no-llm"]) == 0
    return out


def _rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def test_sample_output_passes(db):
    assert validate(DATASET_DIR / "sample_output.csv", SAMPLE_REQ, db).errors == []


def test_baseline_on_samples_passes_and_matches_allocations(db, sample_baseline):
    assert b"\r\n" not in sample_baseline.read_bytes()
    rep = validate(sample_baseline, SAMPLE_REQ, db)
    assert rep.errors == [] and rep.warnings == []
    ours = {r["case_id"]: r for r in _rows(sample_baseline)}
    for exp in _rows(DATASET_DIR / "sample_output.csv"):
        got = ours[exp["case_id"]]
        assert sorted(map(_key, json.loads(got["allocations_json"]))) == \
            sorted(map(_key, json.loads(exp["allocations_json"]))), exp["case_id"]
        assert float(got["unallocated_budget_usd"]) == float(exp["unallocated_budget_usd"])


def _key(a):
    return (a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))


def _mutated(tmp_path, base, case_id, fn):
    rows = _rows(base)
    row = next(r for r in rows if r["case_id"] == case_id)
    fn(rows, row)
    out = tmp_path / "mutated.csv"
    _write(out, rows)
    return out


def _set_alloc(row, allocs, unallocated):
    row["allocations_json"] = json.dumps(allocs)
    row["unallocated_budget_usd"] = str(unallocated)


@pytest.mark.parametrize("kind,case_id,mutate", [
    ("scope_cap", "case_02", lambda rows, r: _set_alloc(r, [
        {"ad_variant_id": "ad_05", "scope": {"scope_id": "scope_54"}, "allocation_usd": 90}], 81)),
    ("allocation_eligible", "case_02", lambda rows, r: _set_alloc(r, [
        {"ad_variant_id": "ad_03", "scope": {"scope_id": "scope_35"}, "allocation_usd": 50}], 121)),
    ("ad_cap", "case_01", lambda rows, r: _set_alloc(r, [
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"},
         "allocation_usd": 70}], 110)),
    ("unallocated_arithmetic", "case_01", lambda rows, r: r.update(unallocated_budget_usd="20")),
    ("funded_pair_passes", "case_01", lambda rows, r: _set_alloc(r, [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_110"},
         "allocation_usd": 50}], 130)),
    ("json_array_of_objects", "case_01", lambda rows, r: r.update(comparisons_json='{"a":1}')),
    ("case_ids_covered", "case_01", lambda rows, r: rows.remove(r)),
    ("evidence_before_cutoff", "case_01", lambda rows, r: r.update(evidence_refs_json=json.dumps(
        [{"source_id": "secondary-report_05", "detail": "settled later"}]))),
])
def test_validator_catches(db, tmp_path, sample_baseline, kind, case_id, mutate):
    rep = validate(_mutated(tmp_path, sample_baseline, case_id, mutate), SAMPLE_REQ, db)
    assert any(e.startswith(f"[{kind}]") for e in rep.errors), rep.errors
