from carecompass.guardrails.safety import detect_emergency


def test_detects_emergency() -> None:
    assert detect_emergency("My dad has slurred speech") == "stroke"
    assert detect_emergency("I'm suicidal") == "self_harm"


def test_ignores_normal_question() -> None:
    assert detect_emergency("What are the clinic opening hours?") is None
