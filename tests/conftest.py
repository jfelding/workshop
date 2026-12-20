import pytest


@pytest.fixture(autouse=True)
def _no_bambu_studio_tables(tmp_path_factory, monkeypatch):
    """Tests never read this machine's Bambu Studio HMS tables: they point BAMBU_HMS_DIR at an empty folder."""
    monkeypatch.setenv("BAMBU_HMS_DIR", str(tmp_path_factory.mktemp("no-hms-tables")))
