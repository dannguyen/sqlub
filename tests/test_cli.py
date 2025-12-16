from click.testing import CliRunner
from sqlub.cli import cli
import os
from sqlub.core import run_fix, run_lint


def test_cli_help():
    runner = CliRunner(mix_stderr=False)
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "sqlub" in result.output


def test_fix_command(tmp_path):
    runner = CliRunner(mix_stderr=False)
    sql_file = tmp_path / "test.sql"
    sql_file.write_text("SELECT * FROM table", encoding="utf-8")

    result = runner.invoke(cli, ["fix", str(tmp_path)], catch_exceptions=False)
    assert result.exit_code == 0
    # Check output contains the status message (now stdout)
    assert (
        "test.sql - fixed" in result.output or "test.sql - unchanged" in result.output
    )


def test_default_command_invocation(tmp_path):
    # Test that 'sqlub .' invokes 'fix .'
    runner = CliRunner(mix_stderr=False)
    sql_file = tmp_path / "test.sql"
    sql_file.write_text("SELECT * FROM table", encoding="utf-8")

    result = runner.invoke(cli, [str(tmp_path)], catch_exceptions=False)
    assert result.exit_code == 0
    assert (
        "test.sql - fixed" in result.output or "test.sql - unchanged" in result.output
    )


def test_fix_command_with_config(tmp_path):
    runner = CliRunner(mix_stderr=False)
    # Create a dummy SQL file
    sql_file = tmp_path / "test_config.sql"
    sql_file.write_text("SELECT a, b FROM t", encoding="utf-8")

    # Create a custom config file that sets tab_space_size to 4
    config_file = tmp_path / "custom_sqlub.config.toml"
    config_file.write_text(
        """
[formatting]
max_line_length = 80
tab_space_size = 4
""",
        encoding="utf-8",
    )

    # Run fix with the custom config
    result = runner.invoke(
        cli,
        ["fix", str(sql_file), "--config", str(config_file)],
        catch_exceptions=False,
    )
    assert result.exit_code == 0
    assert "test_config.sql - fixed" in result.output  # Now stdout

    # Read the fixed file and assert indentation
    fixed_content = sql_file.read_text(encoding="utf-8")
    assert "SELECT\n    a\n    , b\nFROM t\n" == fixed_content


def test_lint_command_with_config(tmp_path):
    runner = CliRunner(mix_stderr=False)
    # Create a dummy SQL file
    sql_file = tmp_path / "test_lint_config.sql"
    sql_file.write_text("SELECT a, b FROM t", encoding="utf-8")

    # Create a custom config file that sets tab_space_size to 4
    config_file = tmp_path / "custom_lint_sqlub.config.toml"
    config_file.write_text(
        """
[formatting]
max_line_length = 80
tab_space_size = 4
""",
        encoding="utf-8",
    )

    # Run lint with the custom config
    result = runner.invoke(
        cli,
        ["lint", str(sql_file), "--config", str(config_file)],
        catch_exceptions=False,
    )
    assert result.exit_code == 0
    # Lint now prints filename to stderr as per spec
    assert "test_lint_config.sql" in result.stderr

    # Assert the formatted content in stdout.
    expected_output = "SELECT\n    a\n    , b\nFROM t\n\n"
    assert expected_output == result.output


def test_fix_stdin():
    sql_content = "SELECT a, b FROM t"
    expected_fixed_content = "SELECT\n  a\n  , b\nFROM t\n"  # Default config with leading commas and 2 space indent

    fixed_content = run_fix(
        path=None, sql_content=sql_content, config_path=None, quiet=False
    )
    assert fixed_content == expected_fixed_content


def test_lint_stdin():
    sql_content = "SELECT a, b FROM t"
    expected_linted_content = "SELECT\n  a\n  , b\nFROM t\n"  # Default config with leading commas and 2 space indent

    linted_content = run_lint(
        path=None, sql_content=sql_content, config_path=None, quiet=False
    )
    assert linted_content == expected_linted_content
