import sys
import configparser
import io
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

try:
    import tomllib
except ImportError:
    import tomli as tomllib

import sqlfluff
from sqlfluff.core import FluffConfig
import click

DEFAULT_CONFIG_FILE = "sqlub.config.toml"

# Opinionated defaults from examples/config/example.sqlfluff
DEFAULT_SQLFLUFF_CONFIG = """
[sqlfluff]
dialect = ansi
nocolor = False
templater = jinja
verbose = 0
fix_even_unparsable = False
max_line_length = 80
output_line_length = 80
runaway_limit = 10
rules = all

[sqlfluff:indentation]
tab_space_size = 2

[sqlfluff:layout:type:binary_operator]
line_position = leading

[sqlfluff:layout:type:comparison_operator]
line_position = leading

[sqlfluff:layout:type:comma]
line_position = leading

[sqlfluff:layout:type:select_clause]
line_position = leading

[sqlfluff:layout:type:from_clause]
line_position = alone

[sqlfluff:layout:type:from_expression]
line_position = leading

[sqlfluff:layout:type:from_expression_element]
line_position = leading

[sqlfluff:layout:type:groupby_clause]
line_position = alone

[sqlfluff:layout:type:having_clause]
line_position = alone

[sqlfluff:layout:type:join_clause]
line_position = alone

[sqlfluff:layout:type:limit_clause]
line_position = alone

[sqlfluff:layout:type:orderby_clause]
line_position = leading

[sqlfluff:layout:type:where_clause]
line_position = alone:strict

[sqlfluff:layout:type:common_table_expression]
spacing_within = single:inline

[sqlfluff:rules:ambiguous.join]
fully_qualify_join_types = both

[sqlfluff:rules:aliasing.table]
aliasing = explicit

[sqlfluff:rules:aliasing.column]
aliasing = explicit

[sqlfluff:rules:ambiguous.column_references]
group_by_and_order_by_style = explicit

[sqlfluff:rules:capitalisation.functions]
extended_capitalisation_policy = consistent
ignore_words = None
ignore_words_regex = None

[sqlfluff:rules:capitalisation.identifiers]
extended_capitalisation_policy = consistent
ignore_words = None
ignore_words_regex = None

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = upper
ignore_words = None
ignore_words_regex = None

[sqlfluff:rules:capitalisation.literals]
capitalisation_policy = upper
ignore_words = None
ignore_words_regex = None

[sqlfluff:rules:capitalisation.types]
capitalisation_policy = upper

[sqlfluff:rules:convention.select_trailing_comma]
select_clause_trailing_comma = forbid

[sqlfluff:rules:layout.long_lines]
ignore_comment_lines = False
ignore_comment_clauses = False

[sqlfluff:rules:layout.select_targets]
wildcard_policy = single

[sqlfluff:rules:layout.select_modifiers]

[sqlfluff:rules:references.from]
force_enable = False

[sqlfluff:rules:references.keywords]
unquoted_identifiers_policy = aliases
quoted_identifiers_policy = none
ignore_words = None
ignore_words_regex = None
"""


def load_config(config_path: Optional[str] = None) -> FluffConfig:
    """
    Load sqlub configuration and return a FluffConfig object.
    Merges opinionated defaults with user settings.
    """
    # 1. Parse the opinionated defaults
    parser = configparser.ConfigParser()
    parser.read_string(DEFAULT_SQLFLUFF_CONFIG)

    # 2. Determine user config path
    if config_path:
        path = Path(config_path)
    else:
        path = Path(DEFAULT_CONFIG_FILE)

    # 3. Load user config if it exists
    user_config = {}
    if path.exists():
        with open(path, "rb") as f:
            try:
                user_config = tomllib.load(f)
            except Exception as e:
                click.echo(f"Warning: Failed to parse {path}: {e}", err=True)
    elif config_path:
        # If user explicitly provided a path that doesn't exist, raise error
        raise FileNotFoundError(f"Config file not found: {config_path}")

    # 4. Update parser with user settings
    if "formatting" in user_config:
        fmt = user_config["formatting"]

        # Mapping rules
        if "max_line_length" in fmt:
            # Update [sqlfluff] max_line_length
            if not parser.has_section("sqlfluff"):
                parser.add_section("sqlfluff")
            parser.set("sqlfluff", "max_line_length", str(fmt["max_line_length"]))
            # Update output_line_length to match, as is typical
            parser.set("sqlfluff", "output_line_length", str(fmt["max_line_length"]))

        if "tab_space_size" in fmt:
            # Update [sqlfluff:indentation] tab_space_size
            section = "sqlfluff:indentation"
            if not parser.has_section(section):
                parser.add_section(section)
            parser.set(section, "tab_space_size", str(fmt["tab_space_size"]))
            parser.set(section, "indent_unit", "space")

    # 5. Export back to INI string
    output = io.StringIO()
    parser.write(output)
    config_string = output.getvalue()

    # 6. Create and return FluffConfig
    return FluffConfig.from_string(config_string)


def get_files(path: str) -> List[Path]:
    """
    Recursively find .sql files in the given path.
    """
    p = Path(path)
    if not p.exists():
        return []

    if p.is_file():
        return [p] if p.suffix == ".sql" else []

    files = []
    if p.is_dir():
        for item in p.rglob("*.sql"):
            if item.is_file():
                files.append(item)
    return sorted(files)


def process_file_content(
    file_path: Optional[Path], raw_sql_content: Optional[str], fluff_config: FluffConfig
) -> Tuple[str, str]:
    """
    Process a single file's content or provided raw SQL content.
    Returns (status, content/error_message)
    Status: 'success', 'error'
    """
    raw_sql = None
    if raw_sql_content is not None:
        raw_sql = raw_sql_content
    elif file_path is not None:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                raw_sql = f.read()
        except Exception as e:
            return "error", str(e)
    else:
        return "error", "No file path or raw SQL content provided."

    try:
        fixed_sql = sqlfluff.fix(raw_sql, config=fluff_config)
        return "success", fixed_sql
    except Exception as e:
        return "error", str(e)


def run_fix(
    path: Optional[str] = None,
    sql_content: Optional[str] = None,
    config_path: str = None,
    quiet: bool = False,
) -> Optional[str]:
    """
    Fix SQL files in the given path or content from stdin.
    Returns the fixed SQL content if sql_content is provided, else None.
    """
    try:
        cfg = load_config(config_path)
    except Exception as e:
        click.echo(f"Error loading config: {e}", err=True)
        return None

    if sql_content:
        status, result = process_file_content(
            file_path=None, raw_sql_content=sql_content, fluff_config=cfg
        )
        if status == "success":
            return result
        else:
            if not quiet:
                click.echo(f"Error processing stdin: {result}", err=True)
            return None

    if not path:
        click.echo("No path or content provided for fix command.", err=True)
        return None

    files = get_files(path)

    for file_path in files:
        status, result = process_file_content(
            file_path=file_path, raw_sql_content=None, fluff_config=cfg
        )

        final_status = "error"
        if status == "success":
            new_content = result
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    original_content = f.read()

                if new_content != original_content:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    final_status = "fixed"
                else:
                    final_status = "unchanged"
            except Exception:
                final_status = "error"

        if not quiet:
            click.echo(f"{file_path} - {final_status}")
    return None


def run_lint(
    path: Optional[str] = None,
    sql_content: Optional[str] = None,
    config_path: str = None,
    quiet: bool = False,
) -> Optional[str]:
    """
    Lint SQL files in the given path or content from stdin.
    Returns the linted SQL content if sql_content is provided, else None.
    """
    try:
        cfg = load_config(config_path)
    except Exception as e:
        click.echo(f"Error loading config: {e}", err=True)
        return None

    if sql_content:
        status, result = process_file_content(
            file_path=None, raw_sql_content=sql_content, fluff_config=cfg
        )
        if status == "success":
            return result
        else:
            if not quiet:
                click.echo(f"Error processing stdin: {result}", err=True)
            return None

    if not path:
        click.echo("No path or content provided for lint command.", err=True)
        return None

    files = get_files(path)

    for file_path in files:
        if not quiet:
            click.echo(f"{file_path}", err=True)

        status, result = process_file_content(
            file_path=file_path, raw_sql_content=None, fluff_config=cfg
        )

        if status == "success":
            click.echo(result)
        else:
            if not quiet:
                click.echo(f"Error processing {file_path}: {result}", err=True)
    return None
