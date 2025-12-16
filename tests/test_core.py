import os
from pathlib import Path
from sqlub.core import load_config, get_files, process_file_content
from sqlfluff.core import FluffConfig


def test_load_config_default():
    # Should return FluffConfig with defaults
    cfg = load_config()
    assert isinstance(cfg, FluffConfig)
    assert cfg.get("dialect") == "ansi"
    # Check one of the hardcoded defaults
    assert cfg.get("max_line_length") == 80


def test_load_config_custom(tmp_path):
    config_file = tmp_path / "sqlub.config.toml"
    content = """
    [formatting]
    max_line_length = 100
    tab_space_size = 4
    """
    config_file.write_text(content, encoding="utf-8")

    cfg = load_config(str(config_file))
    assert cfg.get("max_line_length") == 100
    # Indentation check
    assert cfg.get("tab_space_size", section="indentation") == 4


def test_get_files(tmp_path):
    d = tmp_path / "subdir"
    d.mkdir()
    (d / "test1.sql").touch()
    (d / "test2.txt").touch()
    (tmp_path / "test3.sql").touch()

    files = get_files(str(tmp_path))
    assert len(files) == 2
    names = sorted([f.name for f in files])
    assert names == ["test1.sql", "test3.sql"]


def test_process_file_content():
    sql = "select * from  table"
    # Basic ANSI config
    cfg = FluffConfig(overrides={"dialect": "ansi"})

    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".sql", mode="w", delete=False) as tmp:
        tmp.write(sql)
        tmp_path = tmp.name
        tmp.close()

        try:
            status, result = process_file_content(
                file_path=Path(tmp_path), raw_sql_content=None, fluff_config=cfg
            )
            assert status == "success"
            # Check if it formatted (removed extra space)
            # Note: formatting depends on rules, but sqlfluff defaults usually fix spacing.
            assert "from table" in result
        finally:
            os.remove(tmp_path)
