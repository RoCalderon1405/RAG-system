import importlib.util
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

import app.config
from app.config import Settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("ENVIRONMENT", raising=False)


@pytest.mark.unit
def test_settings_defaults() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "RAG System"
    assert settings.environment == "local"


@pytest.mark.unit
@pytest.mark.parametrize("value", ["ci", "production"])
def test_environment_variable_overrides_default(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("ENVIRONMENT", value)

    assert Settings(_env_file=None).environment == value


@pytest.mark.unit
def test_invalid_environment_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "staging")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def load_settings_from(root: Path) -> Any:
    """Load a copy of config.py under `root`, so it looks for .env files there."""
    copy = root / "backend" / "app" / "config.py"
    copy.parent.mkdir(parents=True)
    copy.write_text(Path(app.config.__file__).read_text(encoding="utf-8"), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("config_copy", copy)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Settings()


@pytest.mark.unit
def test_root_env_file_is_loaded_and_unknown_variables_are_ignored(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("ENVIRONMENT=ci\nPOSTGRES_USER=dummy\n")

    assert load_settings_from(tmp_path).environment == "ci"


@pytest.mark.unit
def test_backend_env_file_wins_over_root(tmp_path: Path) -> None:
    (tmp_path / "backend").mkdir()
    (tmp_path / ".env").write_text("ENVIRONMENT=ci\n")
    (tmp_path / "backend" / ".env").write_text("ENVIRONMENT=production\n")

    assert load_settings_from(tmp_path).environment == "production"
