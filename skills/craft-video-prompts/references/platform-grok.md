# Grok Imagine 视频

专项核验 2026-12-03。区分 Grok 网页/App、API、第三方宿主；不把旧界面标签或营销名称自动映射成 API 型号，也不把 Grok TTS 标签直接用于视频提示。

## 选择真实路线

| API 型号 | 用途与边界 |
| --- | --- |
| `grok-imagine-video-1.5` | 文生、图生视频；原生最高 1080p；参考图/声、首尾和中间关键帧路线最高 720p；最长 15 秒；支持原生音画与口型，但须成片复验 |
| `grok-imagine-video-1.5-lite` | 文生、单图起始视频；最长 15 秒，有口型，1080p 为放大；不要默认支持多参考、声音绑定、插帧或编辑与续写 |
| `grok-imagine-video` | 旧生成路线（参考图最多 7 张、参考模式限 10 秒），亦为当前编辑与续写专用模型；不能照抄 1.5 控制 |

网页/App 已提供 First frame、Last frame、Loop、Reference 等附件用途，2026-09-19 更新提及付费计划中间帧；只指导实际可见选项，版本、分辨率、时长、参考上限和账号资格需核实际界面。Loop 是目标而非无缝验收。

## 生成与参考

REST POST /v1/videos/generations；成功提交保存 request_id，再查询 GET /v1/videos/{request_id} 的 pending/done/failed。成功结果 URL 暂时有效，需要留档时按实际授权保存；结果未知时先查原任务，不重复创建付费请求。普通文生用 prompt，图生用 image，优先描述之后的运动；1.5 和 Lite 文生内部先生成首图再动画化，但中间图不会作为独立素材返回。单图生视频继承输入画幅（`aspect_ratio` 不生效）；时长范围一般 1–15 秒、默认 8，按具体模式限额。API 的 resolution 为 480p（默认）、720p、1080p，按上表限制；文生画幅默认 16:9，另有 1:1、9:16、4:3、3:4、3:2、2:3、21:9、5:2。实际视频无需背景声音且要求完全静音时，生成接口官方支持 generate_audio: false（JSON 布尔值），不要用“无对白”代替；有环境声但无对白时保留音轨并在提示词写明。若已指定声音引用同时要求完全静音，先澄清取舍。

1.5 中 `reference_images` 可最多 14 张（身份、道具、空间等），不锁定开头；`reference_audios` 最多 3 个官方预置 `voice_id`，自带音频参考仅按官方合作伙伴资格核查。不得把 TTS 自定义声线、任意音频文件或音乐自动当成可用视频语音参考。
- 参考图从 `<IMAGE_0>` 编号；若同时以 `image` 固定首帧，首帧占 IMAGE_0，参考图从 IMAGE_1 开始。音色按 `<AUDIO_0>` 起编号，明确哪个角色用哪个声线；保持原台词和说话顺序，给足口型时间。
- `image` 固定首帧、`last_frame` 固定尾帧、`keyframes` 固定最多 4 个中间时点。REST 中每个中间帧包含 `image` 与 `timestamp_s`，时间严格大于 0 且小于 duration；按 1/3 秒格点对齐，不能重合。首尾帧分别使用端点字段，不混入中间关键帧。只有尾帧或只有中间帧也是有效路线；有 image、reference_images 或帧固定时 prompt 可省略，纯文生必须有正文；需要运动、构图或语音控制时仍提供。旧 grok-imagine-video 不接受 last_frame、keyframes 或 image 和参考输入组合；Lite 不代用 1.5 高级功能。
- 图片输入按实际 URL、data URI 或 Files API 文件 ID；待补素材不伪造绑定。REST 的 timestamp_s 与 Python SDK 的 timestamp、Vercel SDK 的 timestampSeconds 不同；Python 使用 image_url 或 image_file_id，Vercel 使用 imageUrl，端点规则不能直接搬成 SDK 字段。需要 Vercel 关键帧时核实 @ai-sdk/xai 版本（官方要求至少 5.0.8）。尽量每张图只承担明确角色；列起势、重心、方向、接触、终态及镜头运动。仅写文字时不能声称精确帧、身份、台词或循环已经达标。

## 编辑和续写

- POST /v1/videos/edits：目前旧模型 `grok-imagine-video`，源 MP4 不超过 8.7 秒，输出沿用源时长、画幅和分辨率（最高 720p）；不设 duration、aspect_ratio、resolution。说明指定改动及保留事项，不保证逐像素不变。
- POST /v1/videos/extensions：旧模型，输入 MP4 2–15 秒；duration 表示新增 2–10 秒（默认 6），非总时长；返回原片加续段，最高 720p。不要重复拼入原片；实际检查接缝、声画、被改写范围和输出时间轴。若需要 1080p 连续段，不能把旧续写当原生 1080p 保证。
- 同一图用作首尾帧只是循环路径的起点，还需检查动作速度、姿态和音频接缝；需要独立多段交接时以实际验收帧为基准。
- 已确认无原生能力的独立配音、音效、分轨、精确后期同步，交独立制作/后期路线；平台未知时保留创作稿，不编造参数。

## 证据链接

[总览](https://docs.grok.com/developers/model-capabilities/video/overview) · [生成](https://docs.grok.com/developers/model-capabilities/video/generation) · [参考和帧控制](https://docs.grok.com/developers/model-capabilities/video/reference-to-video) · [图生](https://docs.grok.com/developers/model-capabilities/video/image-to-video) · [编辑](https://docs.grok.com/developers/model-capabilities/video/editing) · [续写](https://docs.grok.com/developers/model-capabilities/video/extension) · [网页/App 操作更新](https://grok.com/release-notes/sep-12-2026) · [中间帧 UI 更新](https://grok.com/release-notes/sep-19-2026) · [Files API 输入](https://docs.grok.com/developers/model-capabilities/imagine/files/inputs)。
本档案为规则核验，不是实际生成验收；使用时复核具体入口和模式。
