import pytest
from app.config import load_settings

def test_paid_model_rejected(monkeypatch):
    monkeypatch.setenv("FREE_MODELS", "provider/model")
    monkeypatch.setenv("DEFAULT_MODEL", "provider/model")
    with pytest.raises(RuntimeError):
        load_settings()

def test_default_must_be_allowlisted(monkeypatch):
    monkeypatch.setenv("FREE_MODELS", "openrouter/free")
    monkeypatch.setenv("DEFAULT_MODEL", "provider/model:free")
    with pytest.raises(RuntimeError):
        load_settings()
