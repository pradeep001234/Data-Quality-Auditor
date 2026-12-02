from pathlib import Path
import pandas as pd

def read_table(path, sheet=0):
    """Preserve textual missing markers so checks can explain them."""
    path = Path(path)
    if path.suffix.lower() == '.csv':
        return pd.read_csv(path, dtype=str, keep_default_na=False)
    if path.suffix.lower() == '.xlsx':
        return pd.read_excel(path, sheet_name=sheet, dtype=str, keep_default_na=False)
    raise ValueError('Supported inputs: .csv and .xlsx')
