from pathlib import Path

import pytest

from olist import config

REPO = Path(__file__).resolve().parents[1]


def test_zip_file_is_accepted(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    (tmp_path / "olist_geolocation_dataset.csv.zip").write_bytes(b"placeholder")
    assert config.data_file("geolocation").name.endswith(".csv.zip")


def test_missing_file_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    with pytest.raises(FileNotFoundError):
        config.data_file("orders")


def test_missing_files_lists_all_nine(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    assert len(config.missing_files()) == 9


def test_no_hardcoded_user_paths():
    files = list(REPO.glob("*.py")) + list((REPO / "olist").glob("*.py")) + list((REPO / "tests").glob("*.py"))
    offenders = [
        path.name
        for path in files
        if "C:\\Users" in path.read_text(encoding="utf-8")
        or "Documents\\dataet" in path.read_text(encoding="utf-8")
    ]
    assert offenders == []
