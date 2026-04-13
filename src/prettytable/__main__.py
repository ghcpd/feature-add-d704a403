from __future__ import annotations

import argparse
import io
import sys
from typing import Any

from prettytable import PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS: list[list[Any]] = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_MAP = {style.name.lower(): style for style in TableStyle}

FORMAT_CHOICES = ["text", "csv", "json", "html", "latex", "mediawiki", "rst"]


def _build_demo_table() -> PrettyTable:
    """Build the built-in demo table with Australian capital city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def _load_csv_table(path: str) -> PrettyTable:
    """Load a table from a CSV file. Use '-' for stdin."""
    if path == "-":
        return from_csv(sys.stdin)
    with open(path, newline="") as fp:
        return from_csv(fp)


def _apply_options(table: PrettyTable, args: argparse.Namespace) -> None:
    """Apply CLI formatting options to a table."""
    if args.style is not None:
        table.set_style(STYLE_MAP[args.style])
    if args.sortby is not None:
        table.sortby = args.sortby
    if args.reversesort:
        table.reversesort = True
    if args.align is not None:
        table.align = args.align
    if args.no_header:
        table.header = False
    if args.no_border:
        table.border = False
    if args.padding is not None:
        table.padding_width = args.padding


def _output_table(table: PrettyTable, fmt: str) -> str:
    """Render the table in the requested output format."""
    return table.get_formatted_string(fmt)


def _print_summary(table: PrettyTable) -> None:
    """Print summary statistics for numeric columns."""
    stats = table.get_numeric_summary()
    summary = PrettyTable()
    summary.field_names = ["Column", "Count", "Min", "Max", "Sum", "Mean"]
    summary.align["Column"] = "l"
    for field in table.field_names:
        if field in stats:
            s = stats[field]
            summary.add_row([
                field, s["count"], s["min"], s["max"],
                round(s["sum"], 2), round(s["mean"], 2),
            ])
        else:
            summary.add_row([field, len(table.rows), "-", "-", "-", "-"])
    print(summary)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Display tabular data in a variety of formats and styles.",
    )
    parser.add_argument(
        "--input", "-i",
        metavar="FILE",
        help="Read CSV data from FILE (use '-' for stdin). "
             "If omitted, a built-in demo table is shown.",
    )
    parser.add_argument(
        "--format", "-f",
        choices=FORMAT_CHOICES,
        default="text",
        dest="output_format",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style", "-s",
        choices=list(STYLE_MAP),
        default=None,
        help="Table style (e.g. default, markdown, single_border).",
    )
    parser.add_argument(
        "--sortby",
        metavar="FIELD",
        default=None,
        help="Sort rows by the named column.",
    )
    parser.add_argument(
        "--reversesort",
        action="store_true",
        default=False,
        help="Sort in descending order.",
    )
    parser.add_argument(
        "--align", "-a",
        choices=["l", "c", "r"],
        default=None,
        help="Global horizontal alignment (l/c/r).",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=False,
        help="Hide the header row.",
    )
    parser.add_argument(
        "--no-border",
        action="store_true",
        default=False,
        help="Hide the table border.",
    )
    parser.add_argument(
        "--padding",
        type=int,
        default=None,
        metavar="N",
        help="Padding width on each side of column data.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        default=False,
        help="Print summary statistics for numeric columns.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=False,
        help="Show the full demo with all styles and themes.",
    )
    return parser


def _run_full_demo() -> None:
    """Run the original demo showing every style and color theme."""
    table = _build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(argv: list[str] | None = None) -> None:
    """Entry point for the prettytable CLI."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.demo:
        _run_full_demo()
        return

    # Build or load the table
    if args.input is not None:
        table = _load_csv_table(args.input)
    else:
        table = _build_demo_table()

    # Apply formatting options
    _apply_options(table, args)

    # Output
    print(_output_table(table, args.output_format))

    if args.summary:
        print()
        print("Column Statistics:")
        _print_summary(table)


if __name__ == "__main__":
    main()
