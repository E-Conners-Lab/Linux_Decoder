import sys
import typer
from typing import Optional
from rich.console import Console
from rich.prompt import Prompt

from .client import decode_command
from .display import render_result, render_error

app = typer.Typer(
    name="decoder",
    help="Decode Linux commands — break down every flag, pipe, and argument.",
    add_completion=False,
)
console = Console()


def _run(command: str) -> None:
    command = command.strip()
    if not command:
        render_error("empty command — nothing to decode")
        raise typer.Exit(code=1)
    if len(command) > 2000:
        render_error("command too long (max 2000 characters)")
        raise typer.Exit(code=1)

    with console.status("[dim]Decoding...[/dim]", spinner="dots"):
        try:
            result = decode_command(command)
        except ValueError as exc:
            render_error(f"invalid API response: {exc}")
            raise typer.Exit(code=1)
        except Exception as exc:
            render_error(f"API call failed: {exc}")
            raise typer.Exit(code=1)

    render_result(result)


@app.command()
def decode(
    command: Optional[str] = typer.Argument(
        None,
        help='Linux command to decode. Wrap in quotes: decoder "ss -tulnp | grep LISTEN"',
    ),
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Start an interactive loop — decode commands one at a time.",
    ),
) -> None:
    """Decode a Linux command token by token."""

    if interactive:
        console.print("\n[bold]Linux Command Decoder[/bold] — interactive mode")
        console.print(
            "[dim]Type a command and press Enter. Ctrl+C or 'exit' to quit.[/dim]\n"
        )
        while True:
            try:
                cmd = Prompt.ask("[bold green]command[/bold green]")
            except (KeyboardInterrupt, EOFError):
                console.print("\n[dim]Bye.[/dim]")
                raise typer.Exit()
            if cmd.strip().lower() in {"exit", "quit", "q"}:
                console.print("[dim]Bye.[/dim]")
                raise typer.Exit()
            _run(cmd)
        return

    # Piped input: cat commands.txt | decoder
    if not sys.stdin.isatty() and command is None:
        piped = sys.stdin.read()
        for line in piped.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                console.rule(f"[dim]{line}[/dim]")
                _run(line)
        return

    if command is None:
        render_error(
            "provide a command as an argument or use --interactive.\n"
            "  Example: decoder \"find /var/log -type f -name '*.log' -mtime +30\""
        )
        raise typer.Exit(code=1)

    _run(command)
