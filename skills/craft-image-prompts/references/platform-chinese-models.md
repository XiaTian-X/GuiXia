# 中文平台与模型

核验日期：2026-12-02。这里区分产品网页、官方 API 与开源自部署模型；名称相似不代表参数或账号开放范围一致。具体模型、数量、尺寸、格式与请求 schema 在使用时查下列官方页面。

## 即梦与 Seedream

**入口。** 即梦网页/App、火山方舟、BytePlus ModelArk 和第三方服务分别识别。用户只说“即梦”且只要正文时用自然中文完成，不追问 API；需要真实透明、图层、批量或字段时才核对所选模型与入口。Seedream 4/4.5 的提示指南可以借用表达原则，不能拿旧版参数配置新型号。

**正文。** 用连贯语言交代主体、动作、环境、用途和关键视觉关系；重要约束靠前，风格仅补对结果有作用的内容。图内文字用引号逐字列明；编辑写清修改对象、目标状态和保留部分。多图使用真实输入顺序，明确哪张提供主体、哪张提供环境或风格，不把所有图片整幅照搬。

**透明与分层。** Dola Seedream 5.5 文档支持原生 RGBA；对应 API 的 `background` 有 `auto`、`transparent`、`opaque`，透明使用 `background=transparent` 配合 `output_format=png`。`response_format` 是返回形式，不把它当图像编码格式。5.0 Pro/Flash 的图转 RGBA 路线与 5.5 的文生/图生 RGBA 条件不同；不能因为旧路线要求已有 alpha 就限制所有新版输入。图层分解是单独操作，不能将其参数、普通 RGBA 和文本“分层”混成一项，不能仅凭结果有多个 PNG 宣称已交付 PSD。

**其他设置。** 大小预设、参考数、顺序批量和流式返回随模型变化。5.0 Lite 的字段不要直接迁移到 5.5；Canvas Pro 某处出现负面栏不证明即梦网页和全部方舟端点有同一字段。Seedream 图像与 Seedance 视频分别适配，既有动图规则负责静态基准、动作帧与验收。

官方来源：[4/4.5 提示指南](https://docs.byteplus.com/en/docs/modelark/seedream-4-0-5-0-prompt-guide)、[图像生成教程](https://docs.byteplus.com/en/docs/modelark/image-generation-tutorial)、[图像 API](https://docs.byteplus.com/en/docs/ModelArk/image-generation-api)、[Seedream 5.5](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/seedream-5-5)、[Canvas Pro 指南](https://docs.byteplus.com/en/docs/seedream/canvas-pro-user-guide)。部分 docs 页面只返回外壳时，优先读取 ModelArk 的官方正文或其 Markdown 版本，不用缓存片段编造完整请求。

## 通义千问 Qwen Image 与万相 Wan

**入口与正文。** 阿里云百炼、通义/万相产品界面、开源模型本地运行和第三方接口分开处理。正文使用自然中文或英文，交代主体关系、布局、光线/风格和逐字文案；能支持长文字不代表成图免校对。用户已定的长文案不因某指南建议简短就擅自删改，可将精确排字交给文字层。

**版本差异。** 当前官方文档已涉及 Qwen Image 3.0/2.1 与 Wan 2.7。不要依据旧版本的单个示例提供通用参数：

| 对应模型或入口 | 防错要点 |
| --- | --- |
| Qwen Image 2.1 与 3.0 的官方生成/编辑 API | `negative_prompt` 仅支持该文档中的 3.0 系列；2.1 不支持。参考上限也不随版本单调增加：文档列 3.0 为 1–3 张，2.1 为 1–10 张。 |
| Qwen 的 OpenAI 兼容协议与 DashScope 协议 | 前者 size 写法如 `1024x1024`，后者如 `1024*1024`。`negative_prompt`、`prompt_extend` 等扩展参数不是 OpenAI 官方同名端点的普遍能力；SDK 的 `extra_body` 与直接 HTTP 请求层级须按协议。 |
| Qwen `prompt_extend_mode` | `direct` 可用于文生图/图生图；`agent` 的适用范围为文生图，不把它带到图生图。扩写是否开启依据需要且按支持范围设置。 |
| Wan 2.7 image/pro | 当前图像指南说明不支持 `negative_prompt`、`prompt_extend`；保留必要限制的自然语言意思，不创建无效负面字段。 |
| Wan 2.7 连续生成 | `enable_sequential` 与 n 上限不代表必定生成恰好 n 张；与部分颜色/思考控制不兼容。精确张数要规划并核对实际输出。 |
| Wan 2.7 Pro 高分辨率 | 4K 支持有文生图和非连续等条件，编辑另有范围；不将某个 4K 文生图能力推广到所有编辑。 |

**参考与编辑。** 指明基图、产品/人物和允许变化的背景，必要时区分“编辑已有图”与“图文交错新作”；不要将返回多张图当作角色稳定或动作连续的证据。用户要真 SVG、透明或视频时按相应端点核验；Wan 这个系列名称本身不能证明所选图像模型会返回视频。

官方来源：[图像生成与模型选择](https://help.aliyun.com/zh/model-studio/text-to-image)、[Qwen Image 生成与编辑 API](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)、[万相图像编辑](https://help.aliyun.com/zh/model-studio/wan-image-edit)、[万相 2.7 API](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)、[提示词指南](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)。兼容性以具体模型端点优先，不用旧提示指南的负面示例覆盖新型号限制。

## 腾讯混元 HunyuanImage

### 开源 HunyuanImage 3.0

本分支依据官方 HunyuanImage 3.0 仓库及提示指南；不由开源 checkpoint 能力推断腾讯产品网页或第三方服务的能力。识别基础模型、Instruct 与蒸馏变体，以及实际推理工作流。下述托管旧型号停用不等于开源 3.0 停用。

用自然语言将主体和动作放在前面，再按任务加环境、风格、构图与光线。支持详细描述不代表必须写成长文；文字密集海报/UI 与摄影/绘画的优化重点不同，分别处理阅读顺序和画面表现。官方预训练模型与 Instruct 的提示扩写/思考路线不同，不能把自动扩写视为所有部署均启用；模型自行推断比例与用户通过接口指定实际尺寸也要分开。

局部编辑与多图条件按 Instruct 及实际入口核验，明确要改与要保留的属性。权重、LoRA、采样器和尺寸由已确认的工作流决定，不混入 MJ 后缀。仅需要提示词时不要求用户下载权重或配置推理环境。

官方来源：[HunyuanImage 3.0 仓库](https://github.com/Tencent-Hunyuan/HunyuanImage-3.0)、[官方提示指南](https://github.com/Tencent-Hunyuan/HunyuanImage-3.0/blob/main/Hunyuan-Image3.md)。

### 官方托管 Hy-Image-3.5-preview

先区分 TokenHub 与 CloudBase，两者当前均有 `hy-image-v3.5-preview`，但调用协议与历史传递方式不能直接互换。仅写正文时用自然语言完成，不要求用户配置 SDK；需要可执行请求才读对应调用页。不把开源的推理参数、`bot_task` 或 `image_size` 拼入托管请求，也不虚构负面、权重或蒙版字段。

- **TokenHub：** 当前 3.5 路线使用按旧到新排列的 `messages`，最后一条 user 消息是本轮指令，文本和参考图放入对应 content。下一轮接回前轮 `messages`、原样返回的 `assembled_history`，再追加新 user 消息；相同 `session` 用于路由/缓存，不代替历史。最多 20 张图涉及历史截断，不能把超限后的自动截断当作所有参考都已送达。
- **CloudBase：** 使用其 SDK 的 `cloudbase` 通道；下一轮 `messages` 由前轮消息、返回的 `assembled_history` 与本轮 user 消息组成。不要只换旧 `hunyuan-image` 通道的模型字符串，或把 TokenHub 的 HTTP 示例直接当 SDK 调用。
- **正文与输出设置：** 写清各参考的身份、构图或风格角色，以及本轮修改/保留项。精确 4K 用对应入口的显式 `size` 路线，不同时追加面积档；`generate_max_pixels` 最高为 2K 面积档。当前官方参数表与组合说明对同时传两者的结果不一致，组合行为保留待核验。搜索设置及返回结果逐入口核对；不把正文“4K”、面积档位或成功返回当精确尺寸与内容验收证明。

**已生效的托管停用：** TokenHub 的 `hy-image-v3` 于北京时间 2026-11-12 23:59:59 下线；CloudBase 小程序成长计划的 `HY-Image-3.0-Plus-4090-Tob-v1.0` 与 `HY-Image-v3.0-I2I-ToB-v1.0.1` 于 2026-12-01 0 点下线。旧指南仍含旧 ID 时以相应停用公告判断可用性。TokenHub 同一公告中的 Seedream Lite 下线也仅适用于该托管入口，不能推广到方舟或 BytePlus。

官方来源：[TokenHub 当前模型](https://cloud.tencent.com/document/product/1823/135744)、[TokenHub Hy 调用](https://cloud.tencent.com/document/product/1823/135745)、[TokenHub 停用公告](https://cloud.tencent.com/announce/detail/2524)、[CloudBase 3.5 与多轮历史](https://docs.cloudbase.net/ai/image-model/hy-image-3.5-preview)、[CloudBase 停用范围](https://docs.cloudbase.net/ai/ai-inspire-plan-image-3.0-offline)。
