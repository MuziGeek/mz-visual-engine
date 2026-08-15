#!/usr/bin/env python3
"""Validate the public mz-visual-engine repository and its payload hash."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ID = ROOT.name
PAYLOAD = ROOT / SKILL_ID
MANIFEST = ROOT / "PUBLIC_MANIFEST.json"
ALLOWED_ROOTS = {".gitattributes", ".github", ".gitignore", "ASSET_LICENSE.md", "LICENSE", "NOTICE.md", "PUBLIC_MANIFEST.json", "README.md", "README.zh-CN.md", "docs", SKILL_ID, "tools"}
FORBIDDEN_PARTS = {"raw", "rejected", "evaluation", "__pycache__", ".pytest_cache"}
TEXT_NAMES = {"LICENSE", ".gitignore", ".gitattributes"}
TEXT_EXTENSIONS = {".json", ".md", ".py", ".svg", ".yaml", ".yml", ".txt"}
BINARY_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
FORBIDDEN_TEXT = (
    (re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[a-z0-9_\-]{16,}"), "possible secret"),
    (re.compile(r"(?i)[a-z]:\\(?:users|gitproject|muzi)\\", re.ASCII), "Windows absolute path"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "email address"),
)


def normalized_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def digest(path: Path) -> str:
    return hashlib.sha256(normalized_bytes(path)).hexdigest()


def repository_files() -> list[Path]:
    files = (
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and ".git" not in path.relative_to(ROOT).parts
        and "release" not in path.relative_to(ROOT).parts
        and not FORBIDDEN_PARTS.intersection(part.lower() for part in path.relative_to(ROOT).parts)
    )
    return sorted(files, key=lambda path: path.relative_to(ROOT).as_posix())


def tree_hash() -> str:
    files = [file for file in repository_files() if PAYLOAD in file.parents]
    rows = [f"{file.relative_to(PAYLOAD).as_posix()}\t{digest(file)}\n" for file in files]
    return hashlib.sha256("".join(rows).encode("utf-8")).hexdigest()


def main() -> int:
    errors: list[str] = []
    if not (PAYLOAD / "SKILL.md").is_file():
        errors.append("missing Skill payload")
    for file in repository_files():
        relative = file.relative_to(ROOT)
        if relative.parts[0] not in ALLOWED_ROOTS:
            errors.append(f"unexpected root path: {relative.as_posix()}")
        if FORBIDDEN_PARTS.intersection(part.lower() for part in relative.parts):
            errors.append(f"forbidden path: {relative.as_posix()}")
        if file.suffix.lower() in BINARY_EXTENSIONS:
            if "assets" not in {part.lower() for part in relative.parts}:
                errors.append(f"binary outside assets: {relative.as_posix()}")
            continue
        if file.name not in TEXT_NAMES and file.suffix.lower() not in TEXT_EXTENSIONS:
            errors.append(f"undeclared file type: {relative.as_posix()}")
            continue
        text = file.read_text(encoding="utf-8", errors="replace")
        for pattern, label in FORBIDDEN_TEXT:
            if pattern.search(text):
                errors.append(f"{relative.as_posix()}: {label}")
    skill = (PAYLOAD / "SKILL.md").read_text(encoding="utf-8")
    if not skill.startswith("---\n"):
        errors.append("SKILL.md lacks frontmatter")
    else:
        _, frontmatter, _ = skill.split("---\n", 2)
        keys = [line.split(":", 1)[0] for line in frontmatter.splitlines() if ":" in line]
        if keys != ["name", "description"] or f"name: {SKILL_ID}" not in frontmatter:
            errors.append("SKILL.md frontmatter is invalid")
    if not (PAYLOAD / "LICENSE").is_file():
        errors.append("payload lacks LICENSE")
    agent = (PAYLOAD / "agents" / "openai.yaml")
    if not agent.is_file() or f"Use ${SKILL_ID}" not in agent.read_text(encoding="utf-8"):
        errors.append("agents/openai.yaml is invalid")
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        expected = tree_hash()
        if manifest.get("format") != "mz.public-skill/1" or manifest.get("version") != "1.2.0":
            errors.append("invalid public manifest format or version")
        if manifest.get("repository") != "MuziGeek/mz-visual-engine":
            errors.append("public manifest repository mismatch")
        if manifest.get("skill", {}).get("id") != SKILL_ID or manifest.get("skill", {}).get("directory") != SKILL_ID:
            errors.append("public manifest Skill identity mismatch")
        if manifest.get("skill", {}).get("treeHash") != expected:
            errors.append(f"skill tree hash mismatch: expected {expected}")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"cannot read public manifest: {exc}")
    if errors:
        print("PUBLIC VALIDATION FAILED", file=sys.stderr)
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print("Public release validation passed: mz-visual-engine")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
