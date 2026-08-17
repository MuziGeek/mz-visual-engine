#!/usr/bin/env python3
"""Validate the Engine catalog and bundled calibration manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from engine_lib import ContractError, PACKAGE_ROOT, load_catalog


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main() -> int:
    try:
        catalog = load_catalog()
        golden_file = PACKAGE_ROOT / "assets" / "goldens" / "manifest.json"
        goldens = json.loads(golden_file.read_text(encoding="utf-8"))
        if goldens.get("format") != "mz.golden-manifest/1":
            raise ContractError("invalid golden manifest format")
        distribution = goldens.get("distribution", {})
        if distribution.get("status") != "APPROVED_FOR_SKILL_OPERATION" or distribution.get("license") != "MZ Reference Asset License 1.0":
            raise ContractError("invalid golden distribution")
        for item in goldens.get("assets", []):
            file = golden_file.parent / item["file"]
            if not file.is_file() or digest(file) != item.get("sha256"):
                raise ContractError(f"golden hash mismatch: {item.get('id')}")
        if set(catalog["presets"]) != {"mz-line-v1", "mz-crayon-base-v1", "mz-zine-foundation-v1", "mz-readme-project-native-v1", "mz-block-v1", "mz-filled-v1", "mz-colorblock-v1", "mz-isometric-v1", "mz-voxel-macro-v1", "mz-cartoon-v1", "mz-soft-3d-v1", "mz-sticker-v1", "mz-realistic-v1", "mz-animal-badge-v1"}:
            raise ContractError("unexpected v2.0 preset catalog")
        if set(catalog["modifiers"]) != {"mz-quiet-v1", "mz-warm-v1", "mz-handcrafted-v1"}:
            raise ContractError("unexpected v2.0 modifier catalog")
        if set(catalog["tokens"]) != {"mz-neutral-core-v1"}:
            raise ContractError("unexpected v2.0 token catalog")
        if set(catalog["profiles"]) != {"icon-ui", "icon-spot", "knowledge-illustration", "photo-reconstruction", "readme-visual"}:
            raise ContractError("unexpected v2.0 profile catalog")
        if set(catalog["sources"]) != {"oil-icon", "voxel-icon"} or len(catalog["adapters"]) != 10:
            raise ContractError("unexpected source or adapter catalog")
    except (OSError, json.JSONDecodeError, ContractError) as exc:
        print(f"ENGINE VALIDATION FAILED: {exc}")
        return 1
    print("MZ Visual Engine validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
