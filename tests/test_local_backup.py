import re
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi.testclient import TestClient

from epms.api import create_app


def test_local_backups_capture_committed_changes_and_respect_exit_choice(tmp_path):
    db_path = tmp_path / "data" / "epms.db"
    folder = db_path.parent / "backup"
    app = create_app(db_path)
    stopped = []
    app.state.shutdown = lambda: stopped.append(len(list(folder.glob("*.db"))))
    headers = {"x-epms-token": app.state.token}

    try:
        with TestClient(app, headers=headers) as client, closing(sqlite3.connect(db_path)) as source:
            source.execute("CREATE TABLE backup_probe (value TEXT)")
            source.execute("INSERT INTO backup_probe VALUES ('first')")
            source.commit()
            assert db_path.with_suffix(".db-wal").stat().st_size > 0

            first = Path(client.post("/api/backup").raise_for_status().json()["path"])
            assert first.parent == folder
            assert re.fullmatch(r"epms_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_\d{6}\.db", first.name)

            source.execute("INSERT INTO backup_probe VALUES ('second')")
            source.commit()
            client.post("/api/shutdown", json={"backup": True}).raise_for_status()
            second, = set(folder.iterdir()) - {first}
            client.post("/api/shutdown", json={"backup": False}).raise_for_status()
            assert stopped == [2, 2]
            assert set(folder.iterdir()) == {first, second}

            for path, rows in ((first, [("first",)]), (second, [("first",), ("second",)])):
                with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)) as backup:
                    assert backup.execute("PRAGMA integrity_check").fetchone() == ("ok",)
                    assert backup.execute("SELECT value FROM backup_probe ORDER BY rowid").fetchall() == rows
    finally:
        app.state.db.dispose()


def test_exit_backup_failure_keeps_app_running(tmp_path):
    app = create_app(tmp_path / "epms.db")
    (tmp_path / "backup").touch()
    stopped = []
    app.state.shutdown = lambda: stopped.append(True)

    try:
        with TestClient(app, headers={"x-epms-token": app.state.token}) as client:
            assert client.post("/api/backup").status_code == 500
            assert client.post("/api/shutdown", json={"backup": True}).status_code == 500
            assert not stopped
            client.post("/api/shutdown", json={"backup": False}).raise_for_status()
            assert stopped == [True]
    finally:
        app.state.db.dispose()
