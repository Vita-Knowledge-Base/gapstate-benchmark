#!/usr/bin/env python3
"""Generate deterministic public-repository audit and manifest artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", nargs="?", type=Path, default=Path(__file__).resolve().parent
    )
    args = parser.parse_args()
    root = args.root.resolve()
    audit_script = root / "audit_public_repo.py"
    command = [
        sys.executable,
        str(audit_script),
        str(root),
        "--write-report",
        str(root / "PUBLIC_REPO_AUDIT.json"),
        "--write-manifest",
        str(root / "PUBLIC_REPO_MANIFEST.json"),
    ]
    result = subprocess.run(command, check=False)
    if result.returncode:
        return result.returncode
    print("BUILT_PUBLIC_REPO_METADATA")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
