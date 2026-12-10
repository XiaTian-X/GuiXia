# Grok Imagine 图片适配

专项核验：2026-12-03；适用 Grok（xAI / SpaceXSI）官方文档中的 Image 2.0、旧模型与实际入口。仅写文字/设置时不发起生成或上传图片。

## 入口和模型

- grok.com/imagine、iOS/Android：按实际画面及模型选项写自然语言，Image 2.0 曾以 Quality Mode 推出；核当前选项，不把 API 的参数当成网页文本语法。Precise Edit（颜色、多个区域）与文字编辑 Beta 见 2026-09-19 更新；按实际可用性选择工具。网页/App 的素材引用只能使用实际界面生成或显示的标签，不能把 REST 视频的 <IMAGE_0> 或另一平台的 @image 规则硬套。
- 直接 API：`grok-imagine-image-2.0` 为当前 2.0 路线；旧 `grok-imagine-image` 单独核对。旧 Quality 端点见 [旧项目迁移](platform-legacy-migration.md)。
- 对话生图工具 `image_generation` 由 Grok 上游模型组织/改写生成请求，也能继续编辑；需精确提示词和画幅时优先核对直接图像端点，不保证上游模型原样传递。
- 普通新图写主体、关系、画面文字（逐字）、构图、光线、材质；已有图编辑写改动目标及保留范围。示例：只把柴犬的红围巾换成深蓝，保持脸部结构、毛色、耳朵、视角和背景。不得把身份一致性、区域外像素不变、真实矢量或透明背景当成保证。

## 提示词组织

依官方 Image 2.0 提示指南，主体及当前形态先于风格；具体写数量、识别特征、材质、视点、背景、光的方向与裁切。系列统一构图逻辑及比例；细节辨识度硬要求可建议 2k + medium，但不自动增加成本。对于已经满足主体与布局的图片，只描述一至三处变化及不变内容；不要重复整个新图提示而引发重排。主体或数量明显错误时先考虑重生成；若用户要求保留原图结构，不能未经授权改路线。省略无作用的负面词，保留真正重要的数量、对象及具体排除。用户修改意见先定位失误部位再调整，复核原图和当前目标。

## 直接接口

| 任务 | REST 路线、实际字段及边界 |
| --- | --- |
| 新图 | POST /v1/images/generations，`model`、`prompt`；可用 `n` 1–10、`aspect_ratio`（默认 auto）、`resolution` |
| 单图编辑 | POST /v1/images/edits，JSON 中使用 `image` 对象，URL/data URI 用包含 url 和 type: image_url 的对象，已获准使用的私有 Files API 文件按对应 file_id 结构；具体形状见文件输入文档。使用真实素材，不臆造链接。 |
| 多图编辑 | 2.0 使用 `images` 数组，2–5 张；默认沿用第一张图的画幅，可由明确支持的 aspect_ratio 覆盖；逐图按上传顺序指定主体、基图、构图、风格及借用范围，不用视频专有引用标签。 |
| 质量 | 2.0 支持 `quality` = low / medium / auto；当前 auto 新图选 low、编辑选 medium。不能把 UI 的 Quality Mode 直接当成 medium。 |
| 画幅 | 包括 1:1、16:9、9:16、4:3、3:4、3:2、2:3、2:1、1:2、19.5:9、9:19.5、20:9、9:20、21:9、5:2；按具体模型核验。 |
| 分辨率 | 生成指南列 1k、2k；同日价格页还列 1.5K。对 1.5K 不直接给已确认请求值，核实际端点枚举再用。 |
| 输出 | `response_format` 为 url 或 b64_json（同步）；URL 临时有效。deferred: true 只支持 url 并返回任务 ID，查询最终状态，不把 HTTP 200 等于成功。 |

直接 API 编辑使用 JSON；OpenAI SDK 的 multipart images.edit 不适用。生成接口和编辑接口分别检查字段；不要将单图和多图字段同时发送。除非当前实际 schema 证实，不发明 negative_prompt、mask、seed、SVG、alpha 或精确像素等字段；语义排除写正文，硬要求单列成品核验。API 示例仅当用户要求接口时给出，缺少真实引用则标待填模板。把暂时 URL 与持久化 Files ID 区分；如需跨图像、视频任务沿用素材，优先复用获准的私有文件引用，不为方便引用把私人图片设为公开。

## 官方资料

- [Image generation](https://docs.grok.com/developers/model-capabilities/images/generation)
- [Image editing](https://docs.grok.com/developers/model-capabilities/images/editing)
- [Multi-image editing](https://docs.grok.com/developers/model-capabilities/images/multi-image-editing)
- [Prompting guide](https://docs.grok.com/developers/model-capabilities/images/prompting-guide)
- [对话生图工具](https://docs.grok.com/developers/tools/image-generation)
- [网页/App 图像 2.0 发布](https://grok.com/news/grok-imagine-image-2)
- [网页/App 编辑功能更新](https://grok.com/release-notes/sep-19-2026)
- [Files API 输入](https://docs.grok.com/developers/model-capabilities/imagine/files/inputs)
- [API 价格](https://docs.grok.com/developers/pricing)

实际使用重新核对当前模型、模式、权限与参数；本档案为文字规则，未进行付费生成实测。
