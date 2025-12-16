# Instructions to the AI coding agent


This project, named **sqlub**, is intended to be a command-line opinionated SQL linting tool, akin to Python's [black](https://github.com/psf/black).



## Standing on sqlfluff's shoulders

The [sqlfluff](https://docs.sqlfluff.com/en/stable/gettingstarted.html) tool and framework is a nice starting point.

For now, sqlub can simply be a light layer on top of sqlfluff, providing a set of default settings that match my opinionated styles and conventions.


## The desired styles and conventions

In the `examples/sql` folder, you will find examples of how I want SQL files to be formatted and linted. Generally, my strong opinions are:

- Use leading commas
- Use leading operators when possible
- Give each keyword its own line, followed by an indented list of arguments
- Be explicit as possible, for example
  - every sort argument should have ASC/DESC
  - always alias with the keyword AS

## sqlub.config.toml

I want sqlub's configuration to be as streamlined as possible, without all the options that sqlfluff has. The file `sqlub.config.toml` contains my current thinking (though not the limit of possible options)


## Command-line interface

The basic usage of sqlub should be:

```sh
$ sqlub {subcommand} {source_file_or_directory}
```


## Subcommands

### fix

this is the default command, read files and write the fixed formatting to them. The result should be a processing and writing to of the target files.

`fix` is the default subcommand, so the two following invocations are equivalent:

```sh
$ sqlub fix .

$ sqlub .
```


sqlub should also print to stderr the list of files it operated on, followed by "fixed" "unchanged" "error", depending on the result:

```
myfile.sql - fixed
query.sql - unchanged
test.sql - error
```


###  lint
Like **fix** but without writing to file. For each file passed in, it prints the filename to stderr, and then to stdout, it prints the processed and formatted code to stdout.



Some flags:

-q/--quiet : don't print the operation results to stderr


--config : point to a custom sqlub.config.toml file, instead of the default

## Project structure

**sqlub** is intended to be published on pypi as a package.

Github url will be: https://github.com/dannguyen/sqlub

Use pyproject.toml to define the project config.

## Dependencies

Use [sqlfluff](https://www.sqlfluff.com) to do the parsing, etc.

Use [Click](https://click.palletsprojects.com/en/stable/) for the CLI interface

Use pytest for testing

Use black for Python code linting.
