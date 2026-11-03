"""Writes cases.xlsx exactly as Section 3 demands: 20 sheets in order, exact
headers, rows sorted by case_id then second column, integers as integers,
text as text, no formulas / merged cells / empty rows / extra sheets.

Owner: Member 3.
"""
from openpyxl import Workbook

from common import SHEETS


def _clean(value, sheet, col):
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError(f"{sheet}.{col}: only integers and text allowed, got {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        if not value.isascii():
            raise ValueError(f"{sheet}.{col}: text must be plain ASCII")
        if value.startswith("="):
            raise ValueError(f"{sheet}.{col}: text must not look like a formula")
        return value
    raise TypeError(f"{sheet}.{col}: unsupported type {type(value).__name__}")


def write_workbook(path, tables):
    """tables: {sheet_name: [row dict, ...]} where every row has case_id."""
    wb = Workbook()
    wb.remove(wb.active)
    for name, headers in SHEETS:
        ws = wb.create_sheet(name)
        ws.append(headers)
        second = headers[1]
        rows = sorted(tables.get(name, []), key=lambda r: (r["case_id"], r[second]))
        for r in rows:
            ws.append([_clean(r[h], name, h) for h in headers])
    wb.save(path)
