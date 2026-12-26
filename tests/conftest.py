import pytest

from practice_tracker.database import initialize_database


@pytest.fixture(autouse=True)
def database(tmp_path, monkeypatch):
    """Point every test at its own empty database, never the real one."""
    path = tmp_path / "practice.db"
    monkeypatch.setenv("PRACTICE_TRACKER_DB", str(path))
    initialize_database()
    return path
