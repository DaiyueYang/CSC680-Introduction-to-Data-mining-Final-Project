
from __future__ import annotations

import pandas as pd

from . import config


def list_sheets(xlsx_path=None) -> list[str]:
    xlsx_path = xlsx_path or config.RAW_XLSX
    with pd.ExcelFile(xlsx_path) as xf:
        return xf.sheet_names


def load_sheet(sheet_name: str, xlsx_path=None) -> pd.DataFrame:
    xlsx_path = xlsx_path or config.RAW_XLSX
    df = pd.read_excel(xlsx_path, sheet_name=sheet_name)
    df["source_sheet"] = sheet_name
    return df


def load_all(xlsx_path=None) -> pd.DataFrame:
    xlsx_path = xlsx_path or config.RAW_XLSX
    sheets = list_sheets(xlsx_path)
    frames = [load_sheet(s, xlsx_path) for s in sheets]
    return pd.concat(frames, ignore_index=True)
