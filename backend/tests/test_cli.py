"""
ImmuCore CLI Tests
------------------
Tests for the CLI entry point.
"""

import pytest
from click.testing import CliRunner

from backend.app.cli import main


@pytest.fixture
def runner():
    return CliRunner()


# --- Test 19: CLI --help works ---
def test_cli_help(runner):
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "ImmuCore" in result.output


# --- Test 20: db-init command works ---
def test_db_init_command(runner, tmp_path, monkeypatch):
    # Redirect DB_PATH to a temp location so we don't pollute the real DB
    import backend.app.core.models as models

    original_path = models.DB_PATH
    models.DB_PATH = tmp_path / "test.db"
    # Re-create engine for the new path
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    models.engine = create_engine(
        f"sqlite:///{models.DB_PATH}", connect_args={"check_same_thread": False}
    )
    models.SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=models.engine
    )

    try:
        result = runner.invoke(main, ["db-init"])
        assert result.exit_code == 0
        assert "Database initialised" in result.output
    finally:
        # Restore original
        models.DB_PATH = original_path
