<p align="right"><a href="README.md">English</a></p>

<p align="center">
  <img src="docs/readme/hero.svg" width="100%" alt="MZ Visual Engine 将一个设计意图解析为一份经过校验的 Brief 与一个目标 Skill">
</p>

# MZ Visual Engine

先确定视觉方向，再进入资产生成。

MZ Visual Engine 是一套评审优先的视觉规划 Skill 与可移植规则核心。它把结构化需求解析为经过校验的 `mz.visual-brief/1`，不直接生成图片、不发布，也不替用户验收视觉资产。

## 一眼看懂交接链路

```text
设计需求 → mz.intent/1 → resolve_brief.py → mz.visual-brief/1 → 目标 Skill
```

成功解析的 Brief 会携带 Asset Profile、语义 Design Tokens、一个已批准 Base Preset、兼容 Modifier、硬约束、生成要求、来源记录与目标 Skill。只有显式传入的命名空间 Extension 才能加入私有或品牌专属 Tokens、Character Profile 与 Preset，且不能改写公共 Core。

### 一份解析结果

```json
{
  "format": "mz.visual-brief/1",
  "status": "RESOLVED",
  "asset": { "profile": "icon-ui", "size": 24 },
  "style": { "preset": { "id": "mz-line-v1" } },
  "target": { "skill": "mz-icon-design", "mode": "svg" }
}
```

| Brief 状态 | 含义 |
| --- | --- |
| `RESOLVED` | 可以把请求交给目标 Skill。 |
| `STYLE_CONFLICT` | 请求的风格或 Modifier 未获准用于当前组合。 |
| `UNSUPPORTED_ASSET` | 请求的 Asset Profile 超出 v1 契约。 |
| `UNSUPPORTED_COMBINATION` | Profile 与 Preset 不能组合使用。 |
| `INVALID_INPUT` | 结构化 Intent 不满足输入契约。 |

## 支持的路由

| Asset Profile | 已批准 Preset | 目标 |
| --- | --- | --- |
| `icon-ui` | `mz-line-v1`、`mz-filled-v1` | `mz-icon-design` |
| `icon-spot` | `mz-crayon-base-v1`、`mz-block-v1`、`mz-soft-3d-v1`、`mz-colorblock-v1`、`mz-isometric-v1`、`mz-voxel-macro-v1`、`mz-sticker-v1`、`mz-cartoon-v1`、`mz-animal-badge-v1`、`mz-realistic-v1` | `mz-icon-design` |
| `knowledge-illustration` | `mz-crayon-base-v1` | `mz-crayon-illustrations` |
| `photo-reconstruction` | `mz-zine-foundation-v1` | `mz-minimal-zine-reconstruction` |
| `readme-visual` | `mz-readme-project-native-v1` | `mz-beautify-readme` |

裸 `voxel` 请求继续由 `mz-block-v1` 处理；`mz-voxel-macro-v1` 只接受明确的 Macro Voxel 请求。Minimal 与 Voxel 知识插画在 v1 明确不支持。

只有标记为 `APPROVED_FOR_SKILL_OPERATION` 的 Preset 可以解析成功。候选或仅登记的方向会返回明确冲突，直到对应 Golden 基线获得批准。

## 工作方式

1. **结构化 Intent** — 记录用途、受众、Asset Profile、显示尺寸、情绪、复杂度、事实与锁定标签。
2. **解析唯一路线** — 选择一个已批准 Base Preset 和兼容的 Modifier；Core 与 Profile 约束始终优先。
3. **校验交接结果** — 可用时输出 `RESOLVED`，否则返回具体冲突状态并停止。

## 安装

使用 Codex 从 `main` 安装当前 v2.0.0 代码：

```text
$skill-installer install https://github.com/MuziGeek/mz-visual-engine/tree/main/mz-visual-engine
```

仓库当前声明版本为 v2.0.0。公共包不携带任何个人或品牌私有视觉资产；需要专属风格时必须在本机显式加载 Extension。

## 第一次使用

```text
Use $mz-visual-engine to turn a design request into a validated MZ visual brief.
```

把生成的 Brief 交给它的 `target.skill`。目标 Skill 仍负责资产生成、机械校验、视觉 QA 与 `READY_FOR_REVIEW`；只有用户可以验收资产或授权发布。直接调用公共 Skill 始终保持身份中立。

## 责任边界

| 阶段 | 责任方 |
| --- | --- |
| 视觉方向与契约校验 | MZ Visual Engine |
| 资产生成与 Skill 专属 QA | 目标资产 Skill |
| 验收与发布授权 | 用户 |

## 许可证

代码和文档使用 MIT；随包 MZ 校准图像使用 [MZ Reference Asset License 1.0](ASSET_LICENSE.md)。
