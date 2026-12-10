# 来源与公开技能参考

核验日期：2026-11-15（Asia/Shanghai）。本文件供研究来源、更新适配器或解释设计依据时按需读取。
本技能原创实现，仅借鉴公开资料的方法；不导入第三方代码，不附第三方模板全文。
记录基于可读取的原始页面；没有安装或运行这些项目，也没有进行生成音频的试听测试。

## 目录

- [资源类别](#资源类别)
- [十个代表性资源](#十个代表性资源)
- [证据与更新方法](#证据与更新方法)
- [使用这些资料的边界](#使用这些资料的边界)

## 资源类别

| 类别 | 实际提供什么 | 在本技能中的作用 |
|---|---|---|
| 提示词创作 skill | 具有 SKILL.md 的需求分析、创作、修改流程 | 借鉴引导方式、约束处理和输出结构 |
| 生成执行 skill | 具有 SKILL.md，并指导调用 SDK、CLI 或服务 | 了解真实入口；不因研究而安装、登录或消费额度 |
| 提示词集合/指南 | 词汇、示例、经验或模型介绍 | 补充语言和构思；不等于模型能力证明 |
| CLI/MCP 实现 | 可执行的服务接入与工具接口 | 与提示词创作分开评估权限、依赖和维护状态 |

一个仓库可以同时包含多类内容。以具体文件和用途分类，不凭仓库名称或安装命令判断。

## 十个代表性资源

### P01 — ElevenLabs 官方 music

- 原始文件：[music/SKILL.md](https://github.com/elevenlabs/skills/blob/main/music/SKILL.md)；类别：生成执行 skill。
- 已读内容：自然语言生成与 composition plan 分路；当前示例使用 `music_v2_5`，并介绍视频配乐、编辑和扩展入口。
- 可借鉴：把风格描述、分段文本和设置分开；根据任务选择简单提示或结构化计划。
- 许可/依赖：[仓库](https://github.com/elevenlabs/skills)及文件标示 MIT；实际执行需要网络、API key 和相应服务额度，使用官方 SDK/CLI。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。高级功能、账户可用性和接口默认值仍以当前官方文档为准。

### P02 — ElevenLabs 官方 sound-effects

- 原始文件：[sound-effects/SKILL.md](https://github.com/elevenlabs/skills/blob/main/sound-effects/SKILL.md)；类别：独立音效生成执行 skill。
- 已读内容：事件音、环境声、声音纹理与 UI 音；当前示例显式使用 `eleven_text_to_sound_v3`，文本与时长、循环等字段分开。
- 可借鉴：用声源、动作、材质、距离、空间和持续方式描述声音，不给所有音效套音乐流派模板。
- 许可/依赖：文件及仓库标示 MIT；执行需要网络、API key、官方 SDK/CLI 和服务额度。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。`loop` 属于特定接口，不是所有音乐模型的通用字段；生成后仍检查接缝。

### P03 — MiniMax 官方 music-caption-rewriter

- 原始文件：[music-caption-rewriter/SKILL.md](https://github.com/MiniMax-AI/MiniMax-Music3/blob/main/skills/music-caption-rewriter/SKILL.md)；类别：纯文本提示词创作 skill。
- 已读内容：将描述和可选歌词标签整理为 Global Metadata、Vocal Details、Arrangement；按风格索引逐级读取参考。
- 可借鉴：明确约束优先级，保留段落局部指令，区分歌词与编曲描述，不凭空补精确 BPM、调性或声线。
- 许可/依赖：[GitHub 仓库](https://github.com/MiniMax-AI/MiniMax-Music3)未见独立 skill 许可；[权重仓库许可](https://huggingface.co/MiniMaxAI/MiniMax-Music3/blob/main/LICENSE)为自定义 COMMUNITY LICENSE，其对 GitHub skill 的适用关系未核定。改写仅使用文本，模型推理另有依赖。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。借鉴方法并原创实现，不按 MIT 处理或复制其模板库。

### P04 — MJorgin / suno-v6-cookbook

- 原始文件：[suno-v6-songwriter/SKILL.md](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/SKILL.md)；类别：社区纯文本创作 skill 与双语指南。
- 已读内容：模型分流、局部修改、中文歌词和故障诊断；将官方事实、推导建议、社区实测、假设和旧版经验标开。
- 可借鉴：证据分级、按任务加载参考、给出可比较的下一轮修改方向。
- 许可/依赖：[仓库 README](https://github.com/MJorgin/suno-v6-cookbook)标示文本 CC-BY-4.0；建议型 skill 无服务调用或凭据依赖。
- 维护/边界：2026-11-15 读取，目标为 v6；最后提交日期未核验。社区项目不代表 Suno 官方，版本名称新不等于全部技巧已实测。

### P05 — melodic-software / songwriting suno

- 原始文件：[songwriting/skills/suno/SKILL.md](https://github.com/melodic-software/claude-code-plugins/blob/main/plugins/songwriting/skills/suno/SKILL.md)；类别：社区提示词创作与排错 skill。
- 已读内容：按创作、歌词、风格和排错任务路由资料；会标出部分技巧的证据较弱，正文主要面向 v5.5。
- 可借鉴：渐进加载、排错流程和对经验可信度的标示。
- 许可/依赖：[仓库](https://github.com/melodic-software/claude-code-plugins)标示 MIT；提示词创作不等于已接入 Suno，其他插件能力另计。
- 维护/边界：2026-11-15 读取，正文记录核验日期 2026-07-18；最后提交日期未核验。固定标签数量、字符预算和旧版设置不直接迁移。

### P06 — Cyndei01 / suno-skill

- 原始文件：[suno-song-creator/SKILL.md](https://github.com/Cyndei01/suno-skill/blob/master/skills/suno-song-creator/SKILL.md)；类别：社区创作 skill，附脚本和可选自动化。
- 已读内容：需求采集、参考研究、字段组织、字符计数、评审和保存；主文件较长，模型内容仍明显偏旧。
- 可借鉴：只有确有字段上限时才使用确定性字符计数；将参考作品偏好转成具体音乐要素。
- 许可/依赖：[README](https://github.com/Cyndei01/suno-skill)标示 MIT；计数脚本使用 Python/Node，另有可选浏览器上传流程。
- 维护/边界：2026-11-15 读取；最后提交日期未核验。README 的插件 v2.0.0 包含 suno-song-creator v1.1.0 与独立的可选上传 skill，二者属于不同版本层级；上传需用户选择及提交前确认。不沿用其旧版模型设置或额外流程。

### P07 — bitwize-music-studio / suno-engineer

- 原始文件：[suno-engineer/SKILL.md](https://github.com/bitwize-music-studio/claude-ai-music-skills/blob/main/skills/suno-engineer/SKILL.md)；类别：社区音乐项目工作流 skill。
- 已读内容：歌曲/纯音乐分流、专辑与轨道上下文、生成设置和偏好记录；正文已经写入 v6 家族。
- 可借鉴：系列作品的一致性、保留有效元素、区分用户偏好和模型默认值。
- 许可/依赖：[仓库](https://github.com/bitwize-music-studio/claude-ai-music-skills)标示 CC0-1.0；skill 依赖其插件目录、前置技能和可选 MCP。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。不继承作者个人风格默认值或对模型、设置、段落标签的无条件要求。

### P08 — inference-sh / ai-music-generation

- 原始文件：[ai-music-generation/SKILL.md](https://github.com/inference-sh/skills/blob/main/tools/audio/ai-music-generation/SKILL.md)；类别：第三方平台 CLI 生成执行 skill。
- 已读内容：通过 `belt` 调用平台上架的音乐应用，包含游戏、播客、视频和广告等示例。
- 可借鉴：先查询可用应用和真实 schema，再装配参数；明确服务提供方与底层模型的区别。
- 许可/依赖：[仓库](https://github.com/inference-sh/skills)根目录未见 LICENSE，许可未核验；依赖 belt、平台登录与相应额度。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。第三方应用 ID 不是原厂接口；“royalty-free”等简述不能替代具体条款。

### P09 — yzfly / awesome-music-prompts

- 原始资料：[awesome-music-prompts](https://github.com/yzfly/awesome-music-prompts)；类别：提示词集合与写法指南，有中文入口，不是 Agent Skill。
- 已读内容：器乐关键词描述与歌词、结构标签、风格字段组合的写法；同时包含多个模型时期的内容。
- 可借鉴：词汇组织、描述维度和中文解释，不批量复制现成提示词。
- 许可/依赖：仓库标示 MIT；阅读、构思无账号依赖，实际生成各按目标服务处理。
- 维护/边界：2026-11-15 读取 main；最后提交日期未核验。模型分类与语法兼容结论需官方复核；例子不证明效果或跨模型可移植性。

### P10 — ElevenLabs 官方旧 elevenlabs-mcp

- 原始仓库：[elevenlabs-mcp](https://github.com/elevenlabs/elevenlabs-mcp)；类别：MCP 服务实现，不是提示词创作 skill。
- 已读内容：音频 API 工具接入；仓库标示 2026-08-20 归档，README 明确停止主动维护。
- 可借鉴：分别判断模型能力、工具实际暴露的功能、用户账户权限和当前维护状态。
- 许可/依赖：仓库标示 MIT；执行需要 uv/Python、API key、网络及服务额度。
- 维护/边界：2026-11-15 核验归档状态；最后提交日期未核验。不作为默认安装依赖，不用旧 README 推断当前价格或免费额度。

## 证据与更新方法

| 标记 | 含义 | 可支持的结论 |
|---|---|---|
| 官方明示 | 当前官方文档、API schema、模型卡或原始许可直接说明 | 对应版本和入口的已声明能力；不扩大到所有账户或其他入口 |
| 设计推导 | 根据已核验能力作出的工作流或创作建议 | 明示为建议，不能宣称厂商保证效果 |
| 社区经验 | 作者自己的公开技能、范例、实验或排错心得 | 仅作候选技巧；有音频、设置和复现条件才能称实测 |
| 未核验 | 来源缺失、页面不可读、互相冲突或只有转述 | 保留未知；不填成硬参数、许可结论或推荐依据 |

增补资源时，先从搜索结果找到作者仓库或官方文件，聚合站只作导航；打开实际 SKILL.md 或提示词正文。
记录文件 URL、读取日期、目标模型及入口、已知维护日期、许可标示、执行依赖和可借鉴的一点。
抽查参考链接和字段是否仍有效。区分页面抓取日期、文章发布日期与 Git 提交日期；无法核实就写未知。
遇到新版本、界面字段不符、官方弃用或结果异常时，按当前官方资料重新核验相关适配器。
使用简短释义和原创例子；需要复用具体代码或大量文本时另查对应文件许可及保留义务，不推定公开即自由复用。

## 使用这些资料的边界

本清单提供来源和设计依据，不构成音质排名、版权认定或第三方项目认证。
同一 skill 中可能混有官方事实、社区经验和作者偏好，不能将整份文件统一标为官方可靠。
精确秒点、循环接缝、响度、旁白避让和分层同步需要实际音频及后期验证，提示词与文本评测不能替代。
保持本技能主流程简洁：用户给用途与听感，按需加载目标入口资料，再输出可用提示词和少量明确的下一步。
