"""Output formatting for CLI commands.

Satisfies: SK-2-003 AC-01..AC-06
"""
import json
from typing import Any


def format_table(data: Any) -> str:
    """Simple ASCII table formatter.

    Satisfies: AC-01
    """
    if isinstance(data, list) and data:
        headers = list(data[0].keys())
        # AC-06: Add minimum padding for readability
        widths = {h: max(len(str(h)), max(len(str(row[h])) for row in data)) + 2 for h in headers}
        # AC-01: Fix string formatting to use dynamic headers instead of hardcoded 'h'
        fmt = ' | '.join(f'{{{h}:<{widths[h]}}}' for h in headers)
        rows = [fmt.format(**{h: str(row[h]) for h in headers}) for row in data]
        return '\n'.join([fmt.format(**{h: str(h).lower() for h in headers})] + ['-' * len(rows[0])] + rows)
    return str(data)


def format_output(data: Any, fmt: str = 'table') -> str:
    """Format data based on requested output type.

    Satisfies: AC-02, AC-03, AC-05
    """
    # AC-06: Handle None early to prevent TypeError in text/json branches
    if data is None:
        return 'null' if fmt == 'json' else 'None'

    if fmt == 'json':
        return json.dumps(data, indent=2)
    elif fmt == 'text':
        if isinstance(data, dict):
            return '\n'.join(f'{k}: {v}' for k, v in data.items())
        elif isinstance(data, list):
            return '\n'.join(str(d) for d in data)
        return str(data)
    else:  # table
        return format_table(data)
