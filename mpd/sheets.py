from __future__ import annotations

import os

import pandas as pd


def push(df: pd.DataFrame, tab: str = "unified") -> str:
    import gspread

    gc = gspread.service_account(filename=os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json"))
    sh = gc.open_by_key(os.environ["GOOGLE_SHEET_ID"])
    try:
        ws = sh.worksheet(tab)
        ws.clear()
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(tab, rows=len(df) + 10, cols=len(df.columns))
    rows = [df.columns.tolist()] + df.astype(str).values.tolist()
    ws.update(rows, "A1")
    return sh.url
