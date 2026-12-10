# Google 与 FLUX

基础核验日期：2026-12-02；Nano Banana 3 与 FLUX 3.1 专项核验：2026-12-10。先遵守主指令及平台路由的交付、素材和授权规则；本文件提供提示适配，不代表当前环境有这些平台的执行工具。
型号、入口和 API 可能变化。写可执行代码前重新查目标端点的当前 schema；不要把下列必要字段拼成跨版本通用请求。

## Gemini / Nano Banana：先识别型号与入口

Nano Banana 是 Gemini 原生图像生成系列的官方名称；“香蕉”“Pro”等第三方标签不能单独确定模型。

| 官方别名 | Gemini API 模型 ID | 影响提示规划的区别 |
| --- | --- | --- |
| Nano Banana 3 | `gemini-nano-banana-3` | 1K–8K、原生透明、硬遮罩与可编辑分层 SVG；见 [新版专项](platform-nano3-flux31.md)。 |
| Nano Banana 2.1 | `gemini-nano-banana-2.1` | 通用生成与多轮编辑；支持 1K、2K、4K，不沿用 2 的 0.5K 档。 |
| Nano Banana 2 Lite | `gemini-3.1-flash-lite-image` | 仅 1K；偏重快速生成和简单编辑，不适合作为复杂多参考、长序列编辑的默认选择。 |
| Nano Banana 2 | `gemini-3.1-flash-image` | 上一代通用型号；支持 0.5K 至 4K。用户已选定时不静默升级。 |
| Nano Banana Pro | `gemini-3-pro-image` | 复杂设计、文字与品牌一致性任务；输入为文字和图片。 |

初代 Nano Banana 已公告待退役，不列为新任务默认选择；若现有项目已指定，见 [旧项目迁移](platform-legacy-migration.md)，不要静默换模。

区分 Gemini App、Google AI Studio / Gemini Developer API、Google Cloud / Vertex AI 及第三方服务。网页套餐、上传数量、模型别名与开放 API 字段不自动互通。
2.1、2 和 Lite 的模型卡列有视频输入，但图片模型仍输出静态图像或文字；不要把视频输入理解为视频生成。实际播放任务按动图或视频工作流处理。

官方来源：[生成指南与别名](https://aistudio.google.com/docs/image-generation)；[2.1 模型卡](https://aistudio.google.com/docs/models/gemini-nano-banana-2.1)；[Lite 模型卡](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite-image)；[2 模型卡](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)；[Pro 模型卡](https://aistudio.google.com/docs/models/gemini-3-pro-image)。

## Gemini：语言、文字、多图与编辑

- 用自然语言说明用途、主体关系、构图和视觉目标。官方优选语言包含简体中文；遵从用户语言，不强制先译成英文。
- 需要排字时先确定准确文案，再逐字引用，说明位置、层级、字形观感、颜色和必要换行。译图时指定只替换哪些原文，并列出要保留的版式与图像。
- 将每张输入绑定实际顺序和角色，例如“图 1 保留人物外貌；图 2 只借姿势；图 3 只借背景”。说明可借与不可借的属性，避免让所有参考同时决定身份、服饰和风格。
- 编辑按“目标位置／识别特征 → 改成什么 → 保留什么”写；将脸部、衣着、机位、背景、光线等真正重要的保留项说清。继续编辑需保持正确基图或对话上下文。
- 大改动可拆为有依赖的步骤；每一步仍绑定基图和保留项，不默认上一轮生成已经满足要求。参考图数量上限不保证身份保真或长序列一致。
- 多参考任务分别核对可提交总数、按角色/对象划分的一致性目标和高保真建议；“最多若干张效果最佳”不是协议硬上限，不把某一 Nano Banana 型号的数量推广到全系列。
- 优先描述期望状态，例如“背景为整洁空墙”；必要禁项仍可用自然语言表达。不要添加未经目标接口证实的 `negative_prompt`、CFG 或采样器字段。
- 语义局部编辑不等于二值蒙版，也不保证区域外逐像素不变。按实际成图检查准确文字、参考身份和保留区域；不要承诺未经证实的 alpha 或真实 SVG 输出。

官方来源：[提示与编辑指南](https://aistudio.google.com/docs/image-generation)；[Pro 提示建议与参考角色](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)。

## Google：正文与 API 设置分开

- Gemini Developer API 当前图像指南采用 Interactions：画面内容进入 `input`；图像响应用 `response_format`，其 `type: "image"` 下配置 `aspect_ratio`、`image_size`；连续交互可用 `previous_interaction_id`。
- Vertex / Google Cloud 的 `generateContent`、`streamGenerateContent` 路线使用其自己的内容与生成配置结构。不要把 Interactions 的请求字段、响应对象或历史 ID 塞入 Vertex 示例。
- `image_size` 的支持档位、大小写、画幅枚举以及 SDK 命名依模型和入口核对。Lite 文档的档位写法等存在差异时，不拼凑成“已验证可用”的代码。
- 搜索依据需要实际启用该型号支持的搜索工具；正文中写“联网查找”不能代替工具配置。可用性和结果来源另行核对，不假定所有 Nano Banana 型号都有搜索能力。
- 旧教程和 Imagen 迁移页可能仍展示 `generate_content`；写新代码时跟随当前目标接口文档，不将不同年代示例混用。

官方来源：[Interactions 图像设置](https://aistudio.google.com/docs/image-generation#optional-configurations)；[Google Cloud 图像生成](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/image-generation)；[Google Cloud 图像编辑](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/gemini-edit-images)。

旧 Imagen 的停用范围和迁移提示见 [旧项目迁移](platform-legacy-migration.md)；常规 Gemini 任务不加载。

## FLUX：区分代际、图像与视频

FLUX 3 Image、FLUX 3 Image Klein 是图像路线；FLUX 3 Video 和 FLUX 3 Max 是视频路线。FLUX.2 [max] 则属于图像型号，不因同有 Max 就套用视频能力。

| 图像路线 | 参考输入与必要设置差异 |
| --- | --- |
| FLUX 3.1 Image：`/v1/flux-3.1-image` | 独立遮罩、`match_first_image`、顶层 `bounding_boxes`；见 [新版专项](platform-nano3-flux31.md)。 |
| FLUX 3 Image：`/v1/flux-3-image` | 使用 `images` 数组，最多 10 张；支持 `aspect_ratio`、`resolution`、成对的 `width` / `height`，以及 `grounding`。编辑的 `resolution: "match_input"` 按该端点限制使用。 |
| FLUX 3 Image Klein：`/v1/flux-3-image-klein` | 同样用 `images`，最多 10 张；另有 `seed`、`steps`、`output_format`。当前 schema 没有 `match_input` 档，也未列 `grounding`、`version`，不要照搬主型号字段。 |
| FLUX.2 [max] / [pro] / [flex] / [klein] | API 使用 `input_image`、`input_image_2` 等编号字段；各型号及 Playground 的上限不同。`guidance`、步数等控制逐端点核对，不能迁入 FLUX 3 Image。 |

FLUX 3 Image 的当前 schema 没有 `seed`、`guidance`、`prompt_upsampling` 或旧式 `input_image`。其自动扩写不等于有同名开关；需要严格对照时记录可见的扩写结果。
实际调用时，提交回执不是成图；按 `polling_url` 核对任务达到 `Ready` 后读取 `result.sample`，可见扩写从 `result.prompt` 核对。失败或其他状态不冒充完成；仅写提示词不执行提交或轮询。
宽高同时指定时覆盖画幅和分辨率档；档位不等于任意像素尺寸。主型号与 Klein 的自动画幅、编辑尺寸规则有差别，硬性尺寸要求应明确设置并检查成品。
托管 FLUX 3 Klein 有自动扩写；本地推理的提示预处理另查其指南，不能由托管体验推定本地流程已经具备同样步骤。

官方来源：[模型目录](https://bfl.ai/models)；[FLUX 3 Image schema](https://docs.bfl.ai/api-reference/utility/generate-an-image-with-flux-3)；[Klein schema](https://docs.bfl.ai/api-reference/utility/generate-an-image-with-flux-3-klein)；[Klein 使用指南](https://docs.bfl.ai/flux_3/flux3_image_klein)；[FLUX.2 编辑](https://docs.bfl.ai/flux_2/flux2_image_editing)；[返回与扩写](https://docs.bfl.ai/flux_3/flux3_image_layout)；[任务状态](https://docs.bfl.ai/api-reference/utility/get-result)。

## FLUX：正文、多图与保留目标

- 用连贯句子说明可见内容、主体关系和材质光线；无需堆叠质量词。按用户语言写，画面内文字保持原文并加引号，补充位置、层级和字形；不承诺特定语言排字必然无误。
- FLUX 3 的 `images` 顺序即参考顺序。编辑通常把基图放在第一张，再逐张说明人物、商品、风格或环境的作用；“Image 1”对应第一张，不依据文件名猜编号。
- 写清哪个对象从什么状态改成什么，列出需保持的身份特征、构图和未编辑部分。不要把输入数量当作一致性承诺，也不要用一次整体重绘冒充精确像素保持。
- FLUX 3 Image / Klein 当前没有独立 `negative_prompt` 字段；FLUX.2 官方提示指南也不支持负面提示。将排除意图转成清楚的目标状态，必要的“保持不变”可以留在自然语言中。
- FLUX.2 的场景 JSON 可作为提示内容，但不等于请求 schema；FLUX 3 的布局框另按下一节处理，不把两者混成统一参数。

官方来源：[FLUX 3 基础提示](https://docs.bfl.ai/guides/prompting_unified_basics)；[技术限制](https://docs.bfl.ai/guides/prompting_unified_technical)；[多参考编辑](https://docs.bfl.ai/guides/prompting_editing_multi_reference)；[FLUX.2 提示指南](https://docs.bfl.ai/guides/prompting_guide_flux2)。

## FLUX 3 Image（非 3.1）：需要空间约束时才使用 bbox

- 框表是放在 `prompt` 字符串中、接在场景说明后的 JSON 数组，不是新增 API 字段；简单编辑无需强加坐标。
- 坐标必须为 0–1000 的整数，顺序为 `[top, left, bottom, right]`，不是常见的横纵点对。`[0, 0, 500, 500]` 表示左上四分之一区域。
- 新布局每行使用 `id`、`bbox`、`desc`；正文用 `<id>` 指向元素。描述与框共同确定目标，数组本身不说明美术方向。
- 编辑行使用 `from`、`src_bbox`、`tgt_bbox` 等字段；`from: "ref_image_0"` 指第一张参考图，而正文的 Image 1 也指这张图。转换时检查从零和从一开始的编号差异。
- 源框与目标框相同可表达保留位置，不同则表达移动或缩放；保留内容仍须在描述中说清。坐标控制不是区域外逐像素不变的验收证据。
- 新增、替换或重新着色的元素用 `from: null`、`src_bbox: null`，在 `tgt_bbox` 和 `desc` 给出目标；不套用保留/移动行的来源设置。删除则保留来源定位、将 `tgt_bbox` 设为 `null`，正文同时说明删除对象及其影子等关联内容。正文与行表必须一致。
- 按规划框时的画幅提交；画幅变化会改变实际区域形状。核对边界、遮挡与文字留白，再检查成图；不要保证小框或精确尺寸必然被严格执行。

官方来源：[布局与编辑框完整规范](https://docs.bfl.ai/flux_3/flux3_image_bounding_boxes)；[FLUX 3 布局说明](https://docs.bfl.ai/flux_3/flux3_image_layout)。
