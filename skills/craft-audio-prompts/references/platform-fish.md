# Fish Audio：S3 Pro 与 Drama 3

核验日期 2026-12-10。S3 Pro 是文本转语音，不是独立拟音、语音识别或实时对话全链路。网页/App 只用实际可见的型号、声线和表演设置；不把 HTTP 字段当作可复制的网页正文。

| 任务 | 路线 |
| --- | --- |
| 需要准确读出姓名、号码、缩写或面向流式播报 | `s3-pro`；可使用语音合成、官方时间戳路线或 TTS WebSocket，分别按各自协议核对。 |
| 戏剧对白、逐句表演和叙事 | 优先评估 `drama-3`，保留原有表演路线，不因 S3 Pro 更新自动替换。 |
| 对话代理、监听及实时打断 | 不靠 TTS 流式输出实现；Live 3／Duplex 是独立产品，超出本技能。 |

- HTTP 合成用 `POST /v1/tts`，显式把 `model: s3-pro` 或 `model: drama-3` 放在请求头，不塞入台词或正文 JSON。台词在 `text`，`reference_id` 引用已确认的声音。无需为单纯提示词任务索取 API key 或上传录音；不虚构声音 ID。获准复用真人声音才按实际参考机制处理。
- S3 Pro 的简短行首方括号方向与局部成对标签按 Fish 规则使用，例如 `<whisper>…</whisper>`；不要移植 Grok/ElevenLabs 的标签。多人用 `reference_id` 数组绑定合法声线，每轮用 `<|speaker:0|>` 等零基索引；不保证由此分轨或精确同步。
- 默认启用 `normalize`，数字、单位、日期和缩写可能改读；保持原稿独立，按要求选择自然读法或另交已确认的朗读稿。关闭归一化也不等于验证确实逐字符朗读。 `language` 影响归一化或字词时间对齐，并不选择口音或声线；纯汉字日文明确设 `ja`。发音词典、音素标签只在所选入口和语言核实后使用，不用普通拼音替换用户原稿冒充已校对。
- S3 Pro 接受但不实际应用部分采样控制，如 `temperature`、`top_p`、`repetition_penalty`；无需在提示词里推荐。纯标点、空串等可能成功返回但没有语音；校验实际内容，时间戳需用相应端点和实际输出回对台词与镜头。HTTP、WebSocket 和时间戳不是一份通用请求；实时 TTS 的首包和整条对话的响应也不是同一个指标。
- `s3-pro-free` 仅按当前资格、期限及限制试用，不假定永久免费或拥有同样延迟选项。官方预告 S1 于 2026-12-31 退役；旧名后续自动映射不等于原模型可用，不作新任务默认。

示例：原台词为「请在 12 月 10 日前确认订单 A-107。」保留源稿；先确认编号是否逐字念，交单独的朗读稿或经核实的发音控制。不要把「编号逐位念」塞进会被朗读的 `text`。用目标声音试听姓名和编号，未生成时只报告适配完成。

官方：[S3 Pro 模型卡](https://docs.fish.audio/developer-guide/models-pricing/models/s3-pro) · [REST 字段](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech) · [Drama 3](https://docs.fish.audio/features/text-to-speech/drama-3) · [S1 迁移](https://docs.fish.audio/developer-guide/models-pricing/migrate-from-s1)。
