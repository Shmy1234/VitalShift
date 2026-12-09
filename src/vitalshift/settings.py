from collections.abc import Mapping
from dataclasses import dataclass

from vitalshift.errors import SettingsError


@dataclass(frozen=True, slots=True)
class Settings:
    app_env: str
    log_level: str
    random_seed: int

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> "Settings":
        missing = [n for n in ("APP_ENV", "LOG_LEVEL", "RANDOM_SEED") if n not in environ]
        if missing:
            raise SettingsError(f"missing environment variables: {', '.join(missing)}")
        try:
            seed = int(environ["RANDOM_SEED"])
        except ValueError as error:
            raise SettingsError("RANDOM_SEED must be an integer") from error
        return cls(environ["APP_ENV"], environ["LOG_LEVEL"], seed)
