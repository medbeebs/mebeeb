"""Lex a source file and display source diagnostics."""

from pathlib import Path

import click
from loguru import logger

from mebeeb.lexer import Lexer, LexerException


@click.command()
@click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def main(path: Path):
    """Check tokenization of PATH (program execution is not implemented yet)."""
    logger.remove()
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise click.ClickException(str(error)) from error

    try:
        tokens = Lexer().lex(source, filename=str(path))
    except LexerException as error:
        click.echo(error.render(), err=True)
        raise click.exceptions.Exit(1) from error

    click.echo(f"Лексический анализ завершён: {len(tokens)} токенов")


if __name__ == "__main__":
    main()
