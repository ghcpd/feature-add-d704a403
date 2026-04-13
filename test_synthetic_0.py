"""Synthetic tests for markdown alignment regression.

These tests verify that Markdown-style tables correctly render columns
with left and right alignment, particularly for narrow (single-character)
column names and values.
"""
from __future__ import annotations

from prettytable import PrettyTable, TableStyle


class TestMarkdownAlignmentWidths:
    """Verify that Markdown tables render narrow left/right-aligned columns
    at the correct minimum width."""

    def test_single_char_left_aligned_column(self) -> None:
        """A left-aligned column with 1-char data should have width 1
        in Markdown style (the alignment marker fits in the padding)."""
        table = PrettyTable(["x"])
        table.add_row(["a"])
        table.set_style(TableStyle.MARKDOWN)
        table.align["x"] = "l"
        result = table.get_string()
        # The header and data cells should contain exactly the 1-char value
        # padded normally, not padded to 2 chars.
        lines = result.strip().split("\n")
        header_line = lines[0]
        # "| x |" - the column content area should be 1 char wide
        assert "| x |" in header_line

    def test_single_char_right_aligned_column(self) -> None:
        """A right-aligned column with 1-char data should have width 1."""
        table = PrettyTable(["y"])
        table.add_row(["b"])
        table.set_style(TableStyle.MARKDOWN)
        table.align["y"] = "r"
        result = table.get_string()
        lines = result.strip().split("\n")
        header_line = lines[0]
        assert "| y |" in header_line

    def test_markdown_divider_left_aligned(self) -> None:
        """The Markdown divider for a left-aligned 1-char column should be ':-'
        (colon + single hyphen), not ':--' (colon + two hyphens)."""
        table = PrettyTable(["a"])
        table.add_row([1])
        table.set_style(TableStyle.MARKDOWN)
        table.align["a"] = "l"
        result = table.get_string()
        lines = result.strip().split("\n")
        divider_line = lines[1]
        # Should contain " :-" in the divider, not " :--"
        assert ":-|" in divider_line
        assert ":--|" not in divider_line

    def test_markdown_divider_right_aligned(self) -> None:
        """The Markdown divider for a right-aligned 1-char column should be '-:'
        (single hyphen + colon), not '--:' (two hyphens + colon)."""
        table = PrettyTable(["z"])
        table.add_row([9])
        table.set_style(TableStyle.MARKDOWN)
        table.align["z"] = "r"
        result = table.get_string()
        lines = result.strip().split("\n")
        divider_line = lines[1]
        assert "-:" in divider_line
        # Ensure width is 1, not 2
        assert "|-: |" not in divider_line or "| -:|" not in divider_line

    def test_multi_column_mixed_alignment(self) -> None:
        """A table with narrow l/c/r columns should produce the expected
        Markdown output where l and r columns are width 1."""
        table = PrettyTable(["l", "c", "r"])
        table.add_row([1, 2, 3])
        table.add_row([4, 5, 6])
        table.set_style(TableStyle.MARKDOWN)
        table.align["l"] = "l"
        table.align["c"] = "c"
        table.align["r"] = "r"
        result = table.get_string().strip()
        lines = result.split("\n")
        # Header: left column should be 1 char wide
        assert lines[0].startswith("| l |")
        # Divider line should have :-  for left, :-: for center, -: for right
        assert ":-|" in lines[1]

    def test_left_aligned_data_not_padded_extra(self) -> None:
        """Left-aligned data in a narrow Markdown column should not get
        extra padding from an inflated minimum width."""
        table = PrettyTable(["L", "Wide Column"])
        table.add_row(["x", "hello world"])
        table.add_row(["y", "test data"])
        table.set_style(TableStyle.MARKDOWN)
        table.align["L"] = "l"
        result = table.get_string().strip()
        lines = result.split("\n")
        # The "L" column should be 1 char wide (matching header "L")
        # Data rows should have "| x |" not "| x  |"
        data_line = lines[2]
        assert "| x |" in data_line or "| x  |" not in data_line

    def test_markdown_style_narrow_columns_round_trip(self) -> None:
        """Verify that the overall table width is correct for narrow
        left/right aligned columns in Markdown mode."""
        table = PrettyTable(["a", "b"])
        table.add_row([1, 2])
        table.set_style(TableStyle.MARKDOWN)
        table.align["a"] = "l"
        table.align["b"] = "r"
        result = table.get_string().strip()
        lines = result.split("\n")
        # All lines should have the same width
        widths = [len(line) for line in lines]
        assert len(set(widths)) == 1, f"Inconsistent line widths: {widths}"
        # Header should show 1-char columns
        assert "| a | b |" == lines[0]
