"""Local-only sample profiling. Use authorized synthetic or sanitized data."""
import argparse
import json
from pathlib import Path
from datalake.profiling import profile_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--limit", type=int, default=10000)
    parser.add_argument("--key", action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = profile_file(args.input, limit=args.limit, keys=args.key)
    content = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as f:
            f.write(content)
    else:
        print(content, end="")

if __name__ == "__main__":
    main()
