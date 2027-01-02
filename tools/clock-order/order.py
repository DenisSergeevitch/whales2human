"""Audit timing compatibility of one batch of events on the same clock pair."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import parse
from joint import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', help='UTF-8 JSON, or - for standard input')
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.file == '-' else Path(args.file).read_bytes()
        result = evaluate(parse(raw.decode('utf-8')))
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
