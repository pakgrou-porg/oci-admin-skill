"""Tests for Output Formatter module.

Satisfies: SK-2-003
Tests format_output and format_table for all supported formats and edge cases.
"""
import json
import pytest
from oci_skill.formatter.output import format_output, format_table


class TestFormatTable:
    """AC-01: format_table renders valid ASCII tables for lists of dicts"""

    def test_table_single_row(self):
        data = [{"id": "1", "name": "vm-1"}]
        result = format_table(data)
        assert "id" in result
        assert "name" in result
        assert "vm-1" in result

    def test_table_multiple_rows(self):
        data = [{"id": "1", "state": "RUN"}, {"id": "2", "state": "STOP"}]
        result = format_table(data)
        # Ensure rows line up
        assert "RUN" in result
        assert "STOP" in result
        # Check alignment (should be at least as wide as header + padding)
        assert len(result.split('|')[2].strip()) >= 4  # 'state' is 5 chars

    def test_table_empty_list(self):
        assert format_table([]) == "[]"

    def test_table_non_list(self):
        assert format_table("hello") == "hello"
        assert format_table(None) == "None"


class TestFormatJSON:
    """AC-02: format_json returns properly indented JSON"""

    def test_json_dict(self):
        data = {"id": "1", "name": "vm-1"}
        result = format_output(data, fmt='json')
        parsed = json.loads(result)
        assert parsed == data
        assert "  " in result  # indented

    def test_json_list(self):
        data = [{"id": "1"}, {"id": "2"}]
        result = format_output(data, fmt='json')
        parsed = json.loads(result)
        assert parsed == data


class TestFormatText:
    """AC-03: format_text returns simple key=value or line-per-record"""

    def test_text_dict(self):
        data = {"id": "1", "name": "vm-1"}
        result = format_output(data, fmt='text')
        assert "id: 1" in result
        assert "name: vm-1" in result

    def test_text_list(self):
        data = ["item1", "item2"]
        result = format_output(data, fmt='text')
        assert "item1" in result
        assert "item2" in result


class TestFormatEdgeCases:
    """AC-06: Edge case handling (empty, None, nested)"""

    def test_none_value(self):
        assert format_output(None, fmt='text') == "None"
        assert format_output(None, fmt='json') == "null"

    def test_nested_dict_json(self):
        data = {"outer": {"inner": "val"}}
        result = format_output(data, fmt='json')
        assert json.loads(result) == data

    def test_empty_dict_text(self):
        assert format_output({}, fmt='text') == ""

    def test_mixed_list_json(self):
        data = [1, "two", {"three": 3}]
        result = format_output(data, fmt='json')
        assert json.loads(result) == data

    def test_default_format_is_table(self):
        data = [{"a": "1"}]
        result = format_output(data)
        assert "a" in result
        assert "---" in result  # table separator
