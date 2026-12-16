import pytest
from pydantic import ValidationError

from carecompass.config import Settings


def test_settings_load_from_values() -> None:
    s = Settings(_env_file=None, answer_model="big", fast_model="small")  # type: ignore[call-arg]
    assert s.answer_model == "big"
    assert s.retrieval_top_k >= s.rerank_top_n


def test_missing_model_fails_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANSWER_MODEL", raising=False)
    monkeypatch.delenv("FAST_MODEL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_env_var_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANSWER_MODEL", "from-env")
    monkeypatch.setenv("FAST_MODEL", "x")
    assert Settings(_env_file=None).answer_model == "from-env"  # type: ignore[call-arg]
