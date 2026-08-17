#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from engine_lib import ENGINE_VERSION, PACKAGE_ROOT, ContractError, load_catalog, resolve_intent, validate_brief


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()

    def intent(self, profile: str, preset: str, modifiers: list[str] | None = None, size: int | None = None) -> dict:
        asset = {"profile": profile}
        if size is not None:
            asset["size"] = size
        return {
            "format": "mz.intent/1",
            "request": "A developer-facing design request",
            "asset": asset,
            "style": {"preset": preset, "modifiers": modifiers or []},
            "intent": {"purpose": "product", "audience": "developer", "emotion": ["quiet"], "complexity": "low"},
            "content": {"concepts": ["search"], "lockedLabels": []},
        }

    def test_minimal_handcrafted_resolves(self):
        brief = resolve_intent(self.intent("icon-ui", "mz-line-v1", ["mz-handcrafted-v1"], 24), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["style"]["preset"]["family"], "minimal")
        self.assertEqual(brief["target"]["skill"], "mz-icon-design")
        self.assertTrue(all(isinstance(item, str) for item in brief["generation"]["requirements"]))
        validate_brief(brief, self.catalog)

    def test_duplicate_axis_fails_closed(self):
        duplicate = self.intent("icon-ui", "mz-line-v1", ["mz-quiet-v1", "mz-quiet-v1"], 24)
        self.assertEqual(resolve_intent(duplicate, self.catalog)["status"], "STYLE_CONFLICT")

    def test_unsupported_illustration_stops(self):
        brief = resolve_intent(self.intent("knowledge-illustration", "mz-block-v1"), self.catalog)
        self.assertEqual(brief["status"], "UNSUPPORTED_COMBINATION")

    def test_public_crayon_base_is_identity_neutral(self):
        brief = resolve_intent(self.intent("knowledge-illustration", "mz-crayon-base-v1", ["mz-quiet-v1"]), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-crayon-illustrations", "mode": "knowledge-illustration"})
        self.assertEqual(brief["style"]["tokens"]["id"], "mz-neutral-core-v1")
        self.assertNotIn("characterProfile", brief)
        self.assertIn("private identity assets", brief["generation"]["avoid"])

    def test_photo_reconstruction_routes_to_zine(self):
        brief = resolve_intent(self.intent("photo-reconstruction", "mz-zine-foundation-v1", ["mz-quiet-v1"]), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-minimal-zine-reconstruction", "mode": "photo-reconstruction"})

    def test_readme_visual_routes_without_owner_identity(self):
        brief = resolve_intent(self.intent("readme-visual", "mz-readme-project-native-v1", ["mz-quiet-v1"]), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-beautify-readme", "mode": "readme"})
        self.assertEqual(brief["style"]["tokens"]["id"], "mz-neutral-core-v1")
        self.assertNotIn("characterProfile", brief)
        self.assertIn("owner-derived identity", brief["generation"]["avoid"])

    def test_engine_compat_records_source_catalog(self):
        brief = resolve_intent(self.intent("icon-ui", "mz-line-v1", size=24), self.catalog)
        self.assertEqual(brief["engineCompat"]["sourceCatalogHash"], brief["engineCompat"]["snapshotHash"])
        self.assertEqual(len(brief["engineCompat"]["sourceCatalogHash"]), 64)

    def test_profile_size_fails_closed(self):
        brief = resolve_intent(self.intent("icon-ui", "mz-line-v1", size=48), self.catalog)
        self.assertEqual(brief["status"], "UNSUPPORTED_COMBINATION")

    def test_snapshot_export_and_verify(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "snapshot"
            export = subprocess.run([sys.executable, str(PACKAGE_ROOT / "scripts" / "export_snapshot.py"), "--target", "icon", "--output", str(destination)], text=True, capture_output=True)
            self.assertEqual(export.returncode, 0, export.stderr)
            verify = subprocess.run([sys.executable, str(PACKAGE_ROOT / "scripts" / "verify_snapshot.py"), str(destination)], text=True, capture_output=True)
            self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
            source = destination / "styles" / "presets" / "mz-line-v1.json"
            source.write_text(source.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            verify = subprocess.run([sys.executable, str(PACKAGE_ROOT / "scripts" / "verify_snapshot.py"), str(destination)], text=True, capture_output=True)
            self.assertNotEqual(verify.returncode, 0)

    def test_all_five_snapshot_targets_export(self):
        with tempfile.TemporaryDirectory() as temp:
            for target in ("icon", "illustration", "zine", "readme", "system"):
                destination = Path(temp) / target
                export = subprocess.run([sys.executable, str(PACKAGE_ROOT / "scripts" / "export_snapshot.py"), "--target", target, "--output", str(destination)], text=True, capture_output=True)
                self.assertEqual(export.returncode, 0, export.stderr)
                manifest = json.loads((destination / "engine-snapshot.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["compat"]["sourceCatalogHash"], manifest["sourceCatalogHash"])

    def test_approved_realistic_resolves_and_keeps_originality_boundaries(self):
        preset = self.catalog["presets"]["mz-realistic-v1"]
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertIn("people", preset["rules"]["avoid"])
        self.assertIn("product replicas", preset["rules"]["avoid"])
        brief = resolve_intent(self.intent("icon-spot", "mz-realistic-v1", ["mz-quiet-v1"], 96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})
        self.assertEqual(resolve_intent(self.intent("knowledge-illustration", "mz-realistic-v1"), self.catalog)["status"], "UNSUPPORTED_COMBINATION")
        self.assertEqual(resolve_intent(self.intent("icon-spot", "mz-realistic-v1", ["mz-warm-v1"], 96), self.catalog)["status"], "STYLE_CONFLICT")

    def test_voxel_macro_v11_uses_a_testable_low_density_contract(self):
        preset = self.catalog["presets"]["mz-voxel-macro-v1"]
        self.assertEqual(preset["version"], "1.1.0")
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertNotIn("12 to 30", preset["rules"]["geometry"])
        self.assertIn("coarse orthographic grid", preset["rules"]["geometry"])
        self.assertIn("two or three identity cues", preset["rules"]["detailBudget"])

    def test_sticker_v11_keeps_depth_flat_and_bounds_tonal_modelling(self):
        preset = self.catalog["presets"]["mz-sticker-v1"]
        self.assertEqual(preset["version"], "1.1.0")
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertEqual(preset["rules"]["depth"], "flat")
        self.assertIn("approximately ten percent", preset["rules"]["texture"])
        self.assertIn("3D extrusion", preset["rules"]["avoid"])

    def test_cartoon_v11_keeps_a_flat_non_mascot_boundary(self):
        preset = self.catalog["presets"]["mz-cartoon-v1"]
        self.assertEqual(preset["version"], "1.1.0")
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertEqual(preset["rules"]["depth"], "flat")
        self.assertIn("approximately ten percent", preset["rules"]["texture"])
        self.assertIn("fixed mascot", preset["rules"]["avoid"])
        self.assertIn("3D extrusion", preset["rules"]["avoid"])

    def test_animal_badge_v11_keeps_identity_and_badge_boundaries(self):
        preset = self.catalog["presets"]["mz-animal-badge-v1"]
        self.assertEqual(preset["version"], "1.1.0")
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertEqual(preset["rules"]["depth"], "flat")
        self.assertIn("each concept uses a different animal", preset["rules"]["geometry"])
        self.assertIn("approximately ten percent", preset["rules"]["texture"])
        self.assertIn("existing cat identity", preset["rules"]["avoid"])
        self.assertIn("game achievement styling", preset["rules"]["avoid"])

    def test_approved_animal_badge_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-animal-badge-v1", ["mz-warm-v1"], 96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})
        self.assertEqual(resolve_intent(self.intent("knowledge-illustration", "mz-animal-badge-v1"), self.catalog)["status"], "UNSUPPORTED_COMBINATION")
        self.assertEqual(resolve_intent(self.intent("icon-spot", "mz-animal-badge-v1", ["mz-handcrafted-v1"], 96), self.catalog)["status"], "STYLE_CONFLICT")

    def test_approved_cartoon_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-cartoon-v1", ["mz-warm-v1"], 96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})
        self.assertEqual(resolve_intent(self.intent("knowledge-illustration", "mz-cartoon-v1"), self.catalog)["status"], "UNSUPPORTED_COMBINATION")
        self.assertEqual(resolve_intent(self.intent("icon-spot", "mz-cartoon-v1", ["mz-handcrafted-v1"], 96), self.catalog)["status"], "STYLE_CONFLICT")

    def test_approved_sticker_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-sticker-v1", ["mz-warm-v1"], 96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})
        self.assertEqual(resolve_intent(self.intent("knowledge-illustration", "mz-sticker-v1"), self.catalog)["status"], "UNSUPPORTED_COMBINATION")
        self.assertEqual(resolve_intent(self.intent("icon-spot", "mz-sticker-v1", ["mz-handcrafted-v1"], 96), self.catalog)["status"], "STYLE_CONFLICT")

    def test_approved_voxel_macro_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-voxel-macro-v1", ["mz-quiet-v1"], 96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})
        self.assertEqual(resolve_intent(self.intent("knowledge-illustration", "mz-voxel-macro-v1"), self.catalog)["status"], "UNSUPPORTED_COMBINATION")
        self.assertEqual(resolve_intent(self.intent("icon-spot", "mz-voxel-macro-v1", ["mz-warm-v1"], 96), self.catalog)["status"], "STYLE_CONFLICT")

    def test_approved_colorblock_v11_has_bounded_tonal_modelling(self):
        preset = self.catalog["presets"]["mz-colorblock-v1"]
        self.assertEqual(preset["version"], "1.1.0")
        self.assertEqual(preset["status"], "APPROVED_FOR_SKILL_OPERATION")
        self.assertEqual(preset["rules"]["depth"], "shallow tonal modelling")
        self.assertEqual(preset["rules"]["color"]["tonalModelling"]["maximumPercent"], 12)

    def test_approved_soft_3d_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-soft-3d-v1", size=96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})

    def test_approved_filled_resolves(self):
        brief = resolve_intent(self.intent("icon-ui", "mz-filled-v1", size=24), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "svg"})

    def test_approved_colorblock_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-colorblock-v1", size=96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})

    def test_approved_isometric_resolves(self):
        brief = resolve_intent(self.intent("icon-spot", "mz-isometric-v1", size=96), self.catalog)
        self.assertEqual(brief["status"], "RESOLVED")
        self.assertEqual(brief["target"], {"skill": "mz-icon-design", "mode": "spot"})

    def test_source_and_adapter_catalog(self):
        self.assertEqual(set(self.catalog["sources"]), {"oil-icon", "voxel-icon"})
        self.assertEqual(len(self.catalog["adapters"]), 10)
        self.assertEqual(self.catalog["adapters"]["oil-linear"]["targetPreset"], "mz-line-v1")
        self.assertEqual(self.catalog["adapters"]["voxel-macro"]["status"], "MAPPED_TO_EXISTING")
        self.assertEqual(self.catalog["adapters"]["oil-sticker"]["status"], "MAPPED_TO_EXISTING")
        self.assertEqual(self.catalog["adapters"]["oil-cartoon"]["status"], "MAPPED_TO_EXISTING")
        self.assertEqual(self.catalog["adapters"]["oil-animal-badge"]["status"], "MAPPED_TO_EXISTING")
        self.assertEqual(self.catalog["adapters"]["oil-realistic"]["status"], "MAPPED_TO_EXISTING")
        self.assertEqual(self.catalog["presets"]["mz-voxel-macro-v1"]["rules"]["avoid"].count("Oreo-derived palettes"), 1)

    def test_brief_version_mismatch_fails(self):
        brief = resolve_intent(self.intent("icon-ui", "mz-line-v1", size=24), self.catalog)
        self.assertEqual(brief["engineVersion"], ENGINE_VERSION)
        brief["engineVersion"] = "1.1.0"
        with self.assertRaises(ContractError):
            validate_brief(brief, self.catalog)

    def test_review_approval_is_hash_and_evidence_bound(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            evidence = root / "icon.png"; evidence.write_bytes(b"candidate-bytes")
            manifest = root / "review-manifest.json"
            manifest.write_text(json.dumps({
                "preset": {"id": "mz-soft-3d-v1"}, "status": "READY_FOR_REVIEW", "decision": "PENDING",
                "files": [{"path": "icon.png", "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()}],
            }, indent=2) + "\n", encoding="utf-8")
            approval = f"APPROVE mz-soft-3d-v1 {hashlib.sha256(manifest.read_bytes()).hexdigest()}"
            command = [sys.executable, str(PACKAGE_ROOT / "scripts" / "validate_review_approval.py"), str(manifest), "--approval", approval]
            self.assertEqual(subprocess.run(command, text=True, capture_output=True).returncode, 0)
            evidence.write_bytes(b"drift")
            self.assertNotEqual(subprocess.run(command, text=True, capture_output=True).returncode, 0)

    def test_review_approval_rejects_raw_and_superseded_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"; raw.mkdir()
            evidence = raw / "works-round1.png"; evidence.write_bytes(b"candidate-bytes")
            manifest = root / "review-manifest.json"
            manifest.write_text(json.dumps({
                "preset": {"id": "mz-voxel-macro-v1"}, "status": "READY_FOR_REVIEW", "decision": "PENDING",
                "files": [{"path": "raw/works-round1.png", "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()}],
            }, indent=2) + "\n", encoding="utf-8")
            approval = f"APPROVE mz-voxel-macro-v1 {hashlib.sha256(manifest.read_bytes()).hexdigest()}"
            command = [sys.executable, str(PACKAGE_ROOT / "scripts" / "validate_review_approval.py"), str(manifest), "--approval", approval]
            self.assertNotEqual(subprocess.run(command, text=True, capture_output=True).returncode, 0)

    def test_review_page_accepts_bom_encoded_approval_record(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            candidate = root / "soft-3d"; candidate.mkdir()
            (candidate / "single-v1").mkdir()
            (candidate / "single-v1" / "contact-sheet.png").write_bytes(b"placeholder")
            (candidate / "review-manifest.json").write_text(json.dumps({
                "preset": {"id": "mz-soft-3d-v1"}, "engineVersion": ENGINE_VERSION, "status": "READY_FOR_REVIEW", "decision": "PENDING", "reviewItems": [],
            }), encoding="utf-8")
            (candidate / "golden-approval.json").write_text(json.dumps({"decision": "APPROVED_FOR_SKILL_OPERATION"}), encoding="utf-8-sig")
            command = [sys.executable, str(PACKAGE_ROOT / "scripts" / "render_review_pages.py"), str(root)]
            self.assertEqual(subprocess.run(command, text=True, capture_output=True).returncode, 0)

    def test_explicit_review_manifest_rejects_process_material(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"; raw.mkdir()
            (raw / "candidate.png").write_bytes(b"candidate-bytes")
            command = [
                sys.executable, str(PACKAGE_ROOT / "scripts" / "create_review_manifest.py"),
                "--preset", "mz-voxel-macro-v1", "--candidate-dir", str(root),
                "--evidence", str(raw), "--status", "READY_FOR_REVIEW",
            ]
            self.assertNotEqual(subprocess.run(command, text=True, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
