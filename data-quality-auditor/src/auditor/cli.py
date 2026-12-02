import argparse
from pathlib import Path
from .io import read_table
from .profiler import audit
from .report import write_report

def main():
    parser = argparse.ArgumentParser(description='Audit CSV/XLSX data without modifying it.')
    parser.add_argument('input')
    parser.add_argument('-o', '--output', default='audit.html')
    parser.add_argument('--sheet', default=None, help='Excel worksheet name; defaults to first')
    parser.add_argument('--date-column', action='append', default=[])
    parser.add_argument('--numeric-column', action='append', default=[])
    parser.add_argument('--date-format', default='%d/%m/%Y')
    args = parser.parse_args()
    try:
        if Path(args.input).resolve() == Path(args.output).resolve():
            raise ValueError('Output must differ from input')
        result = audit(read_table(args.input, args.sheet if args.sheet is not None else 0),
                       args.date_column, args.numeric_column, args.date_format)
        write_report(result, args.output)
    except (ValueError, OSError, ImportError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(f"Health: {result['health_score']} / 100; report: {args.output}")

if __name__ == '__main__':
    main()
