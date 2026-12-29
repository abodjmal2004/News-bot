"""Tests for the command line interface (no bot token or network required)."""

import subprocess
import sys
from pathlib import Path

import pytest

import newsbot
from newsbot import app


@pytest.fixture(autouse=True)
def isolated_cwd(tmp_path, monkeypatch):
    """Run every test in an empty directory so no bot.log is written."""
    monkeypatch.chdir(tmp_path)
    for name in ("BOT_TOKEN", "ADMIN_USER_ID", "DB_PATH"):
        monkeypatch.delenv(name, raising=False)


def test_dry_run_prints_unique_headlines_without_publishing(tmp_path, monkeypatch, capsys):
    from newsbot.utils import hash_news

    def unexpected(*args, **kwargs):
        pytest.fail("dry run must not access storage or start Telegram")

    class Feed:
        status_code = 200

        def json(self):
            return {"data": {"tvBreakingNews": [{"text": "First"}, {"text": "First"}, {"text": "Second"}]}}

    monkeypatch.setattr(app.requests, "post", lambda *args, **kwargs: Feed())
    monkeypatch.setattr(app.sqlite3, "connect", unexpected)
    monkeypatch.setattr(app, "main", unexpected)
    assert newsbot.run(["--dry-run"]) == 0
    assert capsys.readouterr().out.splitlines() == [f"{hash_news(t)}  {t}" for t in ("First", "Second")]
    assert not list(tmp_path.iterdir())


def test_package_exposes_version_and_run():
    assert newsbot.__version__ == "1.1.0"
    assert callable(newsbot.run)
    assert app.__version__ == newsbot.__version__


def test_help_exits_zero_without_token(capsys):
    with pytest.raises(SystemExit) as excinfo:
        newsbot.run(["--help"])
    assert excinfo.value.code == 0
    output = capsys.readouterr().out
    assert "newsbot" in output
    assert "--token" in output
    assert "--admin-id" in output


def test_version_flag(capsys):
    with pytest.raises(SystemExit) as excinfo:
        newsbot.run(["--version"])
    assert excinfo.value.code == 0
    assert newsbot.__version__ in capsys.readouterr().out


def test_missing_token_fails_with_usage_error(capsys):
    with pytest.raises(SystemExit) as excinfo:
        newsbot.run(["--log-file", ""])
    assert excinfo.value.code == 2
    assert "bot token is required" in capsys.readouterr().err


def test_invalid_admin_id_returns_error_code(capsys):
    with pytest.raises(SystemExit):
        newsbot.run(["--admin-id", "not-a-number"])
    # argparse rejects a non-integer value before touching the environment.
    assert "invalid int value" in capsys.readouterr().err


def test_parser_defaults():
    args = app.build_parser().parse_args([])
    assert args.env_file == ".env"
    assert args.log_level == "INFO"
    assert args.token is None
    assert args.admin_id is None
    assert args.db_path is None


def test_module_entry_point_runs_without_token():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "newsbot", "--log-file", ""],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=root,
    )
    assert result.returncode == 2
    assert "bot token is required" in result.stderr


def test_legacy_root_script_still_imports():
    root = Path(__file__).resolve().parents[1]
    source = (root / "main_bot.py").read_text(encoding="utf-8")
    assert "from newsbot import run" in source
