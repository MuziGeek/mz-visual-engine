#!/usr/bin/env python3
"""Validate a resolved visual brief without generating an asset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from engine_lib import ContractError, load_catalog, validate_brief


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("brief")
    args = parser.parse_args()
    try:
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        validate_brief(brief, load_catalog())
    except (OSError, json.JSONDecodeError, ContractError) as exc:
        print(f"INVALID: {exc}")
        return 1
    print("VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
