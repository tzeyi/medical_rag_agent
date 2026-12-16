import pytest
from langchain_core.language_models import BaseChatModel

from carecompass import llm
from carecompass.config import Settings


@pytest.fixture
def groq_settings(monkeypatch: pytest.MonkeyPatch) -> Settings:
    s = Settings(
        _env_file=None,
        llm_provider="groq",
        groq_api_key="test-key",
        answer_model="big-model",
        fast_model="small-model",
    )  # type: ignore[call-arg]
    monkeypatch.setattr(llm, "get_settings", lambda: s)  # patch where it's USED
    return s


@pytest.mark.parametrize(("kind", "expected"), [("answer", "big-model"), ("fast", "small-model")])
def test_get_chat_model_picks_model_by_kind(
    groq_settings: Settings, kind: str, expected: str
) -> None:
    model = llm.get_chat_model(kind)  # type: ignore[arg-type]
    assert isinstance(model, BaseChatModel)
    assert model.model_name == expected  # ChatGroq stores the model ID here
