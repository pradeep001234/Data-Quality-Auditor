from .checks import missing_mask, numbers, invalid_dates, outlier_mask

def audit(frame, date_columns=None, numeric_columns=None, date_format='%d/%m/%Y'):
    """Return JSON-compatible findings without changing the input DataFrame."""
    date_columns = list(date_columns or [])
    numeric_columns = list(numeric_columns or [])
    if not frame.columns.is_unique:
        raise ValueError('Column names must be unique')
    for name in date_columns + numeric_columns:
        if name not in frame.columns:
            raise ValueError(f'Unknown column: {name}')
    if set(date_columns) & set(numeric_columns):
        raise ValueError('A column cannot be both numeric and date')
    df = frame.reset_index(drop=True)
    findings, columns = [], []
    bad_cells = set()
    def add(check, column, mask, category='quality'):
        indices = mask[mask].index.tolist()
        if not indices:
            return
        findings.append(dict(check=check, column=str(column), category=category,
                             count=len(indices), sample_records=[int(i)+1 for i in indices[:10]]))
        if category == 'quality' and column != '(row)':
            bad_cells.update((int(i), column) for i in indices)
    for name in df.columns:
        s = df[name]
        missing = missing_mask(s)
        add('missing', name, missing)
        present = s[~missing]
        columns.append(dict(column=str(name), missing=int(missing.sum()),
                            distinct=int(present.nunique())))
        if present.nunique() == 1:
            add('constant', name, ~missing, 'signal')
        if name in date_columns:
            add('invalid_date', name, invalid_dates(present, date_format))
            continue
        numeric = numbers(present)
        successes = int(numeric.notna().sum())
        if name in numeric_columns or successes > 0:
            if name in numeric_columns or successes < len(present):
                add('invalid_numeric' if name in numeric_columns else 'mixed_numeric_text',
                    name, numeric.isna())
            add('iqr_outlier', name, outlier_mask(numeric), 'signal')
    duplicates = df.duplicated(keep='first')
    add('duplicate', '(row)', duplicates)
    # Each bad cell counts once; duplicate penalty counts only extra copies.
    cells = df.size
    cell_rate = len(bad_cells) / cells if cells else 0
    duplicate_rate = float(duplicates.mean()) if len(df) else 0
    score = round(100 * (1-cell_rate) * (1-duplicate_rate), 2) if cells else None
    return dict(rows=len(df), columns=len(df.columns), health_score=score,
                bad_cells=len(bad_cells), duplicate_rows=int(duplicates.sum()),
                column_summary=columns, findings=findings,
                date_format=date_format, date_columns=date_columns,
                numeric_columns=numeric_columns)
