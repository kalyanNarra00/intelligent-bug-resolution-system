# tests/test_config.py
from ibrs.config import Settings


def test_settings_defaults():
    settings = Settings(ANTHROPIC_API_KEY="test-key")
    assert settings.ANTHROPIC_API_KEY == "test-key"
    assert settings.LLM_MODEL == "claude-sonnet-4-6"
    assert settings.APP_PORT == 8000
    assert settings.LOG_LEVEL == "info"
