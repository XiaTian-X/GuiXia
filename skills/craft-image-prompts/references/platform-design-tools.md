# Firefly 与 Recraft 提示词适配

核验日期：2026-12-02。先执行主指令与平台路由。平台网页可能承载伙伴模型，按实际模型、入口和操作适配；本文件不授予账号或调用能力。精确请求字段、当前可用型号和界面差异使用时复核，不冻结价格或默认参数大全。

## Firefly：模型与生成正文

- 沿用已选模型。此次官方网页指南列出 Firefly Image 3、4、4 Ultra、5，同时允许伙伴模型，并明确设置随模型变化；不要把整个平台的能力归给每个 Adobe 模型。
- 普通生成用简单直接的主体、动作关系、场景、风格、光线和构图描述，省去“请生成一张”等空泛开头。官方“至少三个词”是描述充分性的提示，不机械要求中文拆成三个英文词。
- 字面文字放进引号并交代位置，保留原文、大小写、标点与必要换行。场景说明可翻译，画中文字不随之自动翻译；不承诺长中文一次准确或自动形成可编辑文本。
- 将比例、内容类型、视觉强度、效果等放在实际可用的控件；不要把 `--ar`、`--sref`、`--no` 或其他平台权重写成 Firefly 专用语法。
- Image 4 / 4 Ultra 的 Prompt enhancement 文档限定英文提示。不要推广为所有 Firefly 入口只支持英文，或假定 Image 5、伙伴模型有同一开关。
- 精确文案和强约束任务需记录扩写状态；可见扩写改变主体、文案或保留项时修正，不能假称已关闭不存在的设置。

官方来源：[生成图像](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/generate-images-from-text-descriptions.html)、[提示写法](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/writing-effective-text-prompts.html)、[移动端文字提示](https://helpx.adobe.com/firefly/mobile/generate-images-with-text-to-image/generate-images-using-text-prompts/create-images-from-text-prompts.html)、[提示增强](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/enhance-prompts-to-generate-images.html)。

## Firefly：参考、编辑与真实输出

- 区分 Composition 与 Styles：前者指导轮廓、深度及布局，后者指导视觉风格。分别使用所在控件的 Strength；不把任一种参考自动当作人物身份锁定。
- Edit image 可使用日常语言写增删改指令。指定被改对象、目标变化和保留范围；主体参考、附图数量与支持方式由实际所选 Adobe/伙伴模型决定。
- 多图编辑要标清基图及每张参考的用途。编辑器中的参考示例若来自伙伴模型，不能据此宣称 Firefly Image 模型具有同样能力。
- 专用 Edit text 入口可逐行修改图中可识别的水平拉丁文字，当前不支持非拉丁文字和 emoji；中文修字另选已核实的编辑或文字排版路线。这是该专用入口的限制，不推广为所有 Firefly 模型不支持中文。重绘后的字形仍须核对，不等于可编辑文字层。
- 真正矢量使用独立 Text to vector 入口；Firefly 路线有 Subject/Scene、风格参考与 SVG 下载。伙伴模型走其对应流程；普通位图写“SVG”不能保证产生路径。
- 透明素材可用 Edit image 的 Remove background；移除背景后立即下载可得到透明 PNG。保留 alpha 是文件要求，不能以白底、棋盘格外观或文件名代替检查。
- 图中文字可见正确、文字可编辑、路径可编辑和图层完整是不同目标；按照用户要求选择并核验交付载体。

官方来源：[构图参考](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/match-image-composition-to-reference-image.html)、[图像与风格控件](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/generate-images-from-text-descriptions.html)、[指令编辑](https://helpx.adobe.com/firefly/web/work-with-images/edit-images/edit-an-image-using-text.html)、[Edit text 范围](https://helpx.adobe.com/firefly/web/work-with-images/edit-images/edit-text-in-images.html)、[矢量生成](https://helpx.adobe.com/firefly/web/generate-vectors/text-to-vector/generate-vectors-using-text-prompts.html)、[移除背景](https://helpx.adobe.com/firefly/web/work-with-images/edit-images/remove-background.html)。

## Firefly：负面字段、API 冲突与视频

- 不默认每个网页模型都有独立负面栏。有实际字段才分别填写；否则在正文清楚表达必要限制，不伪造负面参数，也不机械附长串低质量词。
- Image5 的功能指南以 `referenceBlobs` 是否为空区分文生图与 instruct edit；只能据此理解操作角色，不能忽略实际端点 schema。
- 官方材料存在待复核冲突：功能指南示例仍包含 `aspectRatio`、`modelId`、`modelSpecificPayload`；迁移页说部分字段移除或改义，却同时列出 `modelSpecificPayload.prompt_reasoner`。迁移页还列出独立 `negativePrompt`。
- 因此，具体 API 请求必须按当前目标端点的 schema 核对；未解决冲突时只给已证实的正文和概念说明，不拼成“已验证可运行”的请求体。
- Generate video 是独立入口，Adobe 与伙伴视频模型有各自设置及参考机制。视频透明选项不证明普通图片生成支持透明；静态模型不能因平台有视频页就承诺输出动画。
- 用户需要播放动作、镜头或循环时转入动图流程；只负责起始帧时明确这一范围，不把“有动感”的静图等同视频。

官方来源：[Image5 功能指南](https://developer.adobe.com/firefly-services/docs/firefly-api/guides/how-tos/cm-generate-image/feature-guide)、[Image5 迁移说明](https://developer.adobe.com/firefly-services/docs/firefly-api/guides/how-tos/cm-generate-image/breaking-changes)、[视频生成](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-text-prompts.html)。

## Recraft：正文与模型设置

- 此次 API 文档在未附直接风格参考、也未指定模型时通常默认 `recraftv4_1`；直接风格参考另有默认路由，见下节。用户指定其他版本则沿用，不把默认值永久写死。Studio 的外部模型与 Recraft 自研模型分开识别。
- 用自然语言写主体、构图和环境，再按用途补充媒介、风格、情绪与属性。简短提示适合探索；版式、数量或视觉关系严格时可写详细约束，不以长度决定质量。
- 标志、图标与矢量任务重点说明几何、轮廓、配色、线条、排列、留白和小尺寸识别性；少堆写实材质词。V4 官方示例允许在正文表达“无渐变、无阴影”等限制。
- API 的模型、尺寸、样式引用、颜色与格式分别使用真实字段；其含义不等于 Midjourney 后缀。可编辑 SVG 需选 `_vector` 模型变体或明确的矢量操作，不能只改输出扩展名。
- V4.1 专页明确不支持 `negative_prompt`、预设样式 `style`、`text_layout`、`artistic_level`、`no_text`；可使用的自定义样式与颜色控制另行处理。
- Studio 的通用 Negative prompt / Avoid text 文档不证明所有模型或 API 支持这些控件。文生图 API 的负面字段限 V2/V3；V4/V4.1 无该字段不等于正文不能表达排除意图。

官方来源：[模型总览](https://www.recraft.ai/docs/api-reference/models/overview)、[V4.1 兼容说明](https://www.recraft.ai/docs/api-reference/models/recraft-v4-1)、[V4 提示指南](https://www.recraft.ai/docs/prompt-engineering-guide/prompting-with-recraft-v4)、[API 字段](https://www.recraft.ai/docs/api-reference/endpoints)、[Studio 负面提示](https://www.recraft.ai/docs/recraft-studio/image-generation/working-with-text-and-prompts/negative-prompts)。

## Recraft：参考图与编辑操作

- 风格参考借用视觉表现；人物、商品身份和编辑底图要另行绑定。不要把 `style_id` 描述成通用身份锁。
- 风格 API 可选已有 `style_id` 或直接附风格参考图，二者互斥。V4 风格支持 1–10 张参考，`flexible` / `precise` 控制风格匹配；专门的 V4 Styles 模型必须提供样式输入。
- 直接附风格参考且省略 `model` 时，当前默认 `recraftv4_styles`。Create style 省略模型也有自己的 `recraftv4_styles` 默认值。复用 `style_id` 前核对其创建模型，生成模型必须匹配；用户固定了模型时显式保持它，不靠省略参数隐式换模。固定模型与现有样式不兼容时说明具体冲突，先完成允许独立交付的正文，不擅自换模型或样式。
- 模型与操作同时限定支持范围。V4.1 Flash V2 不支持样式；不能因为名称同属 V4.1 就移植其他变体的输入。
- 自研 `imageToImage` 支持 V3/V4/V4.1，但不含 V4.1 Flash V2；`strength` 为 0–1，越大越偏离原图。该接口的样式、负面和文字布局支持与文生图不同：相关字段仅 V3 可用，V4/V4.1 图生图不能照搬其文生图样式设置。
- 局部重绘、扩图与背景生成 API 的模型兼容另查；V3 文档有这些操作，不可据新版文生图能力推断新版也支持。
- Studio 自然语言编辑官方说明使用集成的外部模型，附图上限按所选模型和档位变化。先识别实际模型，再写“改哪里、改什么、保留什么”；不将伙伴模型示例变成自研 API 承诺。
- 修改与参考角色冲突时，优先解决当前有效要求；不能静默漏图、替换主体或以文字重建冒充实际参考输入。

官方来源：[Styles](https://www.recraft.ai/docs/api-reference/styles)、[V4.1 变体](https://www.recraft.ai/docs/api-reference/models/recraft-v4-1)、[Image to image](https://www.recraft.ai/docs/api-reference/tools/image-to-image)、[V3 操作范围](https://www.recraft.ai/docs/api-reference/models/recraft-v3)、[Studio 指令编辑](https://www.recraft.ai/docs/recraft-studio/image-editing/editing-images-with-natural-language)。

## Recraft：文字、透明与视频边界

- 需要文字嵌入画面时，在正文用引号标记准确原串并说明载体、位置与层级。需精确字体、字距、行距或可编辑标题时，使用 Studio 的手工文字层。Frame 内文字是生成布局引导，会融入生成图，不保留为可编辑文字层；位置和字形仍须检查。
- Studio 的 Font library 可在 Create/Chat 的 `+ → Font` 选择或上传字体，也可用于 Edit image；正文仍给准确字串，短标题、名字和口号较适合。以当前所选模型的可用控件为准，不推导所有模型或 API 均接受字体文件，也不承诺生成文字保留可编辑性。
- API `text_layout` 仅适用于 V3/V3 Vector，逐个文字项配四点相对坐标 bbox。官方限定单词和允许字符集，未列中文；不得未经核验把中文整句写入，也不能套给 V4.1。普通多语言文字生成与此字段的验证范围分开。
- 需要去背景时使用独立 Remove background 操作；其 SVG 输入可返回 SVG。生成、去背景和导出分别核验，不能把纯色背景或透明视觉描述当真实 alpha。
- Studio 的 Video 与 Image、Vector 等并列，是独立生成类型并调用所选视频模型；首尾帧、时长、动作和参考能力按该模型处理。
- 不写“Recraft 一概不支持视频”，也不写“Recraft V4.1 图像 API 能生成视频”。用户要动画时执行动图分流；没有对应工具时完成已授权且可独立交付的部分并说明执行缺口。

官方来源：[文字与 Frame](https://www.recraft.ai/docs/recraft-studio/image-generation/working-with-text-and-prompts/adding-text-to-an-image)、[Font library](https://feedback.recraft.ai/changelog/font-library-bring-any-font-into-your-images)、[Text Layout](https://www.recraft.ai/docs/api-reference/endpoints#text-layout)、[移除背景](https://www.recraft.ai/docs/api-reference/tools/remove-background)、[Studio Video](https://www.recraft.ai/docs/recraft-studio/video-generation/how-to-generate-a-video)。
