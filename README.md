# sqlub

An opinionated SQL linting tool, akin to Python's [black](https://github.com/psf/black), built on top of [sqlfluff](https://docs.sqlfluff.com/).

## Installation

```sh
pip install sqlub
```

## Usage

### Fix (Default)

Rewrite files in place with opinionated formatting.

```sh
sqlub .
# OR
sqlub fix .
```

### Lint

Print formatted code to stdout without modifying files.

```sh
sqlub lint .
```

## Configuration

`sqlub` uses `sqlub.config.toml` for configuration.
