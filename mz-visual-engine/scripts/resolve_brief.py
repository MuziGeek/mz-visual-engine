#!/usr/bin/env python3
"""Resolve a structured mz.intent/1 input into mz.visual-brief/1."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from engine_lib import load_catalog, resolve_intent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    intent = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = resolve_intent(intent, load_catalog())
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
