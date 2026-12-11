import pytest

from vitalshift.errors import SettingsError
from vitalshift.settings import Settings


def test_settings_read_the_environment_mapping() -> None:
    settings = Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "42"})
    assert settings.random_seed == 42
    assert settings.app_env == "test"
    assert settings.log_level == "info"


def test_settings_accept_zero_negative_seed_and_extra_keys() -> None:
    zero = Settings.from_env(
        {"APP_ENV": "dev", "LOG_LEVEL": "debug", "RANDOM_SEED": "0", "EXTRA": "ignored"}
    )
    neg = Settings.from_env({"APP_ENV": "dev", "LOG_LEVEL": "debug", "RANDOM_SEED": "-7"})
    assert zero.random_seed == 0
    assert neg.random_seed == -7


def test_missing_variable_fails_fast() -> None:
    with pytest.raises(SettingsError, match="RANDOM_SEED"):
        Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info"})


def test_multiple_missing_variables_are_all_listed() -> None:
    with pytest.raises(SettingsError) as exc:
        Settings.from_env({})
    message = str(exc.value)
    assert "APP_ENV" in message
    assert "LOG_LEVEL" in message
    assert "RANDOM_SEED" in message


def test_non_integer_seed_fails_fast() -> None:
    with pytest.raises(SettingsError):
        Settings.from_env({"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "x"})
