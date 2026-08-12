# Style registry

The public MZ catalog separates source records, source adapters, and production Presets. Read `sources/` and `styles/adapters/` when the request names a registered source direction.

- `APPROVED_FOR_SKILL_OPERATION` Presets may resolve to a target Skill.
- `READY_FOR_REVIEW` Presets have candidate rules only and must return `STYLE_CONFLICT`.
- `MAPPED_TO_EXISTING` adapters point to an approved production Preset. `REGISTERED` adapters record a possible future direction without an executable Preset. `CANDIDATE` adapters have an executable review Preset but cannot route production work.

All source-derived MZ Presets use original geometry, prompts, concepts, palette relationships, and Golden assets. The source manifests and [third-party notices](third-party-notices.md) define the retained attribution and exclusions.
