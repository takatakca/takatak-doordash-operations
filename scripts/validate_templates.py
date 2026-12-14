#!/usr/bin/env python3
"""Validate the public, header-only merchant-operations templates.

The script deliberately reports file/line and a pattern category only. It never
prints matched values or CSV row contents, which could themselves be private.
"""
from __future__ import annotations

import csv
import io
import re
import subprocess
import sys
from pathlib import Path

EXPECTED_SCHEMAS = {
    "cases.csv": [
        "case_id", "topic", "store_reference", "status", "source_reference",
        "last_verified", "next_action", "owner", "deadline", "amount",
        "currency", "evidence_reference",
    ],
    "financial-statements.csv": [
        "period", "report_type", "scope", "status", "source_file_reference",
        "private_storage_reference", "exported_at", "reconciled_at", "notes",
    ],
    "store-routing.csv": [
        "store_reference", "brand", "location_reference", "current_protocol",
        "requested_protocol", "legacy_provider_status", "replacement_ready",
        "test_status", "last_verified", "next_action",
    ],
}

REQUIRED_GITIGNORE = {
    "private/", "private-data/", "exports/", "financials/", "statements/",
    "customer-data/", ".env", ".env.*", "*.pdf", "*.zip", "*.xlsx", "*.xls",
    "*.log", "*.pem", "*.key",
}
PRIVATE_DIRECTORIES = {
    "private", "private-data", "exports", "financials", "statements",
    "customer-data",
}
FORBIDDEN_SUFFIXES = {".pdf", ".zip", ".xlsx", ".xls", ".log", ".pem", ".key"}
SENSITIVE_PATTERNS = [
    ("email address", re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")),
    ("phone number", re.compile(r"(?<!\d)(?:\+?1[ .-]?)?(?:\(?\d{3}\)?[ .-])\d{3}[ .-]\d{4}(?!\d)")),
    ("long numeric identifier", re.compile(r"(?<!\d)\d{8,}(?!\d)")),
    ("credential", re.compile(r"(?i)\b(?:bearer|basic)\s+[a-z0-9._~+/=-]{12,}")),
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("private Drive link", re.compile(r"https?://drive\.google\.com/(?:file/d|document/d|spreadsheets/d|drive/folders)/", re.I)),
]


def _tracked_paths(root: Path) -> list[Path]:
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=root,
            check=True,
            capture_output=True,
        )
        paths = [Path(item.decode("utf-8")) for item in result.stdout.split(b"\0") if item]
        if paths:
            return paths
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass
    return [
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file() and ".git" not in path.parts
    ]


def validate_repo(root: Path) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    template_dir = root / "templates"

    actual_templates = {path.name for path in template_dir.glob("*.csv")} if template_dir.exists() else set()
    expected_templates = set(EXPECTED_SCHEMAS)
    if actual_templates != expected_templates:
        errors.append("templates/: expected exactly the three documented CSV schemas")

    for filename, expected_header in EXPECTED_SCHEMAS.items():
        path = template_dir / filename
        relative = path.relative_to(root).as_posix()
        if not path.is_file():
            errors.append(f"{relative}: required public template is missing")
            continue
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{relative}: UTF-8 BOM is not allowed")
        try:
            content = raw.decode("utf-8")
            rows = list(csv.reader(io.StringIO(content, newline="")))
        except (UnicodeDecodeError, csv.Error):
            errors.append(f"{relative}: invalid UTF-8 or CSV syntax")
            continue
        if not rows:
            errors.append(f"{relative}: header row is missing")
            continue
        header = rows[0]
        if header != expected_header:
            errors.append(f"{relative}: schema mismatch; expected the documented header order")
        if len(header) != len(set(header)) or any(not item.strip() for item in header):
            errors.append(f"{relative}: blank or duplicate column names")
        if any(any(cell.strip() for cell in row) for row in rows[1:]):
            errors.append(f"{relative}: populated data rows are forbidden in this public repository (row values suppressed)")

    ignore_path = root / ".gitignore"
    if not ignore_path.is_file():
        errors.append(".gitignore: missing private-data guardrails")
    else:
        ignored = {line.strip() for line in ignore_path.read_text(encoding="utf-8").splitlines() if line.strip() and not line.lstrip().startswith("#")}
        if REQUIRED_GITIGNORE - ignored:
            errors.append(".gitignore: missing required private-data patterns")

    for relative in _tracked_paths(root):
        path = root / relative
        if not path.is_file():
            continue
        parts = {part.lower() for part in relative.parts[:-1]}
        if parts & PRIVATE_DIRECTORIES:
            errors.append(f"{relative.as_posix()}: private evidence directory must not be tracked")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            errors.append(f"{relative.as_posix()}: private evidence file type must not be tracked")
        if path.name.lower().startswith(".env") and path.name.lower() != ".env.example":
            errors.append(f"{relative.as_posix()}: environment files must not be tracked")

        try:
            raw = path.read_bytes()
            if len(raw) > 1_000_000 or b"\0" in raw:
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        for line_number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in SENSITIVE_PATTERNS:
                # The work log contains a branch date; other long numeric
                # identifiers remain prohibited everywhere else.
                if relative.as_posix() == "WORKLOG.md" and label == "long numeric identifier":
                    continue
                if pattern.search(line):
                    errors.append(f"{relative.as_posix()}:{line_number}: possible {label}; matched value suppressed")

    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = validate_repo(root)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: three exact header-only templates; private-data guardrails present; no obvious private content detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
