---
name: mz-visual-engine
description: Resolve MZ visual direction into a validated, review-first brief. Use when a user asks to choose, compare, combine, or route MZ visual styles for an icon or a Muzi knowledge illustration, or needs a portable mz.visual-brief/1 for another MZ Asset Skill.
---

# MZ Visual Engine

Create a structured visual brief; do not generate, publish, install, or accept an asset.

## Resolve a request

1. Read [MZ Core](references/core.md), then extract purpose, audience, asset profile, display size, emotion, complexity, user-supplied facts, and locked labels.
2. Read [contracts](references/contracts.md), the matching profile in `profiles/`, and the selected Preset under `styles/presets/`. For a source-derived or unavailable direction, also read [the style registry](references/style-registry.md).
3. Select exactly one Base Preset. Add at most one valid Modifier per axis. Core and Profile constraints always win.
4. Write a structured intent JSON, then run `python scripts/resolve_brief.py --input <intent.json> --output <brief.json>`.
5. Read [evaluation](references/evaluation.md). Hand a `RESOLVED` brief to its `target.skill`; report any other status directly and stop.

## Routing

- `icon-ui` accepts only approved UI Presets and routes to `mz-icon-design`.
- `icon-spot` accepts only approved Spot Presets and routes to `mz-icon-design`.
- `knowledge-illustration` accepts only `mz-crayon-v2` and routes to `mz-crayon-illustrations`.
- Do not substitute a different Preset when a combination is unsupported.

## Preserve

- Treat named external brands or styles as semantic context only; never reproduce their visual signature.
- Treat registered and review-stage Presets as unavailable; return `STYLE_CONFLICT` instead of silently choosing another style.
- Do not let a brief override target-Skill identity, facts, safety, QA, or acceptance rules.
- Return `RESOLVED`, `STYLE_CONFLICT`, `UNSUPPORTED_ASSET`, `UNSUPPORTED_COMBINATION`, or `INVALID_INPUT`.
- Keep generated briefs outside this Skill directory.

## Resources

- `styles/`: Presets and controlled Modifiers.
- `profiles/`: target-Skill constraints.
- `schemas/`: machine-readable v1 formats.
- `scripts/`: resolve, validate, export, and verify contracts.
