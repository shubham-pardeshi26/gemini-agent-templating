import importlib

import shared.config


def test_gemini_api_key_loaded(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "abc-123")
    reloaded = importlib.reload(shared.config)
    assert reloaded.GEMINI_API_KEY == "abc-123"


def test_offline_flag_default_false(monkeypatch):
    monkeypatch.delenv("GOOGLE_SEARCH_OFFLINE", raising=False)
    reloaded = importlib.reload(shared.config)
    assert reloaded.GOOGLE_SEARCH_OFFLINE is False


def test_offline_flag_true_when_set(monkeypatch):
    monkeypatch.setenv("GOOGLE_SEARCH_OFFLINE", "1")
    reloaded = importlib.reload(shared.config)
    assert reloaded.GOOGLE_SEARCH_OFFLINE is True
