# Nano Banana 3 与 FLUX 3.1 Image

专项核验：2026-12-10。先区分网页/App、厂商 API、第三方封装。产品界面能选到模型，不等于开放全部 API 能力；未核实的入口只交可用的自然语言正文和明确的限制。

## Nano Banana 3

- 模型 ID 为 `gemini-nano-banana-3`。官方模型卡列出文字、图片、视频输入，输出为图片或文字，不生成视频。输出档位为 1K、2K、4K、8K，没有 0.5K；更高像素数不证明细节更好。多参考按当前指南组织，最多 14 张；高保真参考按对象（最多 10 张）和人物（最多 4 张）安排，不把这两组数字解释为额外配额。把基图、对象、人物、视觉定位标注逐一编号并说明职责。
- 常规编辑说清目标和保留项，有正确的基图才继续；使用历史交互时先确认那一轮与当前需求匹配。圈画截图只用于指认，不等于硬遮罩。Web/Image Search 必须实际启用，正文写“联网”不会开启工具。
- **透明素材**：Interactions `response_format` 用 `type: "image"`、`background: "transparent"`，可显式指定 `mime_type: "image/png"`，不要组合 JPEG（该组合会被拒绝）；Developer API 的 generateContent 用对应 `imageConfig.background`，不混用结构。验收检测实际 alpha 与边缘，区分棋盘格视觉和透明数据；编辑时同时检查原轮廓及非目标边缘。
- **硬遮罩**：Interactions v1beta 输入中分别给基图与遮罩添加 `image_metadata` 注释，`reference_type` 分别为 `base_image`、`mask`。Developer API generateContent 按其 Part 元数据及 `BASE_IMAGE` / `MASK` 枚举核对，不直接复用 Interactions JSON，也不假定 Vertex 或 Gemini App 有同一控件。遮罩为无损二值 PNG，与基图按 EXIF 正向后的宽高一致；按官方判定亮度大于 127 的像素可改，不大于 127 的像素保留；交付二值遮罩用纯白 255 和纯黑 0，不用半透明或羽化表示范围，且至少有一个白像素。按官方指南检查基图 512×512 至 2K patch 预算及最长边比例 8:1；不要把生成可用的 8K 档套到遮罩输入上。
- **拆层与 SVG**：图层拆解是将场景拆成 3–6 张全画布栅格图层，可按目标描述图层和顺序，分别取回并复合检查，不称作 PSD 或纯矢量。Interactions 的 `generation_config.image_config.task: "svg_layering"` 返回 SVG 和 PNG 预览；generateContent 的对应枚举为 `SVG_LAYERING`。Interactions 的 SVG 模式不链接上轮历史，也不并用搜索等工具。正文写明可编辑文字和图层角色；检查实际 SVG 的元素、内嵌图片和打开效果，不因后缀就把它当纯路径 Logo。单独的物体分割/透明提取与可编辑遮罩也不是同一任务。
- **放大**：需要放大已有图才按所用接口选 `upscale` / `UPSCALE`，输出 2K、4K 或 8K；先核该档位和参考限制，比较细节，不把插值或重绘说成恢复原本不存在的细节。

官方依据：[模型卡](https://aistudio.google.com/docs/models/gemini-nano-banana-3) · [透明输出](https://aistudio.google.com/docs/image-generation#generate-transparent-asset) · [硬遮罩](https://aistudio.google.com/docs/image-generation#hard-mask-editing) · [SVG](https://aistudio.google.com/docs/image-generation#svg-layering) · [发布和入口](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)。

## FLUX 3.1 Image

- BFL Image Studio 与原厂 API 分开；原厂走 `POST /v1/flux-3.1-image`，不是 FLUX 3.1 Video 或旧 FLUX 3 Image。默认 `mode: "quality"`，可选 `fast`；`output_format` 默认 `jpeg`，验收像素选 `png`，不推断输出有 alpha。
- `images` 用 URL 或 Base64，最多 10 张，每张最多 20 MB。局部编辑以 `images[0]` 为基图，首选独立 `mask` 字段（URL 或 Base64，画幅与基图一致；白色可改、黑色保留），此时 `images` 最多 9 张，遮罩占第 10 个输入名额。用与基图同尺寸的二值 PNG 是便于严验的准备建议，不把 Google 的输入项目限额和同尺寸服务规则搬进 BFL。
- `aspect_ratio: "match_first_image"` 匹配比例；`resolution: "match_first_image"` 匹配像素量，不相当于承诺逐像素同尺寸，也不使用旧版 `match_input`。硬性宽高时在允许范围内成对提供 `width`、`height`，覆盖上述两项；仍读取实际输出尺寸。尺寸改变的任务和原像素严格保持不可混称。
- 布局控制与像素遮罩分开。3.1 按端点用顶层 `bounding_boxes`（最多 32 个）及以左上角为原点、0–1 归一化的 `[y_min, x_min, y_max, x_max]`。布局用 `bbox`；编辑用 `from` 与 `src_bbox` / `tgt_bbox`，不把 `bbox` 混进编辑行；`ref_image_0` 是第一张输入图，新增对象用 `from: "target"`，不照搬旧版的空来源写法。坐标顺序和新对象规则依据端点页的 OpenAPI 子结构。对简单换色不附框表。
- 只写提示词就交正文、基图/遮罩与需要的设置，不执行上传。授权实际生成时按异步回执查询，确认 `Ready` 后获取 `result.sample`；提交成功或仍在轮询不是已生成。

官方依据：[发布与入口](https://bfl.ai/blog/flux-3-1) · [FLUX 3.1 Image 端点](https://docs.bfl.ai/api-reference/utility/generate-an-image-with-flux-3-1) · [异步结果](https://docs.bfl.ai/api-reference/utility/get-result)。

## 共同用例：只换围巾颜色

**可复制正文：** 只把遮罩内的围巾布料改为暗红色，保留原有折痕、织纹和光照。柴犬的耳朵、脸、毛发、爪子、姿态及背景保持原样；不增加配饰。

- 先确认是写提示词还是实际编辑。仅写词时，已知模型和任务就直接交正文并列必要设置，缺素材写作待补项，不为提示词提前索取上传；只有正文时不称作硬遮罩已配置。收到合适的素材后，将准确基图和明确的允许区域分别绑定到对应端点；没有遮罩或入口不支持时，交待补素材与可行的普通编辑 / 后期合成路线，不静默降级成整图重画或实际换平台。
- 严格保留：固定基准文件、统一方向和色彩解释，检查输出实际尺寸；尺寸不同则不做原位逐像素通过判定。无损输出对照约定边界外解码 RGBA 四通道，统计差异像素，阈值为零时任何差异都不通过；同时验收区域内目标、边缘接缝及透明度。若模型回传越界且允许后期合成，边界外直接取原像素，柔和过渡只发生在编辑区域内，导出后重新检查，区分是模型输出还是后期修复通过。
- 对照两平台时固定基图、遮罩、意图和展示条件，记录端点、输出实际尺寸和格式。功能文档、结构检查、生成验收分开；未实际运行时只报告方案。

### 严格验收的最短流程

1. 先确认用户是否真的要求区域外逐像素不变。正常局部修图不强加这个门槛；有硬要求才走遮罩、同尺寸无损输出、验证三个步骤。
2. 只给了一张圈画图时，先区分是否还有未标注原图。能为当前工作准备真实二值遮罩就使用；边界不明确才集中询问。用户要实际编辑时，缺可用基图或必需素材不要先整图生成。
3. 文件验收可对已有本地文件运行只读检查：`python scripts/check_mask_preservation.py 原图 成品.png 遮罩.png`（需要 Pillow）。不改文件，也不连接平台。返回 0 表示解码后区域外 RGBA 像素未变且区内有变化，1 表示区外有变或区内完全没变，2 表示无法比较。核验原图与输出的色彩管理条件；脚本不能代替外观、接缝、文字及颜色观感检查。
4. 分别报告「设置了哪种控制」「区域外变化像素数（若已测）」「区域内是否达到了改动目标」。只有文档或提示词时不要填写像素结果；后期合成通过时注明，不冒充模型原始输出通过。
