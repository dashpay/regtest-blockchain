#!/usr/bin/env python3
"""
Package exported datasets as release archives.

Writes <output-dir>/<dataset>.tar.gz for every dataset directory. dashd log
files and macOS metadata (`._*` AppleDouble files, `.DS_Store`) are left out.

Usage:
    python3 package.py data/regtest-200 data/regtest-40000 data/regtest-mn
    python3 package.py data/regtest-200 --output-dir /tmp/dist
"""

import argparse
import sys
import tarfile
from pathlib import Path, PurePosixPath

EXCLUDED_NAMES = {"debug.log", ".DS_Store"}


def is_excluded(name: str) -> bool:
    """Whether a file or directory with this name stays out of the archive."""
    return name in EXCLUDED_NAMES or name.startswith("._")


def _clean_member(info: tarfile.TarInfo) -> tarfile.TarInfo | None:
    if is_excluded(PurePosixPath(info.name).name):
        return None
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return info


def package_dataset(dataset_dir: Path, output_dir: Path) -> Path:
    """Write the archive of one dataset directory and return its path."""
    dataset_dir = Path(dataset_dir).resolve()
    archive = Path(output_dir) / f"{dataset_dir.name}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(dataset_dir, arcname=dataset_dir.name, filter=_clean_member)
    return archive


def main():
    parser = argparse.ArgumentParser(description="Package exported datasets as release archives")
    parser.add_argument("datasets", nargs="+", help="Dataset directories to package")
    parser.add_argument("--output-dir", type=str, default="dist", help="Directory for the archives (default: dist)")
    args = parser.parse_args()

    names = [Path(dataset).resolve().name for dataset in args.datasets]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        sys.exit(f"ERROR: datasets would overwrite each other's archive: {', '.join(duplicates)}")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for dataset in args.datasets:
        archive = package_dataset(Path(dataset), output_dir)
        print(f"  {archive} ({archive.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
