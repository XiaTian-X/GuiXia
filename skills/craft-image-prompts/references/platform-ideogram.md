# Ideogram：文字、布局与参考编辑

核验日期：2026-12-02。先遵守主指令和平台路由；按模型、入口与操作使用本页。

## 区分网页与 API

- 当前官方网页模型页与 v2 API 均列出 Ideogram 4.6；实际可选目录仍取决于账户和工作区，不因 API 已开放就推定某账户具有相同控件。
- 网页 4.6／4.5 接受内容参考和编辑；4.0 不接受普通内容参考；3.0 具有独立风格参考、负面提示和色板设置。伙伴模型按实际模型适配。
- 固定模型时不以 Auto 代替；Auto 会自动选模。

官方：[网页模型](https://docs.ideogram.ai/create/models)、[v2 API 4.6](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-4-6)。

## 正文与准确文字

- 用自然句描述主体关系、场景和视觉风格，把核心内容放前面。不附 `--ar`、`--style`、`::1` 或 SD 权重语法；它们不是 Ideogram 的隐藏指令。
- 将准确文案放在引号内并较早出现，说明位置、大小层级、字形和阅读顺序。多个文字块分别描述，不擅自缩写或翻译用户原文。
- 官方说明英语文字较可靠，非拉丁文字仍可能错误；这不构成改写用户中文的授权。生成后逐字核对，不承诺文字零误差。
- 指定字体、可编辑正文或严格排版时，考虑 Studio 文字层；长正文宜后期排版。错字优先局部修正，保留满意画面。

官方：[提示基础](https://docs.ideogram.ai/prompting/prompting)、[图中文字](https://docs.ideogram.ai/prompting/text-in-images)。

## 复杂布局才转为内容 JSON

普通任务用自然语言；分区文字与复用布局需要结构化控制时，仅在已确认支持内容 JSON 的版本中转换。下文适用于网页 4.0／4.5／4.6 及已核实的 4.6 API；指定网页 3.0 时继续使用自然语言及该型号的独立控件，不为使用 JSON 自动换模。其他版本先核对目标入口。

- 使用 `high_level_description` 概括整图；`style_description` 可选；`compositional_deconstruction` 包含必需的 `background` 和 `elements`。
- 元素类型为 `obj` 或 `text`；文字元素的 `text` 放准确字串，`desc` 描述外观。重要元素优先，避免超长提示末尾被截断。
- `bbox` 顺序是 `[y_min, x_min, y_max, x_max]`，取值 0–1000，左上为原点。例如 `[100,50,300,950]` 指高度 10%–30%、宽度 5%–95%。不是像素，也不是 x 坐标在前。
- 坐标与色板指导生成，不能锁定每个像素或保证重复布局；预留文字空间并检查重叠，精确位置使用编辑图层。

这是图像内容，不是完整 API payload。网页将其粘入 Prompt 框；API 将内容放入当前 schema 的 `prompt` 字段。画幅、尺寸、质量、seed 仍独立设置。

官方：[JSON 格式与边界](https://docs.ideogram.ai/prompting/json-prompting)。

## 理解 Magic Prompt 的处理

- 4.6 API 的 `auto/on` 会改写扩充自然语言；`off` 保留措辞但仍转成结构化提示，不能解释为完全不处理。
- 合法内容 JSON 通常跳过 Magic Prompt，除非明确设为 `on`；格式无效可能被当普通文本。检查扩写有无越权新增。
- 带源图时，各模式都会把编辑指令转换为结构化编辑提示。网页 4.6／4.5 附参考图后隐藏开关，不要假称已关闭不可见控件。

官方：[Magic 与 JSON](https://docs.ideogram.ai/prompting/json-prompting)、[4.6 处理规则](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-4-6)。

## 分开处理 3.0 的负面与风格参考

- 3.0 的 `negative_prompt` 是独立字段，正向 prompt 优先；只保留本任务需要的排除项。不能把此字段移植到未声明它的 4.5／4.6 生成接口。
- `style_reference_images` 借用风格，不是普通内容编辑输入。网页 3.0 使用 Auto／General 风格；风格预设与风格参考不同时使用。
- 风格参考主导外观时，可关闭扩写、少写冲突风格词；保留用户必要要求，不把“短提示”设为固定字数。
- 内容参考则绑定每图角色：主图、人物／商品、服装、构图或配色。用入口实际支持的引用方式，不以编造文件名代替素材绑定。
- 3.0 的 Character、Remix/Inpaint 与普通 Generate 分别核验；不能因某个普通面板没有内容参考，就认定 3.0 不支持任何角色或图像输入。

官方：[3.0 API](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-3)、[风格参考](https://docs.ideogram.ai/create/style-reference)、[3.0 Character](https://developer.ideogram.ai/api-reference/images/generate/ideogram-3-character)。

## 4.6 参考编辑与蒙版

- 生成端点的 `images` 最多 5 张；第一张是被编辑的基图，其余为参考。上传后正文按“改哪里、改什么、保留什么”组织，不误把基图放到后面。
- `mask` 与第一张图同宽高，黑色表示编辑、白色表示保留；须同时有黑白区域，灰值归到最近的黑或白。这与 Stability Inpaint 相反。
- 带 mask 时最多再附 3 张其他参考，输出使用第一张原图尺寸，不能同时设置 `size`。逐项检查此组合，别照搬无蒙版请求。
- 局部修改也要检查结果；若要求未编辑区域逐像素相同，先核对具体生成／Precise Edit 端点及成品证据，不能凭语义保证。

官方：[4.6 的 images／mask／size](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-4-6)。

## 画幅、质量、透明与复现

- 网页 4.6 支持最多 5 张参考、2K／4K、预设比例及自定义尺寸；有参考时可沿源图尺寸。Quality 为 Very low／Low／Medium／High，其中 Very low 最高 2K。网页 4.5 的普通比例／分辨率仍为 1K／2K，带参考时用 Size；不要把 4.6 档位复制给旧版。
- API 4.6 使用 `size`，精确宽高受倍数、总像素和质量限制；4.6 的 `quality` 与 3.0 的 `rendering_speed` 枚举分开。降低质量可探索，但切换质量后需重查文字与布局。
- 网页 4.6／4.5 的 Background 和 4.6 API 的 `background=transparent` 可请求 alpha；最终检查文件透明通道。相同 seed 只辅助比较，不保证身份或跨版本复现。

官方：[网页设置](https://docs.ideogram.ai/create/image-settings)、[4.6 参数](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-4-6)。

## SVG、视频与未决事项

- 网页 Logo 的 PNG 是光栅图；“flat vector”只描述外观。真实 SVG 使用独立 Generate SVG 或 Image to SVG 入口，核验矢量结构与输出。
- Video app 承载独立视频模型；网页有视频入口不代表 Ideogram 图像模型直接输出动画。先确认具体模型、首尾帧／参考模式及播放要求。
- SVG 官方页的 cURL 示例为 JSON，而 Request 段写 multipart；将请求封装记为待复核，不能拼成已验证调用。只写视觉提示不受此项阻断。

官方：[Logo 文件边界](https://docs.ideogram.ai/create/logos)、[SVG API](https://developer.ideogram.ai/v2/api-reference/vectors/generate-svg)、[视频入口](https://docs.ideogram.ai/create/video)。
