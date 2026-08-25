"""Typed settings loaded from the environment."""
import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    internal_api_key: str
    trusted_model_path: str


@lru_cache
def get_settings() -> Settings:
    return Settings(
        internal_api_key=os.environ.get("INTERNAL_API_KEY", ""),
        trusted_model_path=os.environ.get("TRUSTED_MODEL_PATH", "models/trusted_model.joblib"),
    )
