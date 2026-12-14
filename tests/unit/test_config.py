from carecompass.config import Settings


def test_settings_defaults_load() -> None:
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.retrieval_top_k >= s.rerank_top_n
    assert s.es_index_alias == "kb_current"
