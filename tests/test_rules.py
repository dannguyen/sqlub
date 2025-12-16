from click.testing import CliRunner
from sqlub.cli import cli
import os
from sqlub.core import run_fix


def test_alias_explicit_as():
    """
    column aliases should always have AS
    """

    sql_content = "SELECT 1 id, 2 as name, 3 place FROM table"
    expected_fixed_content = (
"""
SELECT
  1 AS id
  , 2 AS name
  , 3 AS place
FROM table
""".lstrip())

    fixed_content = run_fix(
        path=None, sql_content=sql_content, config_path=None, quiet=False
    )
    assert fixed_content == expected_fixed_content


def test_identifiers_have_own_line():
    sql_content = 'SELECT * FROM table'
    expected_fixed_content = (
"""
SELECT *
FROM
  table
""".lstrip()
    )
    fixed_content = run_fix(
        path=None, sql_content=sql_content, config_path=None, quiet=False
    )
    assert fixed_content == expected_fixed_content
