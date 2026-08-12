#!/usr/bin/env python3
"""Validate a hash-bound manual Golden approval without mutating any asset."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from engine_lib import digest


FORBIDDEN_PATH_PARTS = {"raw", "keyed", "failed", "rejected", "deprecated"}


def validate_evidence_paths(data: dict) -> None:
    files = data.get("files", [])
    if not isinstance(files, list) or not files:
        raise SystemExit("review manifest requires non-empty evidence")
    for item in files:
        relative = item.get("path") if isinstance(item, dict) else None
        if not isinstance(relative, str) or not relative:
            raise SystemExit("review evidence path must be a non-empty string")
        parts = tuple(part.lower() for part in Path(relative).parts)
        if any(part in FORBIDDEN_PATH_PARTS for part in parts):
            raise SystemExit(f"review evidence may not bind process material: {relative}")
        if re.search(r"(?:^|[-_])round(?:[-_]|$|\d)", Path(relative).name, re.IGNORECASE):
            raise SystemExit(f"review evidence may not bind superseded rounds: {relative}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--approval", required=True)
    args = parser.parse_args()
    path = Path(args.manifest).resolve()
    if (path.parent / "golden-approval.json").is_file():
        raise SystemExit("candidate already has a recorded Golden decision")
    raw = path.read_bytes()
    manifest_hash = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw)
    expected = f"APPROVE {data['preset']['id']} {manifest_hash}"
    if args.approval.strip() != expected:
        raise SystemExit(f"approval must exactly match: {expected}")
    if data.get("status") != "READY_FOR_REVIEW" or data.get("decision") != "PENDING":
        raise SystemExit("only a pending READY_FOR_REVIEW manifest may be approved")
    validate_evidence_paths(data)
    for item in data.get("files", []):
        file = path.parent / item["path"]
        if not file.is_file() or digest(file) != item.get("sha256"):
            raise SystemExit(f"candidate file drift: {item.get('path')}")
    print("VALID APPROVAL")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
