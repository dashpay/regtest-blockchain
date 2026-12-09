#!/usr/bin/env python3
"""
Compact exported datasets before packaging them.

Restarts dashd once on every datadir of a dataset so its LevelDB write-ahead
logs become table files, and removes the debug.log files.

Usage:
    python3 compact.py data/regtest-200 data/regtest-40000 --dashd-path /path/to/dashd
    python3 compact.py data/regtest-mn --dashd-path /path/to/dashd --mocktime 1417735458
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from generator.compact import compact_dataset
from generator.errors import GeneratorError


def main():
    parser = argparse.ArgumentParser(description="Compact exported datasets before packaging them")
    parser.add_argument("datasets", nargs="+", help="Dataset directories (regtest-<height> or regtest-mn)")
    parser.add_argument(
        "--dashd-path", type=str, default="dashd", help="Path to dashd executable (default: dashd in PATH)"
    )
    parser.add_argument(
        "--mocktime",
        type=int,
        help="Mocktime the masternode network dataset was generated with (required for regtest-mn)",
    )
    args = parser.parse_args()

    for dataset in args.datasets:
        print(f"Compacting {dataset}...")
        try:
            compact_dataset(args.dashd_path, Path(dataset), mocktime=args.mocktime)
        except (GeneratorError, RuntimeError) as e:
            print(f"ERROR: {e}")
            sys.exit(1)
    print("Done")


if __name__ == "__main__":
    main()
