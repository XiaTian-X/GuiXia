# HappyWan 适配

核验日期：2026-12-10。HappyWan 单独适配，不与 Wan3.0、HappyHorse 共用字段。以下区分提示词写法、百炼 HTTP、官方网页/CLI 和第三方；先确认模型、入口和模式，不替用户切换版本或入口。

## 选择入口

| 入口 | 处理方式 |
| --- | --- |
| HappyWan 官网网页 | 用官网编辑器当前实际提供的模式、素材标签和设置；从界面插入素材标签，不凭文件名编造绑定。只知道模型、不知道入口时，可先写自然语言稿，再确认需要的按钮或字段。 |
| 百炼 HTTP API | 读下方模式表，使用 `happywan`、`happywan-prime` 或地区所提供的 `happywan-prime-us`；Prime 是速度档，不当成更高画质档。异步接口、模型、业务空间专属域名与 Key 地域须匹配，不用旧的共用 DashScope 域名。见 H1。 |
| 百炼 CLI | 2.21.0 的常规 `bl video generate`/ `bl video ref` 在没有显式模型或配置等覆盖时默认 HappyWan；Token Plan 不沿用此默认。该版 `bl video edit` 不接受 HappyWan，不能因 HTTP 支持就交付该命令。HappyWan 官网 CLI 是另一入口，按其当前命令与帮助核验，不混用。见 H4–H5。 |
| 百炼 Token Plan（套餐） | 先区分 CLI 与套餐 HTTP。CLI 2.21.0 可显式用 `--model happywan`（标准版），不接受 Prime；`bl video edit` 仍不支持 HappyWan。套餐 HTTP 使用北京套餐专用入口和订阅 Key，官方只列 `happywan`，支持编辑和续写；按套餐文档核对字段及资格，不套普通业务空间域名。若套餐内必须用 Prime，说明当前入口限制，不自动换模型或切到按量入口。见 H4、H10。 |
| Runway Dev API | 结合 [Runway 档案](platform-runway.md) 与 H6：标准版 `model=happywan`，Prime 版 `model=happywan_prime`（下划线；不是百炼的 `happywan-prime` 或 `happywan-prime-us`）。沿用用户指定的档位，不因入口不同自动降为标准版；两档共用以下端点，且都须提供 `promptText`。文生及无关键帧参考可查 `/v1/text_to_video`，关键帧用 `/v1/image_to_video` 的 `promptImage`（单张默认首帧，明确末帧用 `position: last`）；关键帧不混其他参考。以原片参考、编辑或续写时，在 `/v1/video_to_video` 通过 `promptVideo` 传入原片，按下方规则核对模式与时长。续写仅传源片，只返回新增片段。不要承诺百炼式双向整片，也不把 Dev API 事实当作 Runway 网页控件。 |
| fal | 按标准/Prime 和所选模式查对应端点的输入 Schema（H7–H9），而非照用百炼 JSON。标准/Prime 的续写端点用 `video_url` 作为 Video 1，额外视频用 `reference_video_urls`，从 Video 2 起；`duration` 指新增片段，只返回新增片段。当前续写 Schema 未列图像/音频引用字段，即使页面简介提及，也不放进可执行稿。 |
| 其他入口（含 Qwen Cloud）、用户界面与文档不一致 | 先核验所用具体入口。无法核验时先给创作正文与所需素材角色，把字段、返回范围或账号可用性标为待确认。 |

**Runway Dev 视频模式（标准版与 Prime，2026-12-12 复核，H6）。** `/v1/video_to_video` 默认用 `mode=reference` 参考生成。编辑须显式传 `mode=edit` 并省略 `duration`。续写须传 `mode=extend`，在 `promptText` 中说明前接或后接。编辑和续写沿用原片画幅，`ratio` 按分辨率选 `auto_480p`、`auto_720p` 或 `auto_1080p`。

**Runway Dev 续写时长（H11）。** 出 API 参数前，核对源片实际时长。`duration` 只填新增段的 **2–45 整秒**，输入视频与输出合计不得超过 **90 秒**。例如 30 秒源片后接 5 秒，填 `duration=5`，只返回新增的 5 秒。越界时给可行时长或分段方案，不悄悄改掉用户指定时长。源片时长不明时，可先给提示词，并标注总时长未校验，不把参数稿声称为可直接提交。

## 百炼 HTTP 模式与素材

| 用户想做的事 | `parameters.reference_task_type` | 素材与交付 |
| --- | --- | --- |
| 纯文生 | `auto` | 只给 `input.prompt`，不传 `media`。 |
| 首帧、仅尾帧、首尾帧 | `auto` | `input.media` 用 `first_frame`、`last_frame` 或两者；仅尾帧无需补首帧。沿用官方示例的 `ratio=adaptive`，不和任何 `reference_*` 混传。 |
| 用参考重新生成 | `reference` | `reference_image`、`reference_video`、`reference_audio` 按需要组合；正文绑定素材用途；不是编辑原片。 |
| 在原片上改局部或整片 | `edit` | 源片用 `reference_video`，可有辅助图/音频。 `ratio=adaptive`、`duration=-1`；返回编辑片，可能略短于原片，精确时长或未改处严格不变需验收。 |
| 在原片前后续写 | `extend` | `ratio=adaptive`，默认仅给源片 `reference_video`。单向 `duration` 是新增时长，只返回新片段，前接或后接原片；双向 `duration` 是原片与两端新增段合计，返回完整片，不再重复拼入原片。 |

- H1 的 `extend` 参数定义与同页素材组合及部分 H2 示例对图/音频混合输入存在冲突。按明确的字段定义交付视频输入方案；额外图/音频若是硬要求，说明该组合待验证，先提供不依赖它们的正文或分步方案，不悄悄丢素材或改成 `auto`。片段中间补齐、剧情重构或 Remix 是创作意图；未核实对应控制时，不虚构接口模式。
- `media` 每项为 `type` + `url`。普通参考按类型独立计数，如上传次序为图片 A、视频 B、图片 C、音频 D，则依次称图1、视频1、图2、音频1。不要把网页插入的 `@` 标签或 HappyHorse 的 `[Image 1]` 当成 HTTP 规范。封装入口以自己的素材顺序为准。
- H1 参考上限：50 图、10 视频、10 音频；视频与音频分别累计不超过 45 秒。显式输出时长为 2–45 整秒；`-1` 让模型判断，编辑必须为 `-1`。分辨率用 `480P`、`720P`、`1080P`，默认 24 fps（不是帧率可调的承诺）。`input.prompt` 最多 25,000 字符。需要 API 交付时再核验媒体格式、大小与地域等参数。
- `parameters.audio=false` 去掉整条输出音轨，不用于只去配乐、只换一句话或局部静音。需要声音就保留 `true`，在正文分别写要变与要留的声音；严格保留原声时明确靠实测确认，必要时后期合回授权原轨。
- `return_last_frame=true` 是另行返回生成结果的 JPEG，独立于作为输入的 `last_frame`。无已确认的专用负向、智能扩写或中间帧字段；用正文表达意图，不借用 `negative_prompt`、`prompt_extend`、`middle_frame` 或 Wan 文档/链接素材类型。

## 写提示词与交付

1. 单镜头先写主体、场景和主要动作，按需加镜头、光线和声音，不套长表。已有分镜或提示词，保留其结构和作者指定内容，只改这次要求的部分。
2. 复杂需求按需写总览、素材用途、全片共用设定、逐镜动作/运镜/声音。给动作写起点、接触或变化、结束；只有实际需要时才标镜头区间和声画触发点。总时长和画幅放已确认的设置区；没有独立控件时可作为意图写明。镜内时间不是逐帧命令，先检查台词与动作窗是否足够。
3. 为每份参考明确用途和范围。角色外观、动作、运镜、场景、风格和声音可取自不同素材；同一视频若也提供声音，单独说明采用哪一段。仅尾帧先写如何抵达结尾，不把尾图当开场。宫格/分镜板/中间姿势只有普通参考位置时，用正文写顺序与过渡，不许诺精准命中。白模只借明确指定的站位、动作或相机轨迹；人物外观、材质和声音另绑，不默认继承白模粗糙表面或临时音轨。没有白模时正常写稿，不要求先制作；用户另要制作白模时才把官方白模 Skill 作为独立工具考虑。
4. 准确台词保留原字与分配的说话人；区别“参考音色说新词”“重演同一句”“直接使用录音并按口型/动作对时”。独立配音、拟音与配乐仍按主流程分工。编辑写清源片及源时间码、修改对象、保留的画面与声音；续写写前接、后接或两端、衔接时的动作阶段和环境声，区分源片与成片的时间线。
5. 交付可复制正文、必要素材绑定/实际设置、关键验收点。用户只要正文就不输出接口参数。如素材没看见或不能被入口读取，注明缺口，使用约定代称，不描述未见内容；写稿不自动上传、运行 CLI 或生成。

## 来源

- H1 [百炼 HappyWan HTTP API](https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference)
- H2 [百炼 HappyWan 提示词指南](https://help.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)
- H3 [HappyWan 官方 Skills 索引](https://www.happywan.cn/.well-known/agent-skills/index.json)，官方文字方法与工具边界见 [来源与公开 Skill](sources-and-skills.md)。
- H4 [百炼 CLI 2.21.0 发布说明](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.md#2210---2026-12-09)
- H5 [HappyWan 官网 CLI](https://www.happywan.cn/cli)
- H6 [Runway Dev HappyWan API](https://dev.runwayml.com/learn/happywan-api)、[Runway Dev HappyWan Prime API](https://dev.runwayml.com/learn/happywan-prime-api)
- H7 [fal HappyWan 入口和各模式端点](https://fal.ai/happy-wan)
- H8 [fal 标准续写 Schema](https://fal.ai/models/alibaba/happy-wan/extend-video/api)
- H9 [fal Prime 续写 Schema](https://fal.ai/models/alibaba/happy-wan/prime/extend-video/api)
- H10 [百炼 Token Plan 视频 API](https://help.aliyun.com/zh/model-studio/token-plan-video-generation#happywan)
- H11 [Runway Dev API 输入规格](https://docs.dev.runwayml.com/assets/inputs/)
