"""The evaluator passes the worked sample plans and agrees with them on every field."""
import csv
import importlib.util
from pathlib import Path

from agent.engine import Case, get_db

from agent.data import find_dataset_dir

CODE_DIR = Path(__file__).resolve().parents[1]   # code/ in the repo, or the unpacked zip
DATASET = find_dataset_dir()
spec = importlib.util.spec_from_file_location("evaluator", CODE_DIR / "evaluation" / "main.py")
evaluator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluator)


def test_reference_plans_pass_and_agree():
    sample = DATASET / "sample_output.csv"
    with open(DATASET / "sample_marketing_requests.csv", encoding="utf-8") as fh:
        reqs = list(csv.DictReader(fh))
    with open(sample, encoding="utf-8") as fh:
        rows = {r["case_id"]: r for r in csv.DictReader(fh)}
    db = get_db()
    verdicts = [evaluator.evaluate_case(db, rows[r["case_id"]], Case.from_row(r), None)["verdict"]
                for r in reqs]
    assert verdicts == ["PASS"] * len(reqs)
    tally, diffs = evaluator.agreement(rows, sample)
    assert diffs == [] and tally["allocations"] == tally["cases"] == len(reqs)


def test_wrong_metric_value_fails():
    with open(DATASET / "sample_marketing_requests.csv", encoding="utf-8") as fh:
        req = next(r for r in csv.DictReader(fh) if r["case_id"] == "case_01")
    with open(DATASET / "sample_output.csv", encoding="utf-8") as fh:
        row = next(r for r in csv.DictReader(fh) if r["case_id"] == "case_01")
    row = dict(row, decision_metrics_json=row["decision_metrics_json"].replace(
        '"value":9', '"value":7', 1))
    res = evaluator.evaluate_case(get_db(), row, Case.from_row(req), None)
    assert res["axes"]["reasoning"].level == "FAIL"
