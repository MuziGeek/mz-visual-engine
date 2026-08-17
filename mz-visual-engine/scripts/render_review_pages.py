#!/usr/bin/env python3
"""Render local, manifest-bound Workbench review pages for MZ style candidates."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


STYLE_IMAGES = {
    "mz-filled-v1": "preview.html",
    "mz-colorblock-v1": "raw-v3/normalized/colorblock-sheet-v3.png",
    "mz-isometric-v1": "style-boundary-v2.png",
    "mz-cartoon-v1": "contact-sheet-v2.png",
    "mz-sticker-v1": "contact-sheet-v2.png",
    "mz-realistic-v1": "contact-sheet-v2.png",
    "mz-animal-badge-v1": "contact-sheet-v3.png",
    "mz-soft-3d-v1": "single-v1/contact-sheet.png",
    "mz-voxel-macro-v1": "single-v1/contact-sheet.png",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", help="external-style-candidates directory")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    pending, approved = [], []
    for manifest_path in sorted(root.glob("*/review-manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        preset = manifest["preset"]["id"]
        approval_path = manifest_path.parent / "golden-approval.json"
        approval = json.loads(approval_path.read_text(encoding="utf-8-sig")) if approval_path.is_file() else None
        decision = approval.get("decision") if approval else manifest["decision"]
        displayed_status = decision if approval else manifest["status"]
        image = STYLE_IMAGES.get(preset)
        if not image:
            continue
        manifest_hash = __import__("hashlib").sha256(manifest_path.read_bytes()).hexdigest()
        source = f'<iframe src="{html.escape(image)}"></iframe>' if image.endswith(".html") else f'<img src="{html.escape(image)}" alt="{html.escape(preset)} candidate">'
        items = "".join(f"<li>{html.escape(item)}</li>" for item in manifest.get("reviewItems", []))
        page = f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><title>{html.escape(preset)} review</title>
<style>body{{margin:0;background:#f8f6f1;color:#062446;font:16px system-ui;padding:32px;max-width:1000px}}h1{{margin:0 0 8px}}.status{{font-weight:800;color:#8b6914}}.asset{{margin:24px 0;border:1px solid #ded7c9;border-radius:16px;background:#fffdf9;overflow:hidden}}img,iframe{{display:block;width:100%;aspect-ratio:1;object-fit:contain;border:0;background:#e8e5df}}code{{display:block;overflow-wrap:anywhere;padding:12px;background:#fff;border:1px solid #ded7c9;border-radius:8px}}li{{margin:.45rem 0}}</style>
<h1>{html.escape(preset)}</h1><p class="status">{html.escape(displayed_status)} · decision: {html.escape(decision)}</p>
<div class="asset">{source}</div><h2>Review focus</h2><ul>{items}</ul>
<h2>Hash-bound approval</h2><p>Only approve this exact candidate after visual review. Any evidence drift invalidates the line below.</p>
<code>APPROVE {html.escape(preset)} {manifest_hash}</code>
<p><a href="review-manifest.json">Open review manifest</a> · Engine {html.escape(manifest['engineVersion'])}</p></html>\n'''
        (manifest_path.parent / "review.html").write_text(page, encoding="utf-8")
        entry = {"preset": preset, "manifest": manifest_path.relative_to(root).as_posix(), "decision": decision}
        (approved if approval else pending).append(entry)
        print(manifest_path.parent / "review.html")
    summary = {
        "format": "mz.workbench-style-review-summary/1",
        "productionApproved": ["mz-line-v1", "mz-crayon-base-v1", "mz-block-v1", "mz-soft-3d-v1", "mz-filled-v1", "mz-colorblock-v1", "mz-isometric-v1", "mz-voxel-macro-v1", "mz-sticker-v1", "mz-cartoon-v1", "mz-animal-badge-v1", "mz-realistic-v1", "mz-zine-foundation-v1"],
        "approvedGoldenDecision": approved,
        "pendingGoldenDecision": pending,
        "revisionOrFailureEvidence": [
            "soft-3d/raw/soft-3d-sheet-v1.png", "soft-3d/raw/soft-3d-sheet-v2.png",
            "voxel-macro/raw/voxel-macro-sheet-v2.png", "voxel-macro/raw/voxel-macro-sheet-v3.png",
            "voxel-macro/review-manifest-v1-superseded.json", "voxel-macro/review-v1-superseded.html",
            "sticker/review-manifest-v1-superseded.json", "sticker/review-v1-superseded.html",
            "realistic/review-manifest-v1-superseded.json", "realistic/review-v1-superseded.html",
        ],
    }
    (root / "review-status.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
