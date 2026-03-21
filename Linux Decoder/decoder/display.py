from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.rule import Rule
from rich import box

from .models import DecodeResponse, Token, TOKEN_TYPE_COLORS, TOKEN_TYPE_LABELS

console = Console()


def _token_badge(token: Token) -> Text:
    color = TOKEN_TYPE_COLORS[token.type]
    text = Text()
    text.append(f" {token.token} ", style=f"bold {color} on grey15")
    return text


def render_tokenized_command(response: DecodeResponse) -> None:
    line = Text()
    for i, token in enumerate(response.tokens):
        color = TOKEN_TYPE_COLORS[token.type]
        line.append(token.token, style=f"bold {color}")
        if i < len(response.tokens) - 1:
            line.append("  ")

    console.print(
        Panel(
            line,
            title="[bold]command[/bold]",
            border_style="grey50",
            padding=(0, 1),
        )
    )


def render_summary(response: DecodeResponse) -> None:
    console.print(
        Panel(
            f"[italic]{response.summary}[/italic]",
            title="[bold]what it does[/bold]",
            border_style="grey50",
            padding=(0, 1),
        )
    )


def render_legend() -> None:
    legend = Text()
    for token_type, color in TOKEN_TYPE_COLORS.items():
        legend.append(f"  {TOKEN_TYPE_LABELS[token_type]} ", style=f"bold {color}")
    console.print(legend)
    console.print()


def render_breakdown(response: DecodeResponse) -> None:
    table = Table(
        box=box.SIMPLE_HEAD,
        show_header=True,
        header_style="bold grey70",
        padding=(0, 1),
        expand=True,
    )
    table.add_column("token", style="bold", min_width=14, no_wrap=True)
    table.add_column("type", style="dim", min_width=14, no_wrap=True)
    table.add_column("equivalent", style="dim cyan", min_width=14, no_wrap=True)
    table.add_column("description")

    for token in response.tokens:
        color = TOKEN_TYPE_COLORS[token.type]
        token_cell = Text(token.token, style=f"bold {color}")
        type_cell = Text(TOKEN_TYPE_LABELS[token.type], style="dim")

        equiv = ""
        if token.long_equiv:
            equiv = token.long_equiv
        elif token.short_equiv:
            equiv = token.short_equiv

        desc = token.description
        if token.note:
            desc += f"\n[dim italic]{token.note}[/dim italic]"

        table.add_row(token_cell, type_cell, equiv, desc)

    console.print(
        Panel(
            table,
            title="[bold]token breakdown[/bold]",
            border_style="grey50",
        )
    )


def render_result(response: DecodeResponse) -> None:
    console.print()
    render_summary(response)
    console.print()
    render_tokenized_command(response)
    console.print()
    render_legend()
    render_breakdown(response)
    console.print()


def render_error(message: str) -> None:
    console.print(f"\n[bold red]error:[/bold red] {message}\n")
