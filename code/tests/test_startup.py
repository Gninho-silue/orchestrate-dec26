"""Startup: dataset lookup in both layouts, the no-key message, and enforced validation."""
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from agent import data

CODE_DIR = Path(__file__).resolve().parents[1]   # code/ in the repo, or the unpacked zip
REAL_DATASET = data.find_dataset_dir()
# Things in the code folder that are not code (present when the zip is unpacked as-is).
NOT_CODE = {"tests", "__pycache__", ".pytest_cache", "traces", "dataset", ".venv", "runs",
            ".cache", "output.csv", "output.invalid.csv", ".env"}


def _copy_dataset(dst: Path) -> Path:
    """The dataset without media/ (the --no-llm path never reads the files)."""
    shutil.copytree(REAL_DATASET, dst, ignore=shutil.ignore_patterns("media"))
    return dst


# ----------------------------------------------------------------- dataset lookup


def test_explicit_dir_wins(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "nowhere"))
    assert data.find_dataset_dir(REAL_DATASET) == REAL_DATASET.resolve()


def test_env_var_is_used(monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(REAL_DATASET))
    assert data.find_dataset_dir() == REAL_DATASET.resolve()


def test_bad_explicit_dir_fails_clearly(tmp_path, monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    with pytest.raises(data.DatasetNotFoundError) as exc:
        data.find_dataset_dir(tmp_path / "missing")
    msg = str(exc.value)
    assert "--data-dir" in msg and str(tmp_path / "missing") in msg


def test_search_order_script_folder_then_parent(tmp_path, monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    flat = tmp_path / "unzipped"            # code.zip unpacked as-is
    flat.mkdir()
    monkeypatch.setattr(data, "CODE_DIR", flat)
    _copy_dataset(flat / "dataset")
    assert data.find_dataset_dir() == (flat / "dataset").resolve()
    assert data.work_root_for(flat / "dataset") == flat

    repo = tmp_path / "repo"                # repository layout: repo/code/main.py
    (repo / "code").mkdir(parents=True)
    monkeypatch.setattr(data, "CODE_DIR", repo / "code")
    _copy_dataset(repo / "dataset")
    assert data.find_dataset_dir() == (repo / "dataset").resolve()
    assert data.work_root_for(repo / "dataset") == repo


def test_not_found_lists_every_place(tmp_path, monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    monkeypatch.setattr(data, "CODE_DIR", tmp_path / "empty" / "code")
    with pytest.raises(data.DatasetNotFoundError) as exc:
        data.find_dataset_dir()
    msg = str(exc.value)
    assert str(tmp_path / "empty" / "code" / "dataset") in msg
    assert str(tmp_path / "empty" / "dataset") in msg
    assert "--data-dir" in msg and "DATA_DIR" in msg


# ----------------------------------------------------------------- end to end, both layouts


def _run(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in __import__("os").environ.items() if k != "DATA_DIR"}
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, *args], cwd=cwd, env=env, capture_output=True,
                          text=True, encoding="utf-8", timeout=300)


@pytest.mark.parametrize("layout", ["unzipped", "repo"])
def test_entry_point_starts_in_both_layouts(tmp_path, layout):
    src = [p for p in CODE_DIR.iterdir() if p.name not in NOT_CODE]
    root = tmp_path / layout
    code = root if layout == "unzipped" else root / "code"
    code.mkdir(parents=True)
    for p in src:
        (shutil.copytree if p.is_dir() else shutil.copy2)(p, code / p.name)
    _copy_dataset(root / "dataset")
    script = "main.py" if layout == "unzipped" else "code/main.py"
    res = _run(root, script, "--no-llm", "--limit", "3")
    assert res.returncode == 0, res.stdout + res.stderr
    with open(root / "output.csv", encoding="utf-8", newline="") as fh:
        assert len(list(csv.DictReader(fh))) == 3
    assert not (tmp_path / "output.csv").exists()  # never written outside the folder


def test_missing_dataset_exits_with_message(tmp_path):
    code = tmp_path / "unzipped"
    shutil.copytree(CODE_DIR, code, ignore=shutil.ignore_patterns(*NOT_CODE))
    res = _run(code, "main.py", "--no-llm")
    assert res.returncode != 0
    assert "Traceback" not in res.stderr
    assert "dataset" in res.stderr and "--data-dir" in res.stderr


# ----------------------------------------------------------------- no-key message


def test_missing_model_message_names_no_llm(monkeypatch):
    from agent.config import load_settings
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "")
    with pytest.raises(SystemExit) as exc:
        load_settings()
    assert "--no-llm" in str(exc.value) and "--dry-run" not in str(exc.value)


# ----------------------------------------------------------------- enforced validation


def test_invalid_output_is_not_written(tmp_path, monkeypatch, capsys):
    import main as entry

    real = entry.build_row

    def broken(ev, dec=None):  # unallocated no longer equals budget minus allocations
        row, plan = real(ev, dec)
        row["unallocated_budget_usd"] = "99999"
        return row, plan

    monkeypatch.setattr(entry, "build_row", broken)
    out = tmp_path / "output.csv"
    out.write_text("previous good file\n", encoding="utf-8")
    code = entry.main(["--no-llm", "--requests",
                       str(REAL_DATASET / "sample_marketing_requests.csv"),
                       "--out", str(out), "--limit", "2"])
    assert code != 0
    assert out.read_text(encoding="utf-8") == "previous good file\n"   # untouched
    assert (tmp_path / "output.invalid.csv").exists()
    err = capsys.readouterr().err
    assert "validation failed" in err.lower() and "unallocated_arithmetic" in err


def test_valid_output_with_limit_is_written(tmp_path):
    import main as entry
    out = tmp_path / "output.csv"
    code = entry.main(["--no-llm", "--requests",
                       str(REAL_DATASET / "sample_marketing_requests.csv"),
                       "--out", str(out), "--limit", "2"])
    assert code == 0 and out.exists()
    assert not (tmp_path / "output.invalid.csv").exists()
