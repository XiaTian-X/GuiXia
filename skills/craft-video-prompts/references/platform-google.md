# Google 视频平台适配

基础资料核验：2026-11-22；Omni 续写上下文与返回范围复核：2026-11-23；Flow 现行型号复核：2026-12-10。以下是对应官方入口的文档结论；执行前复核所选模型及模式，提示词不保证精确运动、身份或时序。

## 先识别入口与模型

- 区分 Google Cloud／Gemini Enterprise Agent Platform（原 Vertex AI）、Gemini API／AI Studio、Flow、Gemini App，以及第三方平台中的 Google 模型。
- Gemini API 的 Veo 3.1 Preview 三个端点已于 2026-10-22 停用；官方指向 Gemini Omni 1.2 Flash 或 Cloud GA Veo。Cloud 文档仍列 `veo-3.1-generate-001`／`veo-3.1-fast-generate-001`。不得将局部下线写成 Veo 全平台下线。[G1–G2、G8]
- 同一篇 Google 通用指南可能同时讲 Veo 与 Omni；具体输入能力和字段仍以当前模型、任务与接口为准。用户只说“Google／Veo”时先补齐入口；可以先交付标为通用草案的镜头意图。

## Veo：Cloud 入口的改写规则

- 文生：按需要写镜头、主体、动作、环境及风格，省略无关项。短片的多地点剧情宜拆成片段，不把复杂分镜硬挤进一次短生成。[G4–G5]
- Cloud Veo 3.1 模型卡列出的提示语言为英语。中文交流时可给中文意图与英文执行稿；准确台词保留用户原语言，不据此承诺中文对白效果，也不把这条规则推广到所有 Google 入口。[G8]
- 图生：源图负责已有视觉，正文优先写主体动作、运镜和环境变化；例如 `The person slowly turns toward the window. The camera gently pushes in as the sheer curtain moves in the breeze.` 仅在需要引入或改变视觉元素时补写。[G5]
- 首尾帧与主体参考分开：首尾帧规定起止状态；主体参考用于外观。将素材交给真实对应入口，不仅在正文声称“参考已上传”。[G3、G6]
- 声音另起句写，区分环境声、音效和对白；明确说话者。Veo 官方建议以“说话者 says: 台词”表达对白，避免引号诱发画面文字。中文台词保留原文，具体语言效果须查看结果。[G4–G5]
- 只有当前入口提供独立负向栏／`negativePrompt` 时才填写；用需要排除的事物名称，如用户确实要求时写 `subtitles, extra people`，不在该栏写“no／don't”长句。[G3–G4]

## Gemini Omni 1.2 Flash：Gemini API 的改写规则

- 单镜头目标要明确连续镜头；官方说明默认可能组织多镜头叙事。需要多镜头时写清顺序，可用自然语言时间或时间码；它们是创作指导，精确剪点仍需检验。[G7]
- 不支持独立负向参数；正文可加入简短的 `No dialogue` 等要求。不能套用 Veo 的独立负向栏或 Runway 的纯正向惯例。[G7]
- 用自然语言交代各图片／视频的角色；旧 `<FIRST_FRAME>`、`<LAST_FRAME>`、`<IMAGE_REF_0>`、`<VIDEO_REF_0>` 标签已弃用。自然语言先行，仅模式识别失败时再核验 `task` 参数及其输入限制。[G7]
- 视频局部编辑用简短改变指令，并说明保留其他内容；例如“把天空改成晚霞，保留其余画面和动作”。[G7]
- 区分待编辑／续写的源视频与辅助参考视频：辅助参考视频只用于新生成，不能随编辑或续写加入；参考图可用于新生成、编辑及提示驱动续写。首尾帧插值和每轮续写支持 3–10 秒，不照搬文生视频的 15 秒上限。[G7]
- 能生成原生音频不等于能接收音频参考；该 API 不支持上传音频、音频参考或人声编辑（voice editing），辅助参考视频的音轨被忽略。上传含说话者的视频不能直接续加对白；需要原生成链继续对白时核验 `previous_interaction_id` 多轮路径并保留真实交互状态。[G7]
- 续写仅追加片尾，不支持向前或片中扩展；续写提示中的 0 秒指新增部分的开始。说明动作、声音如何继续，不能把追加要求写成修改原片全部内容。[G7]
- 此 API 续写使用前片最后 10 秒作上下文，每轮新增 3–10 秒，延长结果总长上限 30 秒。更早离场的角色/物件可能不在上下文中，需要时用允许的提示或参考图重新交代。官方说明保留较早原片，但为衔接可能改写输入的部分末尾帧；不能承诺整个源片逐帧不变。[G7]
- 官方当前仅充分支持英语提示；其他语言未完成评估。可给中文意图与英文执行稿，指定台词保持用户原语言，不能承诺中文对白效果。[G7]

## Omni：Google Cloud 续写的独立规则

Cloud 的视频延长文档对 Omni 列出：可输入任意长度视频，使用最后 10 秒作上下文；返回最多最后 30 秒原片加 3–10 秒新增内容，最长 40 秒。因此长源片的返回结果不包含全部开头，需要按实际覆盖区间保留原片前段并组合。上下文、保留范围与新增量是三件事；这套返回规则不能套给 Gemini API、Flow 或 Gemini App。[G13]

## Flow 网页：按实际模式放素材

- Frames 模式分别放首帧、尾帧，正文写两帧间的动作；Ingredients 模式放身份、物件、环境等参考并说明用途。真实已上传资产可用 `@资产名`，已建角色用 `@角色名`，自己的已建头像用 `@me`；这些是 Flow 宿主引用，不能复制到 Gemini API。[G9]
- Omni Flash 的 Ingredients 可从 Voices 选择预设或已建声音，并以 `@Voice` 引用；自定义声音基于预设及文字调整。声音参考只支持 Ingredients，其他生成模式会报错；这不等于 API 开放任意音频上传。[G9]
- 当前续写用 Omni Flash 1.2 的 Extend，需 Google AI Plus／Pro／Ultra 订阅；描述后续动作，可用最多三张参考图维持一致性。不要沿用旧 Veo Extend 操作。[G10–G11]
- 现行 Flow 指南列 Omni Flash 1.2 与 Veo 3.1 Lite。Lite 用于标准 720p 生成，文生、首帧及首尾帧可选 4／6／8 秒，Ingredients 仅 8 秒；不支持视频编辑或 Extend。需编辑、续写或放大时核对 Omni Flash 1.2、具体模式及订阅；不承诺 Lite 有放大入口。
- Veo 3.1 Fast／Quality、Omni Flash 1.1 与旧 Veo Extend 不作为现行 Flow 路线；旧项目先核存量素材及现行入口。此变化不改变 Google Cloud GA Veo 的适配规则。Gemini API 中旧 Omni 1.1 自动路由至 1.2，不把它当作独立模型，也不把 API 路由机制套给 Flow。[G2、G10]

## Gemini App：会话、素材与头像

- 当前视频入口使用 Gemini Omni 1.2 Flash；用自然语言生成、继续编辑或请求声音。该 App 当前允许上传一段视频及最多五张图片，不照抄 API 的参考数量或字段。[G12]
- 在同一会话给具体变更或续长要求；指定“改什么、保留什么”。已创建或获分享的头像通过 `@Google用户名` 引用；头像可包含视觉和声音形象，不与 API 的音频参考限制混为一谈。[G12]
- 上传视频编辑、头像及部分生成形式存在地区、订阅与逐步开放限制；依用户可见入口核实本次可用性，不仅因模型文档列出能力就承诺可操作。[G12]

## 输出与未核验项

- 分开给“适用入口／模型／模式、可复制正文、素材放置、实际设置”；时长、比例、分辨率及参考组合从该入口核验，避免把正文里的数值当作已配置参数。
- 上述 Flow／App 基础流程已核验；用户账户实际开放项、未列控件、第三方封装及其版本仍须按任务复核。不得照抄 Cloud 或 Gemini API 字段到网页。
- 未实测生成效果；官方文档的能力描述不等于用户素材上的保真、声音或连续性验收。

## 官方来源

- G1 [Video generation in the Gemini API](https://aistudio.google.com/docs/video)
- G2 [Gemini API deprecations](https://aistudio.google.com/docs/deprecations)
- G3 [Generate videos using first and last video frames](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-first-and-last-frames)
- G4 [Video generation prompt guide](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/video-gen-prompt-guide)
- G5 [Best practices for generating videos](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/best-practice?hl=en)
- G6 [Generate videos from references](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-references?hl=en)
- G7 [Gemini Omni Flash](https://aistudio.google.com/docs/omni)
- G8 [Veo 3.1 Cloud 模型卡](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/veo/3-1-generate)
- G9 [Create videos in Google Flow](https://support.google.com/flow/answer/16353334?hl=en)
- G10 [Google Flow models and supported features](https://support.google.com/flow/answer/16352836?hl=en)
- G11 [Edit videos and build scenes in Google Flow](https://support.google.com/flow/answer/16935718?hl=en)
- G12 [Generate videos with Gemini Apps](https://support.google.com/gemini/answer/16126339?hl=en)
- G13 [Extend videos：Google Cloud](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/extend-videos)
