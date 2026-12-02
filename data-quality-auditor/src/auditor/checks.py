import re
from datetime import datetime
import pandas as pd

MISSING = {'', 'n/a', 'na', 'null', 'none', 'nan', '?', '-'}

def missing_mask(series):
    return series.isna() | series.astype(str).str.strip().str.lower().isin(MISSING)

def numbers(series):
    # Currency/grouping support is deliberately conservative: comma groups of three.
    def parse(value):
        value = str(value).strip()
        value = re.sub(r'^[₹$€£]\s*', '', value)
        if ',' in value:
            if not re.fullmatch(r'[+-]?\d{1,3}(,\d{3})+(\.\d+)?', value):
                return float('nan')
            value = value.replace(',', '')
        return pd.to_numeric(value, errors='coerce')
    return series.map(parse).replace([float('inf'), -float('inf')], float('nan'))

def invalid_dates(series, date_format):
    def invalid(value):
        try:
            datetime.strptime(str(value).strip(), date_format)
            return False
        except (ValueError, TypeError):
            return True
    return series.map(invalid)

def outlier_mask(numeric):
    valid = numeric.dropna()
    if len(valid) < 4:
        return pd.Series(False, index=numeric.index)
    q1, q3 = valid.quantile([.25, .75])
    iqr = q3 - q1
    return (numeric < q1 - 1.5 * iqr) | (numeric > q3 + 1.5 * iqr)
