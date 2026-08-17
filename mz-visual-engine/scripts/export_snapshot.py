#!/usr/bin/env python3
"""Export a minimal, hash-locked Engine subset for a standalone Asset Skill."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from engine_lib import ENGINE_VERSION, PACKAGE_ROOT, catalog_hash, digest, load_catalog, tree_hash


TARGETS = {
    "icon": {"profiles": {"icon-ui", "icon-spot"}},
    "illustration": {"profiles": {"knowledge-illustration"}},
    "zine": {"profiles": {"photo-reconstruction"}},
    "readme": {"profiles": {"readme-visual"}},
    "system": {"profiles": {"icon-ui", "icon-spot", "knowledge-illustration", "photo-reconstruction", "readme-visual"}},
}


def selected_files(target: str) -> list[Path]:
    selection = TARGETS[target]
    catalog = load_catalog()
    preset_ids = {
        preset_id
        for profile_id in selection["profiles"]
        for preset_id in catalog["profiles"][profile_id]["supportedPresets"]
        if catalog["presets"][preset_id]["status"] == "APPROVED_FOR_SKILL_OPERATION"
    }
    modifier_ids = {
        modifier_id
        for preset_id in preset_ids
        for modifier_id in catalog["presets"][preset_id]["allowedModifiers"]
        if selection["profiles"].intersection(catalog["modifiers"][modifier_id]["allowedProfiles"])
    }
    token_ids = {catalog["presets"][preset_id].get("tokensRef") for preset_id in preset_ids} - {None}
    files = [
        PACKAGE_ROOT / "schemas" / "mz-contracts-v1.json",
        PACKAGE_ROOT / "references" / "core.md",
        PACKAGE_ROOT / "references" / "contracts.md",
        PACKAGE_ROOT / "references" / "evaluation.md",
        PACKAGE_ROOT / "scripts" / "engine_lib.py",
        PACKAGE_ROOT / "scripts" / "verify_snapshot.py",
    ]
    files.extend(PACKAGE_ROOT / "styles" / "presets" / f"{item}.json" for item in sorted(preset_ids))
    files.extend(PACKAGE_ROOT / "styles" / "modifiers" / f"{item}.json" for item in sorted(modifier_ids))
    files.extend(PACKAGE_ROOT / "tokens" / f"{item}.json" for item in sorted(token_ids))
    files.extend(PACKAGE_ROOT / "profiles" / f"{item}.json" for item in sorted(selection["profiles"]))
    source_ids = {
        source_id
        for preset_id in preset_ids
        for source_id in catalog["presets"][preset_id].get("lineage", {}).get("sources", [])
    }
    adapter_ids = {adapter_id for adapter_id, adapter in catalog["adapters"].items() if adapter["targetPreset"] in preset_ids}
    source_ids.update(catalog["adapters"][adapter_id]["sourceId"] for adapter_id in adapter_ids)
    files.extend(PACKAGE_ROOT / "sources" / f"{item}.json" for item in sorted(source_ids))
    files.extend(PACKAGE_ROOT / "styles" / "adapters" / f"{item}.json" for item in sorted(adapter_ids))
    if source_ids:
        files.append(PACKAGE_ROOT / "references" / "third-party-notices.md")
    return files


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=sorted(TARGETS), required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--update", action="store_true", help="update an existing managed snapshot without deleting files")
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if output.exists():
        if any(output.iterdir()) and not args.update:
            raise SystemExit(f"refusing to overwrite non-empty snapshot directory: {output}")
    else:
        output.mkdir(parents=True)
    files = selected_files(args.target)
    for source in files:
        relative = source.relative_to(PACKAGE_ROOT)
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    entries = [{"path": file.relative_to(PACKAGE_ROOT).as_posix(), "sha256": digest(file)} for file in files]
    snapshot_hash = tree_hash(output, [output / entry["path"] for entry in entries])
    source_catalog_hash = catalog_hash(load_catalog())
    manifest = {
        "format": "mz.engine-snapshot/1",
        "engineVersion": ENGINE_VERSION,
        "target": args.target,
        "sourceCatalogHash": source_catalog_hash,
        "files": entries,
        "snapshotHash": snapshot_hash,
        "compat": {
            "format": "mz.engine-compat/1",
            "engineVersion": ENGINE_VERSION,
            "target": args.target,
            "snapshotHash": snapshot_hash,
            "sourceCatalogHash": source_catalog_hash,
        },
    }
    (output / "engine-snapshot.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
