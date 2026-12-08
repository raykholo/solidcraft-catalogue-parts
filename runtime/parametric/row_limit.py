"""Offline configuration-table budget shared by package builders."""
LIMIT = 2000


def check_rows(rows):
    # The host seeds Default before catalogue rows are installed.
    count = len(rows) + 1
    if count > LIMIT:
        raise ValueError(f"configuration table needs {count} rows including Default; limit is {LIMIT}")
