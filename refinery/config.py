"""Typed settings, layered from defaults, an optional TOML file and the environment."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any, Mapping

from refinery.errors import ConfigError

STORES = ("memory", "qdrant")

# env var name for each setting
ENV_NAMES = {
    "store": "REFINERY_STORE",
    "qdrant_url": "QDRANT_URL",
    "gemini_api_key": "GEMINI_API_KEY",
    "top_k": "REFINERY_TOP_K",
    "keep_k": "REFINERY_KEEP_K",
    "min_score": "REFINERY_MIN_SCORE",
}


@dataclass(frozen=True)
class Settings:
    """Validated runtime settings."""

    store: str = "memory"
    qdrant_url: str = "http://localhost:6333"
    gemini_api_key: str | None = field(default=None, repr=False)
    top_k: int = 20
    keep_k: int = 5
    min_score: float = 0.2


def _read_file(path: Path) -> dict[str, Any]:
    # Parse the TOML settings file
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"config file not found: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"config file is not valid toml: {path}: {exc}") from exc


def _coerce(name: str, raw: Any, kind: type) -> Any:
    # Convert one raw value
    try:
        return kind(raw)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{name} must be a {kind.__name__}, got {raw!r}") from exc


def _validate(settings: Settings) -> Settings:
    # Check cross-field rules
    if settings.store not in STORES:
        raise ConfigError(f"store must be one of {', '.join(STORES)}, got {settings.store!r}")
    if settings.store == "qdrant" and not settings.qdrant_url.strip():
        raise ConfigError("qdrant_url is required when store is qdrant")
    if settings.top_k < 1:
        raise ConfigError("top_k must be at least 1")
    if not 1 <= settings.keep_k <= settings.top_k:
        raise ConfigError("keep_k must be between 1 and top_k")
    if not 0.0 <= settings.min_score <= 1.0:
        raise ConfigError("min_score must be between 0 and 1")
    return settings


def load_settings(
    path: str | Path | None = None,
    env: Mapping[str, str] | None = None,
) -> Settings:
    """Build settings: defaults, then file, then environment."""
    env = os.environ if env is None else env
    known = {f.name for f in fields(Settings)}
    values: dict[str, Any] = {}

    if path is not None:
        data = _read_file(Path(path))
        unknown = sorted(set(data) - known)
        if unknown:
            raise ConfigError(f"unknown setting(s) in config file: {', '.join(unknown)}")
        values.update(data)

    for name, env_name in ENV_NAMES.items():
        if env.get(env_name):
            values[name] = env[env_name]

    coerced: dict[str, Any] = {}
    for name, raw in values.items():
        kind = {"top_k": int, "keep_k": int, "min_score": float}.get(name, str)
        coerced[name] = _coerce(name, raw, kind)
    return _validate(Settings(**coerced))


def require_api_key(settings: Settings) -> str:
    """Return the Gemini key or fail."""
    if not settings.gemini_api_key:
        raise ConfigError("GEMINI_API_KEY is not set; export it or put it in your .env")
    return settings.gemini_api_key
