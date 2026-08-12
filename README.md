<p align="right"><a href="README.zh-CN.md">简体中文</a></p>

<p align="center">
  <img src="docs/readme/hero.svg" width="100%" alt="MZ Visual Engine turns a structured design request into a validated visual brief before generation begins">
</p>

# MZ Visual Engine

Resolve the visual direction first. Generate the asset second.

MZ Visual Engine is a review-first planning Skill and portable rules core for MZ asset Skills. It turns a structured request into a validated `mz.visual-brief/1`; it does not generate, publish, or accept visual assets.

## The handoff, at a glance

```text
design request → mz.intent/1 → resolve_brief.py → mz.visual-brief/1 → target Skill
```

A resolved brief carries the selected Asset Profile, one approved base Preset, compatible Modifiers, hard constraints, generation requirements, provenance, and the target Skill. The machine contract requires `format`, `engineVersion`, `status`, `request`, `intent`, `asset`, `style`, `target`, `generation`, and `provenance`.

| Brief status | Meaning |
| --- | --- |
| `RESOLVED` | The request can be handed to its target Skill. |
| `STYLE_CONFLICT` | The requested style or Modifier is not approved for this combination. |
| `UNSUPPORTED_ASSET` | The requested Asset Profile is outside the v1 contract. |
| `UNSUPPORTED_COMBINATION` | The Profile and Preset cannot be used together. |
| `INVALID_INPUT` | The structured intent does not satisfy the input contract. |

## Supported routes

| Asset Profile | Approved Presets | Target |
| --- | --- | --- |
| `icon-ui` | `mz-line-v1`, `mz-filled-v1` | `mz-icon-design` |
| `icon-spot` | `mz-crayon-v2`, `mz-block-v1`, `mz-soft-3d-v1`, `mz-colorblock-v1`, `mz-isometric-v1`, `mz-voxel-macro-v1`, `mz-sticker-v1`, `mz-cartoon-v1`, `mz-animal-badge-v1`, `mz-realistic-v1` | `mz-icon-design` |
| `knowledge-illustration` | `mz-crayon-v2` | `mz-crayon-illustrations` |

Bare `voxel` requests continue to use `mz-block-v1`; `mz-voxel-macro-v1` requires an explicit Macro Voxel request. Minimal and Voxel knowledge illustrations are unsupported in v1.

Only Presets marked `APPROVED_FOR_SKILL_OPERATION` can resolve. Candidate or registered directions return an explicit conflict until their Golden benchmark is approved.

## How it works

1. **Structure the intent** — capture purpose, audience, Asset Profile, display size, emotion, complexity, facts, and locked labels.
2. **Resolve one route** — select exactly one approved base Preset and only compatible Modifiers; Core and Profile constraints always win.
3. **Validate the handoff** — emit `RESOLVED` for a usable brief or return a specific conflict status and stop.

## Install

Install the current v1.2.0 code from `main` with Codex:

```text
$skill-installer install https://github.com/MuziGeek/mz-visual-engine/tree/main/mz-visual-engine
```

The v1.2.0 release tag is declared in the public manifest but has not been published yet; use `main` until the first release is available.

## First use

```text
Use $mz-visual-engine to turn a design request into a validated MZ visual brief.
```

Supply the resulting brief to its `target.skill`. The target Skill still owns generation, mechanical validation, visual QA, and `READY_FOR_REVIEW`; only the user can accept an asset or authorize publication.

## Responsibility boundary

| Stage | Owner |
| --- | --- |
| Visual direction and contract validation | MZ Visual Engine |
| Asset generation and Skill-specific QA | Target asset Skill |
| Acceptance and publication authorization | User |

## License

Code and documentation are MIT licensed. Bundled MZ calibration artwork uses the [MZ Reference Asset License 1.0](ASSET_LICENSE.md).
