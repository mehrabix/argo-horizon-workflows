"""Convert a list of dicts to CSV text (helper for flows)

Convert a list of dicts to CSV text (helper for flows)
"""
from __future__ import annotations


def main(rows: list[dict]):
    import csv, io
    cols = sorted({k for r in rows for k in r})
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()
