# Stability、Stable Diffusion 与本地工作流

核验日期：2026-12-10。先遵守主指令和平台路由；本页只补入口差异。写提示词不代表可运行模型，具体请求与最新版本须复核。

## 识别实际入口

- 区分 Comfy 托管兼容入口、已经明确可用的其他托管入口，以及本地 SDXL、SD1.5 或微调 checkpoint；不要仅凭“Stable Diffusion”选择参数。
- ComfyUI、A1111 是工作流或界面。记录实际模型、文本编码节点和操作；第三方托管站的包装字段不能自动当成 Stability 官方字段。
- 已知入口就沿用；只写自然语言正文时不追加技术问卷。需要权重、蒙版或可执行请求而信息不足时，才澄清决定兼容性的那一项。

官方：[SD3.5 API](https://docs.stability.ai/api-reference/generate/stable-diffusion-35)。

## 托管服务迁移：按日期与路由判断

按 Stability 个人客户公告，Image Services 与 3D API 迁移的官方生效日为 **2026-12-10**。为新请求优先核对 Comfy 兼容清单，不默认推荐旧直连；仅在排查旧项目时按账户收到的通知核实旧端点与宽限期。不据此推断企业合同、本地 SD 权重或 ComfyUI 工作流停用。

接收方是 **Comfy 托管兼容 API**，基础地址 `https://stability.comfy.org`，使用新的 Comfy key 作 Bearer 鉴权；它与本地 ComfyUI 节点不同。仅其支持清单内的路由保留原路径、参数与响应方式，没有自动重定向。不能对全部旧请求只替换域名：Creative Upscale、异步结果轮询、`/v1/user/*`、`/v1/engines/list` 和未列出的 v1 engines 不受支持；SD3 的模型与 `samples` 等条件另核对兼容清单。迁移建议不自动授权换服务、配置账号或提交素材。

官方：[Stability 迁移日期与范围](https://kb.stability.ai/knowledge-base/transitioning-stability-ai-image-3d-api-endpoints-to-comfyui)、[Comfy 接收方与支持清单](https://comfy.org/stability)。Comfy 提到上线后的宽限期，但具体账户日期按客户通知确认；不据此计算统一关闭日。下文原厂文档用于解释参数，实际使用前仍要核对目标路径在 Comfy 兼容清单内，尤其不能泛化到所有旧 SDXL v1 engines。

## 按端点或解析器表达权重

| 入口 | 可采用的写法与边界 |
| --- | --- |
| Core／Ultra | 文档规定 `(word:weight)`，权重范围为 0–1；不可套用本地常见的 1.2。 |
| SD3.5 API | 当前 prompt 字段未声明上述权重语法；先用清楚的自然语言，不从同公司的其他端点推导。 |
| 旧 SDXL v1 API | `text_prompts` 中的 `text` 与 `weight` 分列，负权重承载排除条件；不等于在单个正文里嵌入括号。 |
| ComfyUI 的 CLIPTextEncode | 文档示例 `(词:1.2)` 增强、`(词:0.8)` 减弱；适用范围是该编码路径，不代表所有模型或 API 节点。 |
| A1111 | 自身解析器支持括号强调、方括号减弱、数值权重；这是界面语法，不是底层模型的统一标准。 |

参考文字本身含括号时，核对解析器的转义规则。LoRA、embedding 必须实际存在且兼容模型；写出名字不能代替加载。不要默认注入 BREAK、动态词表或陌生触发词。

官方：[Core](https://docs.stability.ai/api-reference/generate/stable-image-core)、[Ultra](https://docs.stability.ai/api-reference/generate/stable-image-ultra)、[SDXL v1](https://docs.stability.ai/api-reference/sdxl-10/text-to-image)、[Comfy 节点](https://docs.comfy.org/built-in-nodes/ClipTextEncode)、[A1111 项目说明](https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/Features)。

## 组织正文和负面提示

- 先明确主体、动作关系、位置、环境和视觉样式；按模型及 checkpoint 的已知习惯选择句子或标签，不把旧模型标签配方当通则。
- Stability 托管服务的官方语言说明建议英文；在遵从用户输出语言要求的前提下，可提供英文执行正文，同时保持图内中文原串。本地模型按自身语言能力处理，不将这一建议推广到所有 ComfyUI 模型。
- 准确文字单独引用，说明所在物体、位置和阅读顺序；保留原文，不许诺汉字、拼写或指定字体必然正确。严格排版可另用文字层。
- 仅在字段或工作流确实支持时提供 negative prompt。排除项针对实际问题；优先写清目标状态，勿把长负面表当万能修复。
- 海报需要文字时，不默认排除 text；照片修复不默认排除全部纹理。正负要求冲突时先修正正文，别靠增加负面词抵消。

官方：[SD3.5 的 prompt／negative_prompt](https://docs.stability.ai/api-reference/generate/stable-diffusion-35)、[支持的提示语言](https://kb.stability.ai/knowledge-base/supported-prompt-languages)。

## 区分参考用途与强度方向

- SD3.5 图生图需 `mode=image-to-image`、基图和 `strength`。该值 0 对应原图，1 相当于不使用原图；增大表示更大改动。该端点的 `aspect_ratio` 仅用于文生图。
- Ultra 的 `strength` 同样是增大则改动增加；旧 SDXL v1 的 `image_strength` 却是增大则更接近原图。给调整建议时写出参数名、具体入口和作用方向，不笼统说“提高参考强度”。
- Structure 的 `control_strength` 越大，输入结构影响越强，与上述重绘强度方向不同。不要只根据参数名里的 strength 判断方向。
- 分清结构控制、风格引导和风格迁移。Style Transfer 的 `init_image` 是内容基图、`style_image` 是风格图；不要把风格图误作身份或逐像素保留来源。

官方：[SD3.5 图生图](https://docs.stability.ai/api-reference/generate/stable-diffusion-35)、[Ultra](https://docs.stability.ai/api-reference/generate/stable-image-ultra)、[SDXL 图生图](https://docs.stability.ai/api-reference/sdxl-10/image-to-image-with-prompt)、[Structure](https://docs.stability.ai/api-reference/control/structure)、[Style Transfer](https://docs.stability.ai/api-reference/control/style-transfer)。

## 局部编辑与蒙版

- Stability Inpaint 的独立蒙版：黑色不重绘，白色重绘强度最大，灰阶表示中间强度；与 Ideogram 的黑白含义相反。
- 未传独立 mask 时，可从输入图 alpha 得到蒙版：透明区域重绘，不透明区域保留；同时传入时以独立 mask 为准。
- 提交前对齐基图、蒙版及定位。接口会缩放尺寸不符的蒙版，但不能因此承诺定位像素精确；边缘扩展与模糊也会改变影响范围。
- 写清目标区域的新内容及保留目标；要求区域外逐像素相同时，需检查实际工作流和成品，不能仅以“保留其余不变”保证。

官方：[Inpaint](https://docs.stability.ai/api-reference/edit/inpaint)。

## 设置、扩写与反馈

- 将模型、画幅、seed、格式和可用质量控制放在真实字段；提示中的“8K”不会设置输出像素。不要把本地 sampler／steps 填进未声明这些字段的托管 API。
- CFG 的适用值取决于模型、蒸馏版本与采样流程；不统一推荐一个区间。检查负面条件是否接入，不能只因有负面文本就认定它起效。
- API 的 seed 省略或为 0 表示随机；复现时同时保留模型、素材、正文和设置。相同 seed 不是跨版本复现或人物一致性保证。
- 扩写由具体界面或流程决定；没有开关就不编造。修改后只判断可见结果，保留满意部分；不以反复堆词替代局部编辑或结构控制。

官方：[Core 参数](https://docs.stability.ai/api-reference/generate/stable-image-core)、[SD3.5 参数](https://docs.stability.ai/api-reference/generate/stable-diffusion-35)。

## 文件和动图边界

- 上述图像 API 输出为光栅格式；“矢量风格”不等于 SVG，透明外观也不等于实际 alpha。硬性文件要求需核验输出。
- 本页是图片适配；可播放结果另核对视频工具，不把静态帧表称为动图。旧托管视频端点仅在 [旧项目迁移](platform-legacy-migration.md) 中查阅。

官方：[图像格式](https://docs.stability.ai/api-reference/generate/stable-image-core)。

## 官方文档未决项

SD3.5 页正文已介绍 Flash，当前同页 `model` 可选枚举却未列 Flash。将此标为文档未对齐；需要实际请求时复核当前 schema 或正式更新，不把描述推导为已验证可用的模型字段。

遇到旧 API、界面提示与端点说明冲突，保留争议项及来源，只交付已证实部分。价格和整套默认参数不固化在本页。

官方：[SD3.5 正文与 model 枚举](https://docs.stability.ai/api-reference/generate/stable-diffusion-35)。
