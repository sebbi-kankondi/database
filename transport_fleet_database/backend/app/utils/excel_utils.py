from pathlib import Path
from typing import Optional

import pandas as pd


SUPPORTED_EXCEL = {'.xlsx', '.xls'}


def load_excel(path: Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXCEL:
        raise ValueError(f'Unsupported file extension: {suffix}')

    if suffix == '.xls':
        return pd.read_excel(path, sheet_name=sheet_name, engine='xlrd')
    return pd.read_excel(path, sheet_name=sheet_name, engine='openpyxl')
