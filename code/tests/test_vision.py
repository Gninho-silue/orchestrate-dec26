"""Vision describe step, offline: fake responder, temporary cache, no API calls."""
import pytest

from agent import vision
from agent.usage import UsageLedger


@pytest.fixture
def tmp_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(vision, "CACHE_DIR", tmp_path / "vision")
    return tmp_path


def test_describe_once_then_cache(tmp_cache):
    calls = []

    def fake(uri):
        calls.append(uri[:30])
        return "A dresser anchored to a wall; text: 'Get your free kit'.", 900, 40
    usage = UsageLedger("t", root=tmp_cache)
    vc = vision.VisionClient(responder=fake, usage=usage)
    mp = vision.image_paths()[0]
    first = vc.describe(mp)
    second = vc.describe(mp)
    assert len(calls) == 1 and calls[0].startswith("data:image/jpeg;base64,")
    assert first["description"] == second["description"]
    assert [r["cached"] for r in usage.records] == [False, True]
    assert vision.load_descriptions()[mp].startswith("A dresser")


def test_dry_run_makes_no_calls(tmp_cache, capsys, monkeypatch):
    monkeypatch.setattr(vision, "VisionClient", lambda *a, **k: pytest.fail("no client in dry run"))
    assert vision.main([]) == 0
    assert "dry run" in capsys.readouterr().out


def test_empty_answer_is_not_cached(tmp_cache):
    vc = vision.VisionClient(responder=lambda uri: ("", 288, 3000))
    mp = vision.image_paths()[0]
    with pytest.raises(RuntimeError):
        vc.describe(mp)
    assert vision.cached(mp) is None
