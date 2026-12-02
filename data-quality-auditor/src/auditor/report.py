from html import escape
import json
from pathlib import Path

def write_report(result, output):
    path = Path(output)
    if path.suffix.lower() not in {'.html', '.json'}:
        raise ValueError('Report extension must be .html or .json')
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2, allow_nan=False)
    if path.suffix.lower() == '.json':
        path.write_text(payload, encoding='utf-8')
        return
    rows = ''.join('<tr>' + ''.join(f'<td>{escape(str(f[k]))}</td>' for k in
        ['check', 'column', 'category', 'count', 'sample_records']) + '</tr>'
        for f in result['findings'])
    score = result['health_score']
    path.write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Data quality audit</title><style>body{{font:16px system-ui;max-width:1100px;margin:40px auto;padding:20px;color:#183047}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccd;padding:10px;text-align:left}}h1{{color:#096b70}}pre{{white-space:pre-wrap}}</style>
<h1>Data quality audit</h1><h2>Health: {score if score is not None else 'N/A'} / 100</h2>
<p>{result['rows']} records · {result['columns']} columns</p>
<p>Signals do not reduce the score. Record numbers start at 1, excluding the header. Samples are capped at 10.</p>
<table><tr><th>Check</th><th>Column</th><th>Category</th><th>Count</th><th>Sample records</th></tr>{rows}</table>
<h2>Complete audit details</h2><pre>{escape(payload)}</pre></html>""", encoding='utf-8')
