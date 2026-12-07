#!/usr/bin/env python3
"""Audit a public Vita repository for private, secret, or restricted content."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
TEXT_SUFFIXES = {
    "",
    ".cff",
    ".csv",
    ".gitignore",
    ".json",
    ".jsonl",
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".yml",
    ".yaml",
}
BINARY_DENY_SUFFIXES = {
    ".7z",
    ".avi",
    ".bin",
    ".gif",
    ".jpeg",
    ".jpg",
    ".m4a",
    ".mkv",
    ".mov",
    ".mp3",
    ".mp4",
    ".pdf",
    ".png",
    ".tar",
    ".tgz",
    ".wav",
    ".webm",
    ".zip",
}
FORBIDDEN_PATH_PARTS = {
    "annotator-map",
    "annotator-maps",
    "coordinator-private",
    "gold",
    "human-responses",
    "private",
    "raw-responses",
    "receipt",
    "receipts",
    "restricted-media",
}
ALLOWLIST_PATHS = {
    Path("examples/gold.synthetic.jsonl"),
}
SENSITIVE_CONTENT_PATTERNS = {
    "absolute_user_path": re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\Users\\)"),
    "credential": re.compile(
        r"(?i)(?:api[_-]?key|access[_-]?token|secret[_-]?key|authorization)\s*[:=]\s*"
        r"[\"']?(?!REDACTED|PLACEHOLDER|EXAMPLE)[A-Za-z0-9_./+=-]{12,}"
        r"|\bsk-[A-Za-z0-9_-]{12,}"
        r"|\bAKID[A-Za-z0-9]{12,}"
    ),
    "signed_url": re.compile(
        r"(?i)https?://[^\s)\"']+[?&](?:signature|x-amz-signature|token|key-pair-id)="
    ),
}
FORBIDDEN_CONTENT_PATTERNS = {
    "private_artifact_label": re.compile(
        r"(?i)(?:coordinator-private|raw[-_ ]human[-_ ]responses|"
        r"annotator[-_ ](?:identity[-_ ])?map)"
    ),
}
POLICY_TEXT_ALLOWLIST = {
    Path(".gitignore"),
    Path("CONTRIBUTING.md"),
    Path("README.md"),
    Path("audit_public_repo.py"),
    Path("docs/BENCHMARK.md"),
    Path("docs/DATA.md"),
    Path("docs/ETHICS.md"),
    Path("docs/QUICKSTART.md"),
    Path("release-notes/v1.0.0.md"),
}
PATTERN_FIXTURE_ALLOWLIST = {
    Path("audit_public_repo.py"),
    Path("tests/test_public_boundary.py"),
}


def _finding(path: Path, rule: str, detail: str) -> dict[str, str]:
    return {"path": path.as_posix(), "rule": rule, "detail": detail}


def inspect_relative_path(path: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    normalized = {part.lower() for part in path.parts}
    if path not in ALLOWLIST_PATHS and normalized & FORBIDDEN_PATH_PARTS:
        findings.append(_finding(path, "forbidden_path", "private/restricted path component"))
    if path.suffix.lower() in BINARY_DENY_SUFFIXES:
        findings.append(_finding(path, "binary_or_archive", f"suffix {path.suffix} is not public"))
    return findings


def inspect_text(path: Path, text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for rule, pattern in SENSITIVE_CONTENT_PATTERNS.items():
        if path in PATTERN_FIXTURE_ALLOWLIST:
            continue
        if pattern.search(text):
            findings.append(_finding(path, rule, "sensitive pattern detected"))
    if path not in ALLOWLIST_PATHS and path not in POLICY_TEXT_ALLOWLIST:
        for rule, pattern in FORBIDDEN_CONTENT_PATTERNS.items():
            if pattern.search(text):
                findings.append(_finding(path, rule, "private artifact marker detected"))
    return findings


def audit_repository(root: Path) -> dict[str, Any]:
    root = root.resolve()
    findings: list[dict[str, str]] = []
    manifest: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(
            part in EXCLUDED_DIRS or part.endswith(".egg-info")
            for part in relative.parts
        ):
            continue
        if relative.name in {"PUBLIC_REPO_AUDIT.json", "PUBLIC_REPO_MANIFEST.json"}:
            continue
        findings.extend(inspect_relative_path(relative))
        data = path.read_bytes()
        manifest.append(
            {
                "path": relative.as_posix(),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
        if path.suffix.lower() in TEXT_SUFFIXES:
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                findings.append(_finding(relative, "non_utf8_text", "text file is not UTF-8"))
                continue
            findings.extend(inspect_text(relative, text))
        elif path.suffix.lower() not in BINARY_DENY_SUFFIXES:
            findings.append(
                _finding(relative, "unknown_file_type", f"unreviewed suffix {path.suffix}")
            )

    return {
        "schema": "vita-public-repo-audit-v1",
        "status": "PASS" if not findings else "FAIL",
        "files": len(manifest),
        "checks": [
            "private/restricted path components",
            "media/archive/binary suffixes",
            "credentials and secret-like tokens",
            "signed URLs",
            "absolute user paths",
            "private artifact markers",
            "UTF-8 and reviewed file types",
        ],
        "findings": findings,
        "manifest": manifest,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--write-report", type=Path)
    parser.add_argument("--write-manifest", type=Path)
    args = parser.parse_args()
    result = audit_repository(args.root)
    if args.write_report:
        report = {key: value for key, value in result.items() if key != "manifest"}
        args.write_report.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    if args.write_manifest:
        args.write_manifest.write_text(
            json.dumps(
                {"schema": "vita-public-repo-manifest-v1", "files": result["manifest"]},
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
    if result["status"] == "PASS":
        print(f"PASS_PUBLIC_REPO_AUDIT files={result['files']}")
        return 0
    print(json.dumps(result["findings"], indent=2))
    print("FAIL_PUBLIC_REPO_AUDIT")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

