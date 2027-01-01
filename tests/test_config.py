import pytest

from refinery.config import Settings, load_settings, require_api_key
from refinery.errors import ConfigError, RefineryError


def test_defaults_when_nothing_given():
    s = load_settings(env={})
    assert s == Settings()
    assert s.store == "memory"


def test_file_values_are_used(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text('store = "qdrant"\ntop_k = 10\nkeep_k = 3\nmin_score = 0.5\n')
    s = load_settings(f, env={})
    assert (s.store, s.top_k, s.keep_k, s.min_score) == ("qdrant", 10, 3, 0.5)


def test_env_overrides_file(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text("top_k = 10\nkeep_k = 3\n")
    s = load_settings(f, env={"REFINERY_TOP_K": "12", "QDRANT_URL": "http://q:6333"})
    assert s.top_k == 12
    assert s.qdrant_url == "http://q:6333"


def test_example_file_loads():
    s = load_settings("examples/config.toml", env={})
    assert s.keep_k <= s.top_k


@pytest.mark.parametrize(
    "env",
    [
        {"REFINERY_STORE": "sqlite"},
        {"REFINERY_TOP_K": "0"},
        {"REFINERY_TOP_K": "3", "REFINERY_KEEP_K": "4"},
        {"REFINERY_MIN_SCORE": "1.5"},
        {"REFINERY_TOP_K": "many"},
    ],
)
def test_bad_values_raise(env):
    with pytest.raises(ConfigError):
        load_settings(env=env)


def test_unknown_key_in_file_raises(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text("topk = 5\n")
    with pytest.raises(ConfigError, match="unknown"):
        load_settings(f, env={})


def test_missing_and_broken_file_raise(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_settings(tmp_path / "nope.toml", env={})
    bad = tmp_path / "bad.toml"
    bad.write_text("store = = 1")
    with pytest.raises(ConfigError, match="valid toml"):
        load_settings(bad, env={})


def test_api_key_is_required_and_hidden():
    s = load_settings(env={})
    with pytest.raises(ConfigError):
        require_api_key(s)
    s = load_settings(env={"GEMINI_API_KEY": "secret-value"})
    assert require_api_key(s) == "secret-value"
    assert "secret-value" not in repr(s)


def test_config_error_is_a_refinery_error():
    assert issubclass(ConfigError, RefineryError)
