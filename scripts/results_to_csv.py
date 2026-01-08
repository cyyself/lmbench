#!/usr/bin/env python3
"""Convert lmbench result files into a tidy CSV per file."""

import argparse
import csv
import glob
import os
import re
from typing import Dict, Iterable, List, Optional

_NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")


def _extract_value_unit(text: str) -> (str, str):
    match = _NUMBER.search(text)
    if not match:
        return text.strip(), ""
    value = match.group(0)
    unit = text[match.end():].strip().strip(",;")
    return value, unit


def _parse_file(path: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    current_section: Optional[str] = None

    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                current_section = None
                continue

            if line.startswith("[") and line.endswith("]"):
                inner = line[1:-1]
                match = re.match(r"^(.+?):\s+(.*)$", inner)
                if match:
                    key, value = match.groups()
                else:
                    key, value = "note", inner
                rows.append(
                    {
                        "file": os.path.basename(path),
                        "category": "meta",
                        "metric": key.strip(),
                        "param": "",
                        "value": value.strip(),
                        "unit": "",
                        "raw": line,
                    }
                )
                current_section = None
                continue

            if ":" in line:
                label, remainder = line.split(":", 1)
                value, unit = _extract_value_unit(remainder)
                rows.append(
                    {
                        "file": os.path.basename(path),
                        "category": "scalar",
                        "metric": label.strip(),
                        "param": "",
                        "value": value,
                        "unit": unit,
                        "raw": line,
                    }
                )
                current_section = None
                continue

            if not line[0].isdigit() and not line[0] == "-":
                current_section = line.strip("\"")
                continue

            if current_section:
                parts = line.split()
                if len(parts) >= 2:
                    param, value = parts[0], parts[1]
                    unit = " ".join(parts[2:])
                    rows.append(
                        {
                            "file": os.path.basename(path),
                            "category": "series",
                            "metric": current_section,
                            "param": param,
                            "value": value,
                            "unit": unit,
                            "raw": line,
                        }
                    )
                continue

    return rows


def _iter_inputs(paths: Iterable[str], pattern: str) -> List[str]:
    files: List[str] = []
    for entry in paths:
        if os.path.isdir(entry):
            files.extend(sorted(glob.glob(os.path.join(entry, pattern))))
        else:
            files.append(entry)
    return files


def _write_csv(rows: List[Dict[str, str]], output_path: str) -> None:
    if not rows:
        return
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["file", "category", "metric", "param", "value", "unit", "raw"]
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Decode lmbench result files into CSVs.")
    parser.add_argument(
        "inputs",
        nargs="*",
        default=["results"],
        help="Files or directories to process (default: results/).",
    )
    parser.add_argument(
        "-p",
        "--pattern",
        default="*.err",
        help="Glob to use when an input is a directory (default: *.err).",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default=None,
        help="Where to place CSVs (default: alongside the source files).",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Emit combined CSV to stdout instead of per-file outputs.",
    )

    args = parser.parse_args()
    targets = _iter_inputs(args.inputs, args.pattern)
    if not targets:
        raise SystemExit("No input files found")

    combined: List[Dict[str, str]] = []
    for path in targets:
        rows = _parse_file(path)
        if args.stdout:
            combined.extend(rows)
            continue
        base = os.path.splitext(os.path.basename(path))[0] + ".csv"
        out_dir = args.output_dir or os.path.dirname(path)
        out_path = os.path.join(out_dir, base)
        _write_csv(rows, out_path)

    if args.stdout:
        writer = csv.DictWriter(
            os.sys.stdout, fieldnames=["file", "category", "metric", "param", "value", "unit", "raw"]
        )
        writer.writeheader()
        writer.writerows(combined)


if __name__ == "__main__":
    main()
