# 旧项目迁移和退役速查

只在用户指定旧型号、追问旧项目兼容性或排查旧调用时使用。它不是常规推荐列表。按当前日期和实际账户入口复核；在历史文档或兼容路由中见到旧 ID，不证明旧后端仍能调用。未经授权不切换平台、上传素材或代为执行迁移。

| 状态与范围 | 如何处理 |
| --- | --- |
| 初代 Nano Banana `gemini-2.5-flash-image`：官方排定 2027-03-15 关闭 | 目前是待退役，不称已关闭。Google 推荐 `gemini-3.1-flash-lite-image` 作为迁移目标；复杂多参考或多轮编辑另按当前任务选型，不能盲换。 [Gemini 生命周期](https://aistudio.google.com/docs/deprecations) |
| Imagen：Gemini API 已停用；Vertex 另依具体端点迁移表 | 不再输出 Gemini Imagen 的新调用示例。核实第三方名字背后的实际模型；旧 `negativePrompt` 并非全系列支持，迁移时重写意图而不是原样复制。 [Gemini Imagen](https://aistudio.google.com/docs/imagen) · [Vertex Imagen 4](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/imagen/4-0-generate) |
| GPT Image：`gpt-image-1-mini`、`gpt-image-1.5` 及其 2025-12-16 快照、`chatgpt-image-latest` 已于 2026-12-01 关闭 | 迁移到当前受支持的 2.6 路线；根据实际端点重核参数，不把旧代 ID 当默认值。 [OpenAI 生命周期](https://developers.openai.com/api/docs/deprecations) |
| GPT Image 2：`gpt-image-2` 与 `gpt-image-2-2026-04-21` 已公告于 2027-02-10 关闭，目前待退役 | 不作为新任务默认推荐；迁移目标为当前受支持的 2.6 路线，执行前复核，不与已关闭的 1.5 混同。 [OpenAI 生命周期](https://developers.openai.com/api/docs/deprecations) |
| Grok `grok-imagine-image-quality` 于 2026-11-02 退役 | 旧请求可能被路由到新模型，不代表旧后端存续；改用 2.0 前重核生成或编辑端点。 [Grok 迁移公告](https://docs.grok.com/developers/migration/imagine-image-quality-nov-2) |
| Stability 托管 Stable Video Diffusion API 自 2025-07-24 停用 | 不用旧直连接口，不等于本地 SVD 权重停用。其他个人图像与 3D API 的 Comfy 迁移另看 [Stability 专题](platform-stability.md)。 [Stability 发布记录](https://docs.stability.ai/release-notes) |

Midjourney V8.2 仍用于编辑 V9，V7 指定工作流也有独立语法。FLUX 3.0 / FLUX.2 与 FLUX 3.1 是不同接口。它们不因不是最新型号而归入已废弃内容。
