import pytest

from vitalshift.errors import SettingsError
from vitalshift.settings import Settings


def test_settings_read_the_environment_mapping() -> None:
    settings = Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "42"})
    assert settings.random_seed == 42
    assert settings.app_env == "test"


def test_missing_variable_fails_fast() -> None:
    with pytest.raises(SettingsError):
        Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info"})


def test_non_integer_seed_fails_fast() -> None:
    with pytest.raises(SettingsError):
        Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "x"})
