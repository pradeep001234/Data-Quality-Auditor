import pandas as pd
import pytest
from auditor import audit
from auditor.report import write_report
from auditor.io import read_table

def test_missing_duplicates_score_and_no_mutation():
    df = pd.DataFrame({'x': ['1', '?', '?']})
    before = df.copy(deep=True)
    result = audit(df)
    assert result['bad_cells'] == 2
    assert result['duplicate_rows'] == 1
    assert result['health_score'] == 22.22
    pd.testing.assert_frame_equal(df, before)

def test_dates_and_outliers():
    r = audit(pd.DataFrame({'date':['31/02/2026']*5, 'price':['1','2','3','4','999']}), ['date'], ['price'])
    assert any(f['check'] == 'invalid_date' and f['count'] == 5 for f in r['findings'])
    assert any(f['check'] == 'iqr_outlier' for f in r['findings'])

def test_signals_do_not_penalize():
    assert audit(pd.DataFrame({'x':[1,2,3,4,999]}))['health_score'] == 100

def test_empty():
    assert audit(pd.DataFrame({'x':[]}))['health_score'] is None

def test_unknown_column():
    with pytest.raises(ValueError):
        audit(pd.DataFrame({'x':[1]}), ['date'])

def test_html_escapes(tmp_path):
    path = tmp_path/'report.html'
    write_report(audit(pd.DataFrame({'<script>':['?']})), path)
    assert '<script>' not in path.read_text()

def test_excel_and_csv(tmp_path):
    df = pd.DataFrame({'price':['$1,200','?', 'bad']})
    for ext in ['csv', 'xlsx']:
        path = tmp_path/f'data.{ext}'
        if ext == 'csv': df.to_csv(path, index=False)
        else: df.to_excel(path, index=False)
        result = audit(read_table(path), numeric_columns=['price'])
        assert result['bad_cells'] == 2
