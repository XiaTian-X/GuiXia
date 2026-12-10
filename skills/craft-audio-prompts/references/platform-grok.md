# Grok 语音适配

专项核验 2026-12-03。Grok Voice 的 TTS、实时 Speech to Speech、STT 以及 Imagine 视频自带声音不是同一个任务；遵守主指令的平台及素材门槛。

## 确认入口

- 官方 TTS：POST https://api.x.ai/v1/tts，支持非流式、单向流式与 WebSocket 双向文本流；用户只说 “Grok” 时先确认 TTS API、实际网页/App 或其他入口。不要用实时语音聊天的模型 ID 充当 TTS；当前 TTS REST 无需自造 model 字段。本任务语音服务不公开另一型号时，记录实际入口即可。
- `text` 为原台词加已核实的表演标签，每次 REST 最多 60000 字符；`language` 必填（BCP-47 如 zh、en、ja、pt-BR，或 auto）；`voice_id` 为真实可选音色，默认 eve。声音与语言独立选择，按官方声音目录核对同一角色跨句复用。
- `speed` 0.7–1.5（1.0 默认）；`output_format` 为输出设置对象，默认 MP3 24kHz/128kbps；格式、采样率和比特率搭配查当前文档。速度不是精确时长。text_normalization 默认为 false；若打开会改变数字、单位或缩写的实际朗读方式，先核读法及字幕需求，不把原文与合成读法混为一谈。
- 不把 TTS 说成环境拟音、配乐或多人分轨接口。多个角色分别生成，按剧本时间锚点编排；整段非人声场景选择经核实的其他工具。原生视频角色口型与参考预置声线走视频技能。不要假定任意自定义音色已经可用。

## 可用表演语法

内联标签在事件处插入，如 `[pause]`、`[long-pause]`、`[laugh]`、`[chuckle]`、`[breath]`、`[sigh]`；成对标签作用于特定文本，如 `<whisper>…</whisper>`、`<soft>…</soft>`、`<slow>…</slow>`、`<emphasis>…</emphasis>`。完整列表查官方 Speech tags；不照搬 ElevenLabs 的 [laughs] 或其他厂商 SSML。避免标签过密、冲突与控制文本误读。原台词与适配文本分别保存；当原文包含字面 [pause] 等且不是表演指令时，先查可靠的字面朗读路径，缺依据则就该处确认读法，不编造转义。

示例（原创，单人）：
- 原稿：夜已经很深了，早点休息吧。
- 文本输入：`夜已经很深了，[pause] <soft>早点休息吧。</soft>`
- 设置：language=zh；voice_id 按已经选择的真实声音填写；标签仅描述表演，需试听验收。不把导演提示、轨道说明或未确认参考混入朗读文本。

## 发音、时间戳和返回格式

- `replace` 是发音替换映射：保持源台词不变，单独记录经确认的读法；会改变真正说出的文字，不能默认改写审定稿。官方允许 IPA 发音；普通用户不必了解音标。中文等无空格语言按字符匹配，注意一字替换波及词语；按当前规则核键、值、数量及扩展长度（最多 200 项；键≤100字符、值≤128字符；替换后≤240000字符；键不得空白或含不支持符号；大小写和空白归一后不得重复；前缀重合时以最长匹配为准），不使用该字段隐藏标签或改写未经授权的实质内容。
- `with_timestamps=true` 返回 JSON（base64 音频及字符级时间信息），默认返回音频字节。时间戳包含标签/标点等表示，且 replace 后的字符可能不同于源台词；需将实际对齐结果与原文及镜头时间基准映射，不能从文本推导精确同步。
- WebSocket `wss://api.x.ai/v1/tts` 用连接参数 voice（不是 voice_id）、language、codec 等；正文用 text.delta（单条≤60000字符）、text.done；音频用 audio.delta、audio.done。时间戳请求在连接参数中开启，按分块时间基准核对，不能把 REST JSON 原样搬过去。发音映射用 session.update，收到 session.updated 才确认更新；中途更改只影响下一句，错误回执不覆盖之前有效配置。只写提示词时不交复杂协议代码。
- Custom Voices 是独立的账号能力：本轮官方资料限定美国（伊利诺伊州除外），控制台与企业专用创建 API 不同。普通提示词只使用已核实、有授权的真实自定义 ID；内置音色目录 GET /v1/tts/voices 不列自定义音色，后者通过 GET /v1/custom-voices 查询，绑定用户团队；已删除的 ID 不能继续合成。权限、地区不满足时说明并建议合规预置或已授权替代工具，不绕过限制。Grok TTS 自定义音色不等于 Imagine 视频支持该 ID。
- 声音参考与复刻只处理原创、本人或明确授权的合法声音；核实际 API 音色目录或授权后的真实 ID，不编造参考与验证状态。本技能不进行录音上传、注册、训练或付费合成。

## 官方资料

[TTS 指南、控制标签、发音和时间戳](https://docs.grok.com/developers/model-capabilities/audio/text-to-speech) · [REST 及 WebSocket 参考](https://docs.grok.com/developers/rest-api-reference/inference/voice) · [语音能力总览](https://docs.grok.com/developers/model-capabilities/audio/voice) · [TTS 模型与计费](https://docs.grok.com/developers/models/text-to-speech) · [Custom Voices](https://docs.grok.com/developers/model-capabilities/audio/custom-voices)。
本档案仅核验文字规则与实际接口文档，没有调用付费合成或试听。
