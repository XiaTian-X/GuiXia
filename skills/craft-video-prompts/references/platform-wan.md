# 通义万相 / Wan 适配

核验日期：2026-11-22。百炼 API、万相网页及其他平台托管 Wan 分别核验；官方模型能力不等于第三方入口已开放全部字段。

## 路由与版本

- 百炼是宿主服务，不能据此认定底层模型为 Wan。未确定模型或用户选择 HappyHorse 时，读 [百炼与 HappyHorse](platform-bailian-happyhorse.md)。
- 若用户明确使用 HappyWan，转 [HappyWan 档案](platform-happywan.md)；不要沿用 Wan3.0 的文档/链接素材或把旧稿自动迁移。
- Wan3.0 使用统一视频模型入口，读 W5、W6；Wan2.7 按文生、参考或编辑任务读 W2、W7、W8；旧云 API 读对应旧版文档；开源/自托管按下文另分流。
- W1 是跨版本提示词指南，不能用其标题或某一示例替代模型确认。先说明图像是开场/结束边界还是角色/背景参考，再选择模式和输入结构。
- 用户明确旧模型时继续适配旧模型，不主动换成更新版本。

## Wan3.0 已核验分支

- `wan3.0-video` 与 `wan3.0-video-prime` 的统一 API 使用 `input.media`，以每项的 `type`、`url` 区分素材。首帧/尾帧、图片/视频/音频参考、文档与网页不是可随意互换的角色；先按 W5 的素材组合规则检查，再写引用。[W5]
- `file` 与 `link` 各限一个且二选一；传入任一类型时，`parameters.prompt_extend` 必须为 `true`。网页输入仅支持无需登录的公开页面；不要因用户已精修正文便统一建议关闭扩写。[W5]
- `reference_audio` 是参考输入；`parameters.audio` 是有声/无音轨输出开关，默认 `true`。参考音色、沿用音频内容和只去掉对白/配乐分别表达，不能互相代替。[W5、W6]
- 编辑与延长仍需在正文说明源视频、变化或前后方向及保留项，按 W5 对应任务核对比例、时长和输入限制。不要从 Seedance 搬入 `omni_reference_task_type`，也不从 Wan2.7 直接继承全部字段。[W5、W6]
- W6 已提供单独的 3.0 写法与官方 `wan3-pe.zip` 分发链接；已读取指南，未审计该包正文，不据此声称完整 Skill 已核验。

## 提示词改写

1. 文生：先写主体、场景和运动；按需要补光线、景别、视角、运镜与风格。用具体动作替换空泛的画质赞词。[W1]
2. 图生：图片已经提供外观与场景，正文重点补运动和相机变化；要固定镜头时明确写出，并保持主体仍按要求动作。[W1]
3. 多镜头：先给全片事件和共享身份，再列镜头序号、时间段与本镜行为；保证动作与对白在总时长内可完成。
4. 参考生成：明确各素材提供角色、背景、动态或声音中的哪些内容，逐一绑定。Wan2.7 用“图1”“视频1”，英文写 `Image 1`、`Video 1`（有空格、首字母大写）；3.0 还可用“音频1”。按媒体类型分别计数，并与实际输入顺序对应；不能保留旧版 `character1` 却不重建绑定。[W1、W5、W6、W7]
5. 音画：分别写人物台词、说话语气和速度、物体动作产生的音效及背景音乐；角色与台词明确对应。音频是否输入、是否自动生成要与本次接口匹配。
6. 首尾帧：让动作路线连接两个状态；精确字幕、固定 Logo、帧级同步等需求另准备素材或后期步骤，不用长篇提示词承诺精确实现。

## 不可混用的字段差异

| 情况 | 已核验行为 | 提示词/设置交付 |
| --- | --- | --- |
| Wan2.6 多镜头 | `shot_type=multi` 需要 `prompt_extend=true`；设置优先于正文 | 把两项设置单列，并写逐镜正文 [W3] |
| Wan2.7 单/多镜头 | 不再支持 `shot_type`；通过正文组织镜头 | 单镜头可明确“生成单镜头”；多镜头列镜头序号 [W1] |
| Wan2.7 文生/参考负向 | 有 `negative_prompt` | 只在专用字段放与目标相关的排除项，不默认堆一长串质量词；不据此推定 3.0 或其他模式也有该字段 [W2、W7] |
| 提示词扩写 | `prompt_extend` 是接口设置 | 区分用户正文与服务扩写；不要把精修正文或“关闭扩写”写成通用建议 |

## 使用与迁移检查

- 拿到模型与任务后才核验时长、分辨率、参考数量、音频、扩写和种子；避免把旧版参数范围写成平台永久能力。
- 从 2.6 迁移到 2.7 时，重写镜头控制方式并去除已失效字段；不只是替换模型名称。参考生成还要把 `input.reference_urls` 字符串数组改为 `input.media` 对象数组，用 `type`、`url` 指定图像/视频并重建正文引用。[W7]
- 2.7 仍支持 `prompt_extend`；保留用户原有选择并解释它用于扩写，已不是多镜头的前置条件。旧请求若有 `size`，按原画质/画幅迁移到 `resolution` 与 `ratio`，不擅自代换目标数值。[W2]
- 2.7 参考生成默认有声，不照搬 2.6 的 `audio` 配置；可在 `media` 对应图像/视频项中用 `reference_voice` 绑定音色，不能把它改写为独立音频素材项。3.0 的 `reference_audio` 与 `audio` 则按上一节处理。[W5、W7]
- 2.7 视频编辑使用 `wan2.7-videoedit`，待编辑视频在 `media` 中的 `type` 为 `video`，辅助参考图为 `reference_image`。编辑正文写改动与保留项，不套用 R2V 的 `reference_video` 角色或把重新生成当作编辑。[W8]
- 画面负向约束与真实输出开关分开；例如接口添加的角标由该入口的 `watermark` 设置控制，正文排除“水印”不等于配置了该开关。[W2]
- 声音、视频参考与主体库能力按任务核验；不能把某模型的音频支持扩大到全部 Wan 模型。
- 固定种子只能帮助对比；不能保证相同请求产生逐帧一致结果。[W3]
- 已核验的是本文件标注的入口与差异；用户网页、账号/地区、第三方封装和未列出的模式组合仍需按实际任务核验。可先提供草案，不伪造精确参数。

## 开源与自托管分支

- 确认具体权重/修订、任务类型和实际工作流：官方脚本、Diffusers、ComfyUI 原生节点或第三方封装不可混为同一入口。Wan2.2 官方仓库分别提供 T2V、I2V、TI2V、S2V、Animate 等路径，按本次任务读取对应说明。[W9、W10]
- 核对正向/负向文本实际接入位置、首帧/身份/动作/音频的素材角色，以及工作流中的扩写开关、扩写模型与目标语言；需要精确设置时查看用户工作流或节点文档，不照搬百炼字段与素材标签。[W10]
- 官方脚本中的 `use_prompt_extend` 与扩写语言选择是该脚本的控制项，不能当成每个节点都存在的通用参数。用户只要提示词时，确认必要模式后交付正文，不自动扩大为安装或部署任务。

## 官方来源

- W1：[视频生成 Prompt 指南](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- W2：[Wan2.7 文生视频 API](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- W3：[Wan 旧版本文生 API：含 2.6](https://help.aliyun.com/en/model-studio/legacy-wan-text-to-video-api-reference)
- W4：[Wan 旧版本首帧图生 API](https://help.aliyun.com/en/model-studio/legacy-image-to-video-api-reference/)
- W5：[Wan3.0 视频生成 API](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- W6：[Wan3.0 视频生成 Prompt 指南](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- W7：[Wan2.7 参考生视频 API](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- W8：[Wan2.7 视频编辑 API](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- W9：[Wan2.2 官方仓库](https://github.com/Wan-Video/Wan2.2)
- W10：[Wan2.2 官方生成脚本](https://github.com/Wan-Video/Wan2.2/blob/main/generate.py)
