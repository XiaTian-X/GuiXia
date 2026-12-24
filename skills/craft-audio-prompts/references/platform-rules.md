# 平台适配与官方入口

索引整理日期：**2026-12-02**。这是查证入口和易错点，不是永久有效的“最新型号”清单。用户选择其他品牌、更新型号或不同封装时，同样按本流程查证，不能因不在列表中就宣称无法适配。

## 目录

- 核验方法与适配记录
- 语音和角色表演入口
- 场景音频、独立音效与视频拟音
- 本地模型和第三方封装
- 规则缺失、变更与使用边界

## 核验方法与适配记录

先完成平台与材料询问。随后只查询本次选定的工具、任务和控制，不每次重新调研整个市场。优先实际型号文档／官方模型卡／接口参考，其次官方操作指南；宣传页只用于其明确说明的能力。第三方教程可帮助定位，不用来证明官方接口或授权。用户固定旧版或本地快照时核对对应版本，不能拿新版规则改写旧版。完整的用户内部工具说明可作为所述版本的依据，不要求公开网址，也不扩大成未经查证的厂商通用能力。

为当前目标维护简短适配记录：

| 记录项 | 核对内容 |
| --- | --- |
| 身份 | 厂商、产品、模型 ID／版本、网页／App／API／SDK／本地封装 |
| 任务 | TTS、音色设计、复刻、转换、多人对白、非语言人声、SFX、场景音频 |
| 台词位置 | 文本框、JSON 字段、消息角色或脚本段；是否会自动改写 |
| 声音身份 | 预置音色、设计描述、注册音色或参考；哪些能跨请求复用 |
| 表演控制 | 自然语言说明、标签、SSML、参数；音色类型／具体声音、语言、模式、位置、作用范围和互斥规则 |
| 参考 | 输入模态、格式、大小／数量／时长、转写要求、上传与引用方式 |
| 制作控制 | 真正支持的时长、循环、多人、轨道、空间、流式、格式及限制单位 |
| 证据 | 对应版本的官方链接及支持该结论的章节／字段，或用户提供说明的适用范围；核验日期；是否仅为宣传或预览能力 |

对本次实际使用的每项控制，内部核对“输入位置 → 适用条件 → 互斥／依赖 → 生效状态 → 依据”。生效状态区分**支持并生效、接受但忽略、接受但降级、不支持、未核实**，不能把请求不报错当作控制有效。普通交付无需展示整张内部表，只解释会改变结果的限制。

同一官方页面的通用概述与具体型号段落冲突时，优先对应型号和入口的明确说明，并查相应 API／版本记录；仍无法消解就保留待核状态。页面能打开或属于官网，不代表所有段落适用于同一版本。

用户没有要求 API 时，不输出不必要的请求体。用户要求 API 时按当前接口 schema 写；JSON 合法不等于模型、标签、参考和商业资格都有效。

### 常见语法误迁移

- 自然语言导演说明、方括号、圆括号、SSML、发音词典不是通用格式。
- 同名 `voice` 可能是系统声音名称、已注册 ID 或音频内容。核对含义，不能只对照字段名。
- 预置、设计、复刻可能是三个型号或三个接口；能写声音描述不代表能克隆，也不代表后续获得持久声音 ID。
- `stream=true` 只说明协议选项，不能自动推导实时首音频、逐句返回或低延迟。
- 单次多人、多个参考、角色数、分轨和场景音效是不同能力，逐项核对。
- 文本长度的字符、UTF-8 字节、token 和音频秒数不能互换。只保留任务确实需要的限制。
- 网页套餐、开发 API、第三方聚合、本地权重分别核对；不移植另一入口的字段、默认值或数据承诺。

## 语音和角色表演入口

以下“重点”是进入对应适配时要查什么，不是默认把所有控制塞入每条提示。

| 平台／家族 | 适配重点 | 官方入口 |
| --- | --- | --- |
| **MiMo** | 预置、VoiceDesign、VoiceClone 分开；风格与台词消息位置特殊 | [使用指南](https://mimo.mi.com/docs/zh-CN/quick-start/usage-guide/audio/speech-synthesis-v2.5)；另读本技能 Seed Audio 与 MiMo 参考 |
| **MiniMax** | 普通 TTS 的台词、音色／语速等设置、人声标签与 Voice Design 描述分开；核型号及同步／流式入口 | [合成指南](https://platform.minimax.cn/docs/guides/speech-t2a-websocket)、[音色设计](https://platform.minimax.cn/docs/api-reference/voice-design-design) |
| **豆包／Seed-TTS** | 核 3.0 与旧接口、HTTP 与 WebSocket、音色兼容、InlineTag／SSML；不要当作 Seed Audio | [3.0 接口](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-http-streaming?lang=zh)、[标签实践](https://docs.volcengine.com/docs/doubao-voice/audio-emotion-tag-inline-best-practices?lang=zh) |
| **百炼 Qwen TTS／CosyVoice** | 型号、入口、音色类型／具体声音及语言共同决定指令和方言控制；云端与开放模型分开，Next 场景音频另查 | [TTS 选型](https://help.aliyun.com/zh/model-studio/tts-model/)、[指令与方言支持](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide) |
| **StepAudio TTS** | 音色、语速与发音映射；TTS 与 Gen／旧本地 EditX 不混用 | [TTS 指南](https://platform.stepfun.com/cookbook/stepaudio-3-tts) |
| **智谱 GLM-TTS** | 云 API 的声音、速度、输出模式；与 GLM-ASR、GLM-4-Voice 及本地权重区分 | [云端指南](https://docs.bigmodel.cn/cn/guide/models/sound-and-video/glm-tts) |
| **腾讯云／天籁** | VoiceType、SSML、同步／长文本入口；TokenHub 托管与原厂入口分别核对 | [语音能力表](https://cloud.tencent.com/document/product/1073/92668)、[天籁接口](https://cloud.tencent.com/document/product/1823/140153) |
| **百度／千帆** | 大模型 TTS、复刻和具体流式接口的文本、声音、参数 | [产品文档](https://cloud.baidu.com/doc/qianfan-api/s/kmwbqllhq) |
| **讯飞** | 合成版本、声音训练／复刻与风格模式；模型和声音资源是否匹配 | [声音复刻文档](https://www.xfyun.cn/doc/spark/reproduction.html) |
| **Grok TTS** | REST 单次/流式与 WebSocket 不同；预置音色、语言、内联及包裹标签、发音映射与时间戳 | [TTS 指南](https://docs.grok.com/developers/model-capabilities/audio/text-to-speech)；另读 [Grok 专题](platform-grok.md) |
| **ElevenLabs** | 具体型号的 Audio Tags、SSML、声音设置和多角色入口；SFX 另查 | [TTS 操作](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech)、[v4 型号](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) |
| **Gemini TTS** | 台词与风格输入、多说话人定义、预置／自定义声音限制；Live 是另一工作流 | [语音生成](https://aistudio.google.com/docs/speech-generation) |
| **Google Cloud TTS** | Chirp 与其他引擎各自的语言、SSML、流式和声音支持；不套 Gemini API | [Chirp 3 HD](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd) |
| **OpenAI Sound** | ChatGPT／Codex 的合成语音与对白。按角色保留台词和表演要求 | [Sound 语音与音效](platform-openai-sound.md) |
| **OpenAI Speech／Realtime** | 核当前接口、型号生命周期、声音与指令位置。另区分 ChatGPT 语音对话 | [语音生成](https://developers.openai.com/api/docs/guides/text-to-speech)、[型号迁移](https://developers.openai.com/api/docs/deprecations) |
| **Azure Speech** | DragonHD、MAI 与其他声音族的 SSML 支持不同；核自定义声音准入和预览状态 | [HD 声音](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)、[MAI 声音](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices) |
| **Amazon Polly** | 引擎、声音与语言组合；按该引擎核 SSML，不把 Neural 能力套到 Generative | [声音目录](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html)、[Generative](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html) |
| **Cartesia** | 速度、音量、情绪的真实参数和适用语言；速度控制不等于固定时长倍率 | [控制说明](https://docs.cartesia.ai/build-with-cartesia/capability-guides/volume-speed-emotion) |
| **Inworld** | TTS 与 Flash 的 steering 支持、指令持续范围及重置；核当前版本 | [型号](https://docs.inworld.ai/tts/tts-models)、[表演指令](https://docs.inworld.ai/tts/capabilities/steering) |
| **Fish Audio** | 实际模型选择／请求头、局部表演和发音标记；云端与自部署语法分开 | [S3 Pro 与 Drama 3](platform-fish.md)；[官方模型目录](https://docs.fish.audio/developer-guide/models-pricing/models-overview) |
| **Deepgram** | Flux TTS 与 Aura 的端点、语言／声音状态不同；别把 ASR 名称等同 TTS | [Flux TTS 声音](https://developers.deepgram.com/docs/flux-tts/voices) |
| **Mistral Voxtral TTS** | 型号及预览状态、标签／音素支持；先查是否接受自由导演说明，不能自造该字段 | [TTS 指南](https://docs.mistral.ai/studio/audio/text-to-speech) |
| **Speechify** | 选定 Simba 版本的 SSML 支持；“接受参数”与“实际生效”分别判断 | [API](https://docs.speechify.ai/build/api-reference/v1/audio/speech) |
| **Rime／Sarvam** | 实际语种、单声音与语言绑定、型号和声音 ID；不预设所有工具都支持中文 | [Rime](https://www.rime.ai/tts-models)、[Sarvam](https://docs.sarvam.ai/api/api-guides-tutorials/models/bulbul) |

Murf、WellSaid、LOVO／Genny、Typecast、Descript、Play 系服务等创作／企业入口也可适配。先确认当前仍在服务、实际产品与界面，再核其文档；不要靠历史榜单默认选择。声音转换类 Respeecher、Altered 等先确认原始表演音频和目标声音，不把转换当成无参考 TTS。

### 需保留的版本差异示例

这些差异来自本次整理日的官方材料，后续使用仍复核所选版本：

- 豆包 3.0：HTTP 与双向流式的标签集合不同；单向 SSML 与 InlineTag 互斥，双向没有同样的 SSML 路径。旧 2.0 的 `context_texts` 不直接照搬。
- Eleven v4：Audio Tags 与不支持 SSML 的边界需要保留，不能把 Azure／Polly 的 `<break>` 当成必然生效。
- Inworld TTS-2：steering 与 Flash 的支持不同；持续指令的结束／重置需按官方语法。
- Mistral Voxtral TTS 3：发布时没有自由自然语言风格指令；不能凭其他 TTS 经验增加该能力。
- Speechify Simba 3.x：官方说明某些 emotion／emphasis 标记被接受但不执行，需查实际支持表。
- 百炼 CosyVoice：同一型号的系统音色、复刻音色和设计音色可能采用不同的指令规则；方言支持也按音色类型核验，不能只检查模型名。见上表所链“指令与方言支持”的对应章节。
- MiniMax：当前指南中的 `text_normalization_mode=quality` 只对指定型号的非流式 HTTP 生效；其他组合可能静默按 `basic` 处理。只有需要此设置时再核支持范围，避免复制一个看似成功但实际降级的参数。见 [文本归一化说明](https://platform.minimax.cn/docs/guides/speech-t2a-websocket)。

## 场景音频、独立音效与视频拟音

| 平台／路线 | 应如何组织输入 | 查证入口 |
| --- | --- | --- |
| **OpenAI Sound** | 用自然语言交代声源、时机、听音位置和叠加关系，成品按实际声源分别制作 | [Sound 语音与音效](platform-openai-sound.md) |
| **Seed Audio** | 角色、原台词、动作、环境和时间关系组成场景提示；按版本及实际入口核参考与分轨 | [1.5 发布说明](https://seed.bytedance.com/zh/blog/introducing-seed-audio-1-5-audio-creation-for-professional-production)；另读专门参考 |
| **Qwen Audio Next** | 使用专门场景音频脚本／prompt 与参考机制；不套普通 TTS 或开放 Qwen3-TTS 参数 | [模型](https://help.aliyun.com/en/model-studio/qwen-audio-3-1-tts-next)、[场景音频 API](https://help.aliyun.com/en/model-studio/audio-generation-api) |
| **StepAudio Gen** | 角色、脚本、场景声音与出现顺序；保持 preview 信息；参考能力单独核 | [Gen 指南](https://platform.stepfun.com/docs/zh/guides/models/stepaudio-3-gen) |
| **ElevenLabs Sound Effects** | 声源、动作、质感与空间；时长、循环与遵循度按当前 SFX 型号设置 | [SFX 文档](https://elevenlabs.io/docs/overview/capabilities/sound-effects) |
| **Adobe Firefly SFX** | 具体事件描述；按实际入口核提示语言、时间线和口技引导；口技并非身份克隆 | [功能](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-audio/text-to-sound-effects.html)、[时间线](https://helpx.adobe.com/firefly/web/firefly-video-editor/generate-audio/generate-sound-effects.html) |
| **Stable Audio 非音乐路线** | 选择实际音效型号和入口；区分 Small SFX、本地权重与云 API，避免进入音乐创作 | [提示指南](https://stability.ai/guides/stable-audio-3-prompt-guide)、[Small SFX](https://huggingface.co/stabilityai/stable-audio-3-small-sfx) |
| **MOSS-SoundEffect** | 环境、动作与动物等声音；与同家的 TTS／TTSD 区分 | [官方模型卡](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) |
| **HunyuanVideo-Foley** | 实际视频与文字共同输入，先确认视频可用；别声称仅文字就满足视频参考路线 | [官方仓库](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley) |
| **DupDub SFX／其他创作平台** | 核实际音效模块及其独立控制，不沿用同网站 TTS 输入 | [DupDub 音效入口](https://www.dupdub.com/ai-sound-effect) |

可灵、Veo、Seedance 等视频带声路线：用户明确选择这种工作流时，核当前视频型号的声音输入方式，并与视频提示词工作协调。不要仅凭“可生成带声视频”推导存在独立纯音频 API。

## 本地模型和第三方封装

本地先明确 **权重版本／变体 + 推理工具或 Web UI／节点版本 + 任务**。社区页面名称可能与原模型不同；以实际封装可见字段和对应版本官方用法建立映射，不直接迁移云 API。

| 家族 | 必须区分的事项 | 官方源 |
| --- | --- | --- |
| Qwen3-TTS | Base、CustomVoice、VoiceDesign 的输入与指令能力不同；Base 参考／转写不等于设计描述 | [仓库](https://github.com/QwenLM/Qwen3-TTS) |
| CosyVoice／IndexTTS | 具体权重、音色参考、情绪参考／文本控制及发音模式；云端 CosyVoice 另查 | [CosyVoice](https://github.com/QwenAudio/CosyVoice)、[IndexTTS](https://github.com/index-tts/index-tts) |
| VoxCPM | 基础参考与带逐字稿的延续式参考分模式；别把 `prompt_wav_path` 一律认定旧版废弃 | [仓库](https://github.com/OpenBMB/VoxCPM)、[VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) |
| GPT-SoVITS／F5-TTS／OpenVoice | 具体版本、参考音频与转写、基础 TTS／转换组合；不能仅靠自然语言声线描述假装可运行 | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS)、[F5](https://github.com/SWivid/F5-TTS)、[OpenVoice](https://github.com/myshell-ai/OpenVoice) |
| MOSS-TTS／FireRedTTS／Dia | 单人、多角色、长文本与参考轮次分型号，核支持语言和标记 | [MOSS](https://github.com/OpenMOSS/MOSS-TTS)、[FireRed](https://github.com/FireRedTeam/FireRedTTS2)、[Dia2](https://github.com/nari-labs/dia2) |
| MiMo-Audio／GLM-TTS／Step-Audio-EditX | 与各自当前云模型分开；声音编辑是否依赖已有音频 | [MiMo](https://github.com/XiaomiMiMo/MiMo-Audio)、[GLM](https://github.com/zai-org/GLM-TTS)、[EditX](https://github.com/stepfun-ai/Step-Audio-EditX) |
| Fish Speech／Higgs／ZONOS／NeuTTS | 核准确模型卡、标签、参考与许可；不同变体不可混称同一套规则 | [Fish](https://github.com/fishaudio/fish-speech)、[Higgs](https://huggingface.co/bosonai/higgs-tts-3-4b)、[ZONOS2](https://github.com/Zyphra/ZONOS2)、[NeuTTS](https://github.com/neuphonic/neutts) |
| Kokoro／VibeVoice／CSM／Orpheus 等 | 预置声音、续写、实时与多角色的能力边界，以及当前可获得的版本 | [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M)、[VibeVoice](https://github.com/microsoft/VibeVoice)、[CSM](https://github.com/SesameAILabs/csm)、[Orpheus](https://github.com/canopyai/Orpheus-TTS) |

对于未列出的模型先找官方仓库／模型卡，再查看用户实际封装。开源许可证、可下载权重、参考人物声音权利和托管服务合同是不同层，不能互相替代。

## 规则缺失、变更与使用边界

- 官方页面不可读时，换官方语言版本、同站接口页或官方仓库；仍无法确认则清楚列未知项，请用户提供入口说明，或询问是否先交通用稿。
- 原参考与当前官方规则冲突时采用当前适用规则并说明影响；不要改写用户需求来隐藏不兼容。
- 提示词选型遇到停服、型号退役或账号门槛时说明障碍，按已有代选授权或用户选择处理。Sound 的制作故障按官方流程处理，不套用选型建议。
- 在实际克隆、上传私人素材、商用交付、独立音效转售或公开发布相关时，核所选入口对应的同意、数据处理、输出许可与标识要求。普通提示词写作不强加与任务无关的全部审批。
- 套餐免费、代码开源或能调用 API，均不自动证明任意输出用途合法。也不能因条款暂未查明就声称明确禁止。
- 不把广告的“高一致性”“精准同步”变成经自己实测的结论；任何生成效果承诺都需相应实际证据。
