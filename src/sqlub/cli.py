import click
import sys
from sqlub.core import run_fix, run_lint


class DefaultCommandGroup(click.Group):
    """
    A custom click Group that invokes a default command (fix)
    if no other subcommand is specified.
    """

    def parse_args(self, ctx, args):
        # If no arguments are provided at all, default to 'fix .' command.
        if not args:
            args.insert(0, "fix")
            args.insert(1, ".")
        # If arguments exist and the first argument is not a known command/help flag,
        # assume it's a path for the default 'fix' command.
        elif args and args[0] not in self.commands and args[0] not in ["--help", "-h"]:
            args.insert(0, "fix")
        return super().parse_args(ctx, args)


@click.group(cls=DefaultCommandGroup)
@click.option(
    "--quiet", "-q", is_flag=True, help="Don't print operation results to stderr"
)
@click.pass_context
def cli(ctx, quiet):
    """sqlub: Opinionated SQL linter."""
    ctx.ensure_object(dict)
    ctx.obj["quiet"] = quiet


@cli.command()
@click.argument("path", type=click.Path(exists=True), required=False, default=".")
@click.option(
    "--config", type=click.Path(exists=True), help="Path to custom sqlub.config.toml"
)
@click.pass_context
def fix(ctx, path, config):
    """
    Fix SQL files.
    Reads from stdin if no path is provided and stdin is not a TTY.
    Defaults to current directory if no path and stdin is a TTY.
    """
    sql_content = None
    if path == "." and not sys.stdin.isatty():
        sql_content = click.get_text_stream("stdin").read()
        path = None  # Indicate that content was provided, not a file path

    fixed_content = run_fix(
        path=path, sql_content=sql_content, config_path=config, quiet=ctx.obj["quiet"]
    )
    if fixed_content:
        click.echo(fixed_content)


@cli.command()
@click.argument("path", type=click.Path(exists=True), required=False, default=".")
@click.option(
    "--config", type=click.Path(exists=True), help="Path to custom sqlub.config.toml"
)
@click.pass_context
def lint(ctx, path, config):
    """
    Lint SQL files.
    Reads from stdin if no path is provided and stdin is not a TTY.
    Defaults to current directory if no path and stdin is a TTY.
    """
    sql_content = None
    if path == "." and not sys.stdin.isatty():
        sql_content = click.get_text_stream("stdin").read()
        path = None  # Indicate that content was provided, not a file path

    linted_content = run_lint(
        path=path, sql_content=sql_content, config_path=config, quiet=ctx.obj["quiet"]
    )
    if linted_content:
        click.echo(linted_content)


if __name__ == "__main__":
    cli()
