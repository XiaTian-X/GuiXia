# 模型与入口适配

资料核验基线为 **2026-11-15**。后续更新以各节或专题标注的日期为准。这里记录官方文档覆盖的能力，音频质量需另行试听。输出前依 SKILL.md 核验当前入口、版本与关键限制。
这里的选择表是设计建议；事实以各节注明的具体入口为准。官网“精确”“高质量”等表述不等于已经通过本任务的试听或工程验收。

## 目录

- [先按任务选择路线](#先按任务选择路线)
- [OpenAI Sound（ChatGPT 与 Codex）](platform-openai-sound.md)
- [Suno v6 与 Sounds](#suno-v6-与-sounds)
- [Udio](#udio)
- [Google Lyria](#google-lyria)
- [ElevenLabs Music 与 SFX](#elevenlabs-music-与-sfx)
- [Stable Audio 3](#stable-audio-3)
- [MiniMax Music 3](#minimax-music-3)
- [Mureka 9.5](#mureka-95)
- [ACE-Step 1.5](#ace-step-15)
- [SOUNDRAW 与 AIVA](#soundraw-与-aiva)
- [Meta MusicGen 历史研究路线](#meta-musicgen-历史研究路线)
- [跨平台交付规则](#跨平台交付规则)

## 先按任务选择路线

| 用户任务 | 可先考察的路线 | 选择时要确认 |
| --- | --- | --- |
| 完整歌曲、人声与歌词 | Suno v6、Eleven Music v2.5、Lyria 3.5、Mureka 9.5 | 歌词入口、段落编辑、下载与用途资格 |
| 游戏或媒体纯音乐 | [OpenAI Sound](platform-openai-sound.md)、上述纯音乐模式、Stable Audio 3 | 留白、循环、分段与可交付音频 |
| 音乐性 UI 音、转场 | OpenAI Sound、Eleven SFX v3、Suno Sounds、Stable Audio 3 | 单次或重复、目标时长、尾音 |
| 随状态变化的互动配乐 | 优先考虑预生成的循环／分层素材 | 按游戏状态切换与过渡；若必须在线实时合成，独立核验可用入口 |
| 希望本地运行或进一步编辑 | ACE-Step 1.5、Stable Audio 3、MiniMax Music3 | 具体 checkpoint、设备要求、权重许可 |
| 只想按选项制作配乐 | SOUNDRAW | 实际可选参数及背景音乐用途范围 |
| 需要 MIDI 后期作曲 | AIVA；其他模型另核验 | MIDI 导出、编辑与参考素材入口 |

不必为了给出第一版提示词要求用户先选平台。平台未知时先交付通用提示词；用户同时要求推荐，或具体能力决定能否交付时，再给最多两个适配方向。
用户已指定平台且需求可表达时，直接适配。选型讨论中若入口不足，说明具体障碍和可行方向。实际制作遵从用户指定渠道或当前默认工作流，不用选型表为失败的生成任务更换工具。

## Suno v6 与 Sounds

**官方能力。** 快照时列出 v6、v6-wild、v6-mini，单次最长 8 分钟；支持歌曲、纯音乐、延长及局部编辑。计划资格不同，不固定把最高档当默认。
v6 Simple 可接受混合参考和自然语言创作/编辑请求。编辑指令写清保留项、改变项和作用范围。

**真实入口。**
- 用户使用 Simple：给完整自然语言简报；用户明确有分栏：分别给风格/声音方向、歌词、设置。
- Instrumental、Exclude 等按钮只在当前入口确认存在时填写；不要让用户寻找已更名的旧 Custom 按钮。
- v6 的 Variety、Max Mode 不等于旧版 Weirdness/Style Influence；Variety=0 也不是固定 seed。
- Sounds 是独立 Beta 入口：One Shot / Loop、BPM 与 Key 是该入口的界面控制，适用于音效、环境声、乐器样本。
- Studio 的时间线、MIDI、自动化与分轨是制作工具能力；不能由网格拍号推断模型必然按该拍号生成。
- 官方 MCP Beta 是独立入口，地址 `https://api.suno.com/mcp`，经 Suno 账号授权使用既有点数；官方列出创作、上传参考、Cover、Mashup 与 Extend。FAQ 说明包括 Free 在内各套餐可连接，具体工具与额度按实际连接核验。不能把它混称通用 REST API，也不假定当前会话已连接或获准生成。

**软目标。** 普通整曲提示中的 BPM、调性、歌词时间点、循环接缝、低中高强度版本的一致性仍需音频验证。
独立生成三个游戏状态不能自动得到可同时叠加、同相位或无缝切换的分层音乐。

**当前限制。** v6 前型号已退役；下载与许可政策已变化。需要商用/交付文件时核验当前下载渠道、套餐和 Remix 条件，不沿用“付费生成即可无限商用”的旧结论。
除上述官方 MCP 外，未核验通用官方公共 REST API；不能把第三方代调用服务标成 Suno 官方 API。

来源：[v6](https://help.suno.com/en/articles/13924801)、[v6 FAQ](https://help.suno.com/en/articles/13924481)、[Sounds](https://help.suno.com/en/articles/10625537)、[Studio 2.0](https://help.suno.com/en/articles/13670529)、[MCP](https://suno.com/mcp)、[MCP FAQ](https://help.suno.com/en/articles/14486145)、[下载变化](https://help.suno.com/en/articles/13614785)、[条款](https://suno.com/terms)。

## Udio

**官方能力。** 自然语言/标签、歌词、Instrumental、Extend、Remix、Styles；公开入门材料列 32 秒和 130 秒片段，不把旧时长当所有入口统一上限。

**真实入口。** 普通模式给用途与声音描述；Manual 模式使用已支持的确切 tags，不能把任意散文当成 Manual 标签。
歌词与声音方向分开。Styles 的参考与强度控制、Style Reduction、延长方向以当前 UI 为准。

**软目标。** 类型、情绪、速度、编制、主题与演唱方向可描述；标签不能保证谱面、毫秒或采样级控制。
官方帮助中心收录的 Brick Method 是署名社区贡献，可借鉴分层组织，不能把固定词序/下划线语法当跨模型定律。

**当前限制。** 最新查得的官方过渡说明仍标记音频、视频、stems 下载关闭，未核验恢复。用户需要游戏/视频工程文件时，先查下载现状；不要默认推荐为可直接导出的生产路线。
未核验官方公共开发者 API；不臆造 v2 或新平台已全面开放。

来源：[提示指南](https://help.udio.com/en/articles/10716541-prompt-like-a-master)、[Brick Method](https://help.udio.com/en/articles/12232112-the-brick-method-making-udio-work-for-you)、[Styles](https://help.udio.com/en/articles/11003046-styles)、[过渡与下载](https://help.udio.com/en/articles/12683565-changes-associated-with-the-universal-music-group-umg-partnership)。

## Google Lyria

### Lyria 3.5 / 3 Clip：非流式生成

**官方能力。** Lyria 3.5 模型页标记 2026 年 9 月更新；文本/图片输入、音频及歌词输出，44.1 kHz 立体声。默认 MP3，当前指南亦列 WAV；格式按具体入口的 `response_format` 核验。Clip 固定 30 秒；3.5 面向数分钟整曲。
**真实入口。** Gemini Interactions API 使用 `model` 与 `input`；模型标识为 `lyria-3.5` 或 `lyria-3-clip-preview`。
歌词置于明确的 `Lyrics:` 部分，音乐方向另写；纯音乐需明确要求。无需给小白强行指定声部音域或调式。
**软目标。** BPM、调性、段落标签、时间标记与整曲长度通过文字引导；不要凭空提供独立 `bpm`、`seed`、`negative_prompt` 或 `loop` 参数。
**当前限制。** 指南描述单轮生成，不支持通过后续多轮提示直接编辑已生成片段；相同提示可能产生不同结果。

来源：[模型页](https://ai.google.dev/gemini-api/docs/models/lyria-3.5)、[生成指南](https://ai.google.dev/gemini-api/docs/music-generation)、[提示指南](https://aistudio.google.com/docs/lyria-prompt-guide)。

### 旧 Lyria RealTime：仅迁移排查

2026-12-10 复核：Google 官方排定 2026-12-15 关闭 `lyria-realtime-exp` 及 Live Music API `BidiGenerateMusic`，不自动转接；在关闭前也不为新任务推荐。关闭后 WebSocket 会报关闭错误，REST 调用会返回 4xx。需要现有项目迁移时按日期核对已有入口；Lyria 3.5 和 Lyria 3 Clip 是非实时生成，不是实时替代。可另规划预生成状态循环、分层素材与播放交叉淡化；严格要求实时在线生成时，不把上述降级说成等价。

来源：[Google 官方退役表](https://aistudio.google.com/docs/deprecations#lyria-models)。

## ElevenLabs Music 与 SFX

### Music v2.5

**官方能力。** 人声/纯音乐、多语言、歌词、Audio Reference、分段编辑与 inpainting；明确选择 `music_v2_5`。v1 已公告将在 2027-01-31 移除。

| 路线 | 已核验的最小字段 | 适配规则 |
| --- | --- | --- |
| 文本生成 | `prompt`、`model_id`、`music_length_ms`、`force_instrumental` | prompt ≤4100 字符；时长 3000–600000 ms |
| v2/v2.5 计划 | `composition_plan.chunks` | 与 prompt 互斥；勿套用 v1 的旧 sections 结构 |
| 每个生成段 | `text`、`duration_ms`、`positive_styles`、`negative_styles`、`context_adherence` | 段长 3–120 秒，最多 30 段，总长 3 秒–10 分钟 |
| 可复用编辑 | `store_for_inpainting`；引用 `song_id` / `range` | 保留既有片段与生成新片段分开 |

计划中 styles 使用英语，歌词可用其他语言；`text` 的方括号用于段名，花括号用于短演奏指令。
每个 `GenerationChunk.text` 最多 30 行、每行最多 200 字符，所写段名为 1–100 字符；`duration_ms` 为整数毫秒，引用的 `range` 使用 `start_ms` / `end_ms`。输出计划时逐段检查，不能只核对总长或顶层 prompt 上限。歌词超限优先合理分段并保留原文，不擅自删词。
`seed` 仅能用于计划路线，不能与 prompt 同用；官方也不保证完全复现。`force_instrumental` 仅适用 prompt 路线。
**软目标。** BPM、调性、具体演奏与单词落点仍要检验；段长字段不代表每个音乐事件准确到点。
**循环。** 官方 Music 方案用原片段引用加新连接段，不是 SFX 的 `loop:true`。
**文档冲突。** 概览仍有 5 分钟描述，当前 API/计划页为 10 分钟；Audio Reference 的 Free/paid 口径也有差异，按真实入口确认。

来源：[Music](https://elevenlabs.io/docs/overview/capabilities/music)、[Compose](https://elevenlabs.io/docs/api-reference/music/compose)、[计划](https://elevenlabs.io/docs/eleven-api/guides/how-to/music/composition-plans)、[编辑](https://elevenlabs.io/docs/eleven-api/guides/how-to/music/inpainting)、[提示实践](https://elevenlabs.io/docs/overview/capabilities/music/best-practices)。

### Sound Effects v3

**官方能力。** 音效、环境、短音乐元素与循环；选择 `eleven_text_to_sound_v3`。v2 已公告将在 2027-03-01 移除。
**真实字段。** `text`、`model_id`、`duration_seconds`、`loop`、`prompt_influence`；API 时长 0.5–30 秒，prompt influence 0–1，默认 0.3。
概览写 0.1 秒下限而 endpoint 为 0.5 秒；API 配方按 endpoint，不取更宽范围。
**软目标。** 声源、动作、顺序、距离、材质、房间与尾音；准确重复次数未必遵循。
**限制。** 原生 loop 功能仍需检查接缝；输出格式和套餐能力另核验。完整配乐优先 Music 路线。

来源：[SFX 能力](https://elevenlabs.io/docs/overview/capabilities/sound-effects)、[SFX API](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert)。

**用途资格。** Music 条款按媒体类型、套餐及音乐库/流媒体发行分别规定；影视、广播、Studio Games 等不能仅凭“付费”推断许可。艺人名、曲名等输入限制按当前条款处理，可转成声音特征描述。
来源：[Music Terms](https://elevenlabs.io/music-terms)（快照时更新于 2026-10-09）。

## Stable Audio 3

**官方能力。** 主要面向纯音乐、采样、单声部、音效与环境声；支持音频变换、局部重生成、延续。不是可辨歌词歌唱的默认路线。

### 托管 API

- text-to-audio：`model="stable-audio-3"`、`prompt` ≤10000 字符、`duration` 1–380 秒、`seed`、`steps`、`cfg_scale`、`output_format`。
- seed=0 表示随机；steps 4–8；cfg_scale 1–25；输出 mp3/wav。异步任务需要取得最终音频，不能把任务 id 当成已生成文件。
- audio-to-audio 另加 `audio`、`strength` 0–1；越接近 0 越保留源，1 等同不使用源音频影响。默认 strength=1，需要参考约束时显式选择合适值。
- inpaint 另加 `audio`、`mask_start`、`mask_end`，不要与音频变换参数混成一个通用配方。
- 以上两种编辑入口的源音频只支持 mp3/wav，长度必须为 6–380 秒；生成输出的 duration 1–380 秒不能当作输入素材范围。短素材需先给可行的素材准备方案，不能直接提交不合规输入。
- 当前托管文本 endpoint 未列 `negative_prompt`、`loop`、BPM 或 key 独立字段。

**软目标。** 编制、风格、速度、调性、空间与接缝；`TrackType: Music/Instrument/SFX` 是可选文本标签，不是强制 API 枚举。
来源：[文本 API](https://docs.stability.ai/api-reference/stable-audio/text-to-audio)、[音频变换](https://docs.stability.ai/api-reference/stable-audio/audio-to-audio)、[Inpaint](https://docs.stability.ai/api-reference/stable-audio/inpaint)、[提示指南](https://stability.ai/guides/stable-audio-3-prompt-guide)。

### 本地权重

官方推理文档区分 base 与 post-trained checkpoint：`negative_prompt` / `cfg_scale` 只对 base 生效，对 post-trained 无效。不要把旧 Stable Audio Open 示例的负向词迁移到所有版本。
代码仓库 MIT 与权重 Community License 不同，Medium 还涉及 Gemma 条款。设备性能、可用时长和商业资格按实际权重核验。
来源：[推理控制](https://github.com/Stability-AI/stable-audio-3/blob/main/docs/workflows/inference.md)、[Medium 模型卡](https://huggingface.co/stabilityai/stable-audio-3-medium)、[代码许可](https://github.com/Stability-AI/stable-audio-3/blob/main/LICENSE)。

## MiniMax Music 3

### 云 API：仅保留合资格既有账号路线

**当前资格。** 2026-08-20 起 Music/Lyrics 付费 API 不再向新用户开放，现有付费用户继续；免费 Music API 退役。新用户优先核验 MiniMax Audio 或本地模型。
**真实字段。** `model="music-3.0"`、`prompt` ≤2000 字符、`lyrics` ≤3500 字符；`is_instrumental:true` 时需 prompt、不必填歌词。
`lyrics_optimizer:true` 可在 lyrics 为空时生成歌词；`audio_setting` 管音频编码设置，`output_format` 管返回载体（hex/url）。`stream:true` 只支持 `output_format:"hex"`；要 url 则使用非流式。返回的 url 有效期为 24 小时，需要及时下载。
**软目标。** BPM、调性、时长、循环和段落走向通过描述引导；当前未列这些对应的独立控制或 seed。
**分支限制。** `music-cover` 有专门音频参考字段及 prompt 限制，不把 cover 字段直接搬给 music-3.0；残留 free 枚举不代表仍可调用。
来源：[Music API](https://platform.minimax.io/docs/api-reference/music-generation)。

### 本地 Music3 与描述整理

**官方能力。** 面向约五分钟完整歌曲，歌词加音乐描述；官方本地路径当前需 CUDA、非流式，32 kHz、16-bit stereo WAV，文本上限 5000 tokens。
**真实入口。** 官方 SGLang-Omni 示例中歌词为 `input`，方向为 `instructions`；与云端 lyrics/prompt 分开。
`max_new_tokens` 限制音频帧数，模型可能提前结束；不能当严格秒数。速度、调性、歌词和编制也不保证完全遵循。
官方 `music-caption-rewriter` 将方向整理为 Global Metadata / Vocal Details / Arrangement；可借鉴层次，保持歌词与编排说明分离，不自动安装外部 skill。
**许可。** MiniMax-Music3 Community License 有自己的条件，不按 MIT 或 Apache 的假定推荐商用。
来源：[模型卡](https://huggingface.co/MiniMaxAI/MiniMax-Music3)、[官方 caption skill](https://github.com/MiniMax-AI/MiniMax-Music3/tree/main/skills/music-caption-rewriter)、[许可](https://huggingface.co/MiniMaxAI/MiniMax-Music3/blob/main/LICENSE)。

## Mureka 9.5

**官方能力。** 更新日志列出 mureka-9.5，以及文本到歌曲、歌词到歌曲、纯音乐、图像/视频配乐、分轨、区域编辑和 Remix 等不同入口。2026-11-12 的 Remix 更新不能扩大成所有端点拥有相同输入限制。
**纯音乐 API。** `/v1/instrumental/generate` 的模型枚举包含 `mureka-9.5`；`prompt` 上限 1024 字符。文字控制与 `instrumental_id` 参考控制分别使用，不能默认组合。`n` 默认 2、最高 3，计费按生成数量，实际执行前核验。
**分支规则。** 2026-10-29 的日志说明歌词到歌曲支持时长控制；不将此控制直接移植到纯音乐或 Remix 请求。需要精确 schema 时打开该端点当前文档。
**软目标与限制。** 编制、情感、速度与配器通过文字引导。视觉配乐、分轨和局部编辑的存在不证明自动满足卡点、无缝循环或干净分离。网页套餐与 API 额度、导出、许可分别确认。
来源：[官方平台](https://platform.mureka.ai/)、[更新日志](https://platform.mureka.ai/docs/en/changelog.html)、[纯音乐端点](https://platform.mureka.ai/docs/api/operations/post-v1-instrumental-generate.html)。

## ACE-Step 1.5

**官方能力。** 可本地运行的音乐生成/编辑路线；具体任务能力随 base / sft / turbo checkpoint 和接口变化，不给所有权重同一能力表。
**已核验入口线索。** 结构化参数包含 `caption`、`lyrics`、`instrumental`、`bpm`、`keyscale`、`timesignature`、`duration`。当前 Python 文档/代码注释给出长度指导，保守建议 caption 少于 512 字符、lyrics 少于 4096 字符；未核验为所有 UI/API 的统一拒绝阈值。
文档/代码范围线索为 BPM 30–300、duration 10–600 秒；实际调用前对当前版本、UI/API和 checkpoint 再核验字段、单位与限制。
**控制边界。** `guidance_scale` 仅适用 non-turbo；`lm_negative_prompt` 属于特定语言模型阶段，不等同所有音乐模型通用的负向提示栏。
**软目标。** 参数表达约束意图，但歌词演唱、调性、节奏与生成质量要听检；局部编辑能否保留周围内容依具体任务模式。
**使用方式。** 小白只交付简报和必要设置；仅在用户需要部署时再展开环境、模型下载与硬件。许可和具体权重必须分开核验。
来源：[官方仓库](https://github.com/ace-step/ACE-Step-1.5)、[推理入口](https://github.com/ace-step/ACE-Step-1.5/blob/main/acestep/inference.py)。

## SOUNDRAW 与 AIVA

### SOUNDRAW

**官方入口。** 以时长、速度、流派、情绪等参数选择与编辑为主；给“选择清单＋选择理由”，不虚构自然语言聊天框。
**软目标与限制。** 口播留白、层次变化和实际长度通过真实编辑器设置与试听完成。背景音乐、音乐主体性内容、修改后发行等用途资格分开核验。
来源：[制作流程](https://soundraw.io/blog/post/how-to-make-a-song-with-soundraw)、[入口说明](https://soundraw.io/blog/post/how-to-turn-your-written-song-into-music-using-ai)、[许可](https://soundraw.io/license)。

### AIVA

**官方能力。** 音频/MIDI influence、可编辑作曲、MIDI/音频导出；适合希望继续调整音符与编配的用户。
**真实入口与限制。** 输出作曲参数、参考素材与编辑目标清单；本轮未核实统一自然语言提示入口或人声整曲能力。时长、导出、商业用途依套餐核验，不把官网版权措辞当法律确权。
来源：[AIVA 官方](https://www.aiva.ai/)。

## Meta MusicGen 历史研究路线

可作为研究文本到音乐、旋律条件与描述写法的历史材料，不作为默认商用生产推荐。
AudioCraft 代码为 MIT；模型权重为 CC-BY-NC 4.0，不能用代码许可推导权重允许商业部署。
用户已有合法适用环境时再核验具体模型/接口，不把新模型的歌词、人声或局部编辑能力迁移过来。
来源：[AudioCraft](https://github.com/facebookresearch/audiocraft)、[MusicGen 文档](https://github.com/facebookresearch/audiocraft/blob/main/docs/MUSICGEN.md)、[模型卡](https://huggingface.co/facebook/musicgen-large)。

## 跨平台交付规则

1. **字段只属于已确认入口。** UI 标签、API 参数、提示文本、后期操作分别提供；某模型有 negative prompt 不代表所有平台都有。
2. **数字按单位和角色解释。** 目标 20 秒、时长参数、20 秒处的撞击、4 小节长度是不同要求；有时长字段也不保证事件准点。
3. **循环分三层。** 创作上适合重复、入口支持 loop、成品接缝已验证是三种状态，不能相互替代。
4. **参考和分轨分开。** 风格参考不保证旋律复制；分轨导出不保证各轨完全干净；独立生成多轨不保证同步。
5. **按需核验资格。** 任何音频文件交付都核验下载渠道、格式及账户资格；付费、发行、影视/商业游戏、对外素材库或上传参考时再检查相关用途许可与素材授权，不给无依据的版权保证。
6. **证据变化时更新结论。** 同一官网内部冲突优先具体版本与 endpoint；仍不清楚则标注待确认，保留可用的模型无关提示词。
