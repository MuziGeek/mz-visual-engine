---
name: mz-visual-engine
description: Resolve public MZ visual direction or an explicitly supplied namespaced visual Extension into a validated, review-first brief. Use when a user asks to choose, compare, combine, or route visual styles across UI icons, spot icons, knowledge illustrations, archival photo reconstructions, or README visuals, or needs a portable mz.visual-brief/1 for another MZ Asset Skill.
---

# MZ Visual Engine

Create a structured visual brief; do not generate, publish, install, or accept an asset.

## Resolve a request

1. Read [MZ Core](references/core.md), then extract purpose, audience, asset profile, display size, emotion, complexity, user-supplied facts, and locked labels.
2. Read [contracts](references/contracts.md), the matching profile in `profiles/`, and the selected Preset under `styles/presets/`. For a source-derived or unavailable direction, also read [the style registry](references/style-registry.md).
3. Select exactly one Base Preset. Add at most one valid Modifier per axis. Core and Profile constraints always win.
4. Write a structured intent JSON, then run `python scripts/resolve_brief.py --input <intent.json> --output <brief.json>`. Add `--extension <explicit-directory>` only when the user invoked a known Extension Skill.
5. Read [evaluation](references/evaluation.md). Hand a `RESOLVED` brief to its `target.skill`; report any other status directly and stop.

## Routing

- `icon-ui` accepts only approved UI Presets and routes to `mz-icon-design`.
- `icon-spot` accepts only approved Spot Presets and routes to `mz-icon-design`.
- `knowledge-illustration` accepts the public `mz-crayon-base-v1` and routes to `mz-crayon-illustrations`.
- `photo-reconstruction` accepts `mz-zine-foundation-v1` and routes to `mz-minimal-zine-reconstruction`.
- `readme-visual` accepts `mz-readme-project-native-v1` and routes to `mz-beautify-readme`; the target Skill still owns repository facts, proof, content order, composition, implementation, localization, and GitHub QA.
- A validated Extension may add namespaced Presets for these public Profiles; it cannot override Core or public IDs.
- Do not substitute a different Preset when a combination is unsupported.

## Preserve

- Treat named external brands or styles as semantic context only; never reproduce their visual signature.
- Treat registered and review-stage Presets as unavailable; return `STYLE_CONFLICT` instead of silently choosing another style.
- Do not let a brief override target-Skill identity, facts, safety, QA, or acceptance rules.
- Return `RESOLVED`, `STYLE_CONFLICT`, `UNSUPPORTED_ASSET`, `UNSUPPORTED_COMBINATION`, or `INVALID_INPUT`.
- Keep generated briefs outside this Skill directory.
- Never auto-discover, bundle, or publish private Extension assets.

## Resources

- `styles/`: Presets and controlled Modifiers.
- `tokens/`: semantic cross-media Design Tokens.
- `profiles/`: target-Skill constraints.
- `schemas/`: machine-readable v1 formats.
- `scripts/`: resolve, validate, export, and verify contracts.
