#!/usr/bin/env python3
"""Create a hash-bound local review manifest for one MZ style candidate."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from engine_lib import ENGINE_VERSION, digest, load_catalog


REVIEW_ITEMS = {
    "mz-filled-v1": ["16/24/32px readability", "negative space and optical weight", "no third-party resemblance"],
    "mz-colorblock-v1": ["three-colour restraint", "8-12% shallow tonal modelling", "single clear metaphor", "distinct from Filled and Soft 3D"],
    "mz-isometric-v1": ["shared camera", "optical scale", "no external grey fringe or ground shadow", "distinct from Block and Soft 3D"],
    "mz-cartoon-v1": ["friendly but not childish", "no fixed character", "single readable metaphor", "approximately ten-percent local tonal modelling without material or volume", "distinct from Sticker, Colorblock, and Soft 3D"],
    "mz-sticker-v1": ["continuous eight-to-twelve-percent warm-white die-cut border", "approximately ten-percent local tonal modelling without volume", "no card, shadow, material texture, or 3D extrusion", "distinct from Cartoon and Colorblock"],
    "mz-realistic-v1": ["one generic object with icon-scale simplification", "no person, brand, product replica, text, or photo imitation", "opaque material preserved without alpha holes, detached fragments, halo, or cast shadow", "48/96px readability"],
    "mz-animal-badge-v1": ["nine different one-off animal metaphors", "no Muzi, cat identity, or recurring mascot", "simple circular badges rather than a game-achievement system", "approximately ten-percent local tonal modelling without material or volume", "48/96px concept readability"],
    "mz-soft-3d-v1": ["shared camera and light", "matte material", "no grid-boundary clipping"],
    "mz-voxel-macro-v1": ["coarse shared-grid silhouette with two or three identity cues", "opaque faces with no alpha seam, detached pixel, or ground shadow", "original semantic colours; no Oreo-derived palette"],
}

FORBIDDEN_EVIDENCE_PATH_PARTS = {"raw", "keyed", "failed", "rejected", "deprecated"}


def assert_reviewable_files(root: Path, files: list[Path]) -> None:
    for file in files:
        relative = file.relative_to(root)
        parts = {part.lower() for part in relative.parts}
        if parts.intersection(FORBIDDEN_EVIDENCE_PATH_PARTS):
            raise SystemExit(f"explicit review evidence may not bind process material: {relative.as_posix()}")
        if "round" in file.stem.lower():
            raise SystemExit(f"explicit review evidence may not bind superseded rounds: {relative.as_posix()}")


def files_in(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted((item for item in path.rglob("*") if item.is_file()), key=lambda item: item.as_posix())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", required=True)
    parser.add_argument("--candidate-dir", required=True)
    parser.add_argument("--icons", help="legacy evidence directory")
    parser.add_argument("--raw", help="legacy evidence directory")
    parser.add_argument("--qa", help="legacy evidence directory")
    parser.add_argument("--evidence", action="append", default=[], help="explicit file or directory to bind into the review manifest")
    parser.add_argument("--supersede-existing", action="store_true", help="preserve the existing output as a superseded historical record")
    parser.add_argument("--status", choices=("READY_FOR_REVIEW", "VALIDATION_FAILED"), required=True)
    parser.add_argument("--output", default="review-manifest.json")
    args = parser.parse_args()
    catalog = load_catalog()
    preset = catalog["presets"].get(args.preset)
    if not preset:
        raise SystemExit(f"unknown preset: {args.preset}")
    root = Path(args.candidate_dir).resolve()
    legacy = [args.icons, args.raw, args.qa]
    supplied = [Path(item).resolve() for item in args.evidence]
    if supplied and any(legacy):
        raise SystemExit("use either --evidence or legacy --icons/--raw/--qa inputs, not both")
    if not supplied:
        if not all(legacy):
            raise SystemExit("provide one or more --evidence inputs")
        supplied = [Path(item).resolve() for item in legacy]
    if any(not item.exists() for item in supplied):
        raise SystemExit("every evidence input must exist")
    all_files = [file for item in supplied for file in files_in(item)]
    if not all_files:
        raise SystemExit("review evidence cannot be empty")
    if args.evidence:
        assert_reviewable_files(root, all_files)
    records = [{"path": file.relative_to(root).as_posix(), "sha256": digest(file)} for file in all_files]
    manifest = {
        "format": "mz.workbench-style-review/1",
        "engineVersion": ENGINE_VERSION,
        "preset": {"id": preset["id"], "version": preset["version"], "rulesHash": digest(Path(preset["_file"]))},
        "status": args.status,
        "decision": "PENDING",
        "concepts": ["home", "works", "notes", "about", "code", "ideas", "experiments", "archive", "contact"],
        "files": records,
        "evidencePolicy": {"selection": "explicit-only", "forbiddenPathParts": ["raw", "keyed", "failed", "rejected", "deprecated"], "forbiddenNameMarkers": ["round"]},
        "automatedChecks": {"png": "passed" if args.status == "READY_FOR_REVIEW" else "failed or pending", "qa": "present"},
        "reviewItems": REVIEW_ITEMS.get(args.preset, []),
    }
    output = root / args.output
    if args.supersede_existing and output.is_file():
        prior_bytes = output.read_bytes()
        prior = json.loads(prior_bytes)
        archived = {**prior, "status": "SUPERSEDED", "decision": "SUPERSEDED", "superseded": {
            "originalManifestSha256": hashlib.sha256(prior_bytes).hexdigest(),
            "reason": "Replaced by an explicit-only review evidence manifest.",
        }}
        archive = root / f"{output.stem}-v1-superseded{output.suffix}"
        archive.write_text(json.dumps(archived, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        historical_page = root / "review-v1-superseded.html"
        preset_id = str(prior.get("preset", {}).get("id", args.preset))
        historical_page.write_text(
            f"<!doctype html><meta charset=\"utf-8\"><title>{preset_id} review superseded</title>"
            f"<h1>{preset_id} historical review</h1><p>SUPERSEDED — this review bound raw or superseded process materials; it cannot be approved.</p>"
            "<p>See <a href=\"review-manifest-v1-superseded.json\">the archived manifest</a> and the current <a href=\"review.html\">review page</a>.</p>\n",
            encoding="utf-8",
        )
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(hashlib.sha256(output.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
