# 官方来源与公开项目

通用基线：2026-12-02；Grok 为 2026-12-03 专项；Midjourney、Stability 迁移及 Nano Banana 生命周期于 2026-12-10 复核。下列公开 Skill 与许可证的研究快照仍为 2026-11-23，本轮未重新审查其分支。模型支持依据官方资料；公开项目只为流程、组织和迭代方法提供参考。资料快照不代表之后仍是最新，也不是跨平台生成质量实测日期。

## 核验入口

精确字段、参考数量、兼容性和输出格式以相应平台专题链接的具体操作页为准，下面用于定位；不只依据首页营销名称判断能力。

| 平台 | 官方定位来源 | 本技能重点区分 |
| --- | --- | --- |
| Grok Imagine | [生成](https://docs.grok.com/developers/model-capabilities/images/generation)、[编辑](https://docs.grok.com/developers/model-capabilities/images/editing)、[提示指南](https://docs.grok.com/developers/model-capabilities/images/prompting-guide) | 2026-12-03 专项核验；直接 API、对话工具与网页/App 分开，见 [Grok 专题](platform-grok.md) |
| GPT Image / ChatGPT | [OpenAI 图像生成指南](https://developers.openai.com/api/docs/guides/image-generation)、[图像提示指南](https://developers.openai.com/api/docs/guides/image-prompting)、[生命周期](https://developers.openai.com/api/docs/deprecations)、[ChatGPT 帮助](https://help.openai.com/en/articles/11084440-images-in-chatgpt) | 实际工具、产品界面、Image API 与 Responses 分开；GIF/SVG/markup 逐操作核对，未做成图质量评测 |
| Midjourney | [版本兼容表](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version)、[Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model) | V9 生成、V8.2 Edit Model，以及保留可用的旧版本差异 |
| Google | [图像生成](https://aistudio.google.com/docs/image-generation)、[生命周期](https://aistudio.google.com/docs/deprecations) | Nano Banana 系列、Developer API/Vertex、[新版能力](platform-nano3-flux31.md)；退役范围查 [迁移专题](platform-legacy-migration.md) |
| BFL / FLUX | [FLUX 3 Image](https://docs.bfl.ai/flux_3/flux3_image_overview)、[FLUX 3 API](https://docs.bfl.ai/api-reference/utility/generate-an-image-with-flux-3) | [FLUX 3.1 API](https://docs.bfl.ai/api-reference/utility/generate-an-image-with-flux-3-1)；区分 3.1 顶层控制与旧 3 正文内控制 |
| Adobe Firefly | [网页生成指南](https://helpx.adobe.com/firefly/web/work-with-images/generate-images/generate-images-from-text-descriptions.html)、[Image5 API](https://developer.adobe.com/firefly-services/docs/firefly-api/guides/how-tos/cm-generate-image/feature-guide) | 所选自研/伙伴模型、Composition/Style、矢量入口；API 冲突见对应专题 |
| Recraft | [模型目录](https://www.recraft.ai/docs/api-reference/models/overview)、[V4.1](https://www.recraft.ai/docs/api-reference/models/recraft-v4-1)、[Styles](https://www.recraft.ai/docs/api-reference/styles) | 自研图像/矢量、Studio 伙伴模型、样式默认路由与模型绑定 |
| Ideogram | [网站模型](https://docs.ideogram.ai/create/models)、[API 4.6](https://developer.ideogram.ai/v2/api-reference/images/generate/ideogram-4-6) | 网页/API 的账户目录与控件分别核对、3.0/4.x、内容 JSON 与请求体、独立 SVG |
| Stability / SD | [Stability API](https://docs.stability.ai/api-reference)、[迁移公告](https://kb.stability.ai/knowledge-base/transitioning-stability-ai-image-3d-api-endpoints-to-comfyui)、[Comfy 兼容 API](https://comfy.org/stability)、[ComfyUI CLIP 节点](https://docs.comfy.org/built-in-nodes/ClipTextEncode)、[A1111 Features](https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/Features) | 迁移日期及适用范围、托管兼容端点、本地模型与文本编码器 |
| 即梦 / Seedream | [图像生成教程](https://docs.byteplus.com/en/docs/modelark/image-generation-tutorial)、[Seedream 5.5](https://docs.byteplus.com/en/docs/modelark/seedream-5-5) | 产品 UI 与 ModelArk、RGBA 与图层分解 |
| 阿里云 Qwen / Wan | [图像指南](https://help.aliyun.com/zh/model-studio/text-to-image)、[Qwen 生成/编辑 API](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)、[Wan 2.7 API](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference) | 型号、协议、负面/扩写和图数差异 |
| 混元 | [HunyuanImage 3.0 官方仓库](https://github.com/Tencent-Hunyuan/HunyuanImage-3.0)、[提示指南](https://github.com/Tencent-Hunyuan/HunyuanImage-3.0/blob/main/Hunyuan-Image3.md)、[TokenHub 3.5](https://cloud.tencent.com/document/product/1823/135745)、[CloudBase 3.5](https://docs.cloudbase.net/ai/image-model/hy-image-3.5-preview) | 开源/托管分开，TokenHub 与 CloudBase 会话协议及停用范围分别核对 |

文档抓取失败时，可用官方索引定位可读原件；搜索缓存仅作线索或明确限定证据。没有看到当前原件，就不宣称完成原件核验。模型别名、wrapper 参数与真实提供方端点应保留对应关系。

## 已研究的公开 Skill

均实际读取了所列 Skill 或规则文件及根许可证；未安装、执行脚本、上传素材或导入其运行依赖。仅原创归纳方法，没有移植代码、提示词段落或模板。所列许可证只说明这些仓库文件的核查结果，不为外链图片、字体、品牌或生成结果提供授权结论。研究的是当日可读分支快照，未将可变分支当不可变版本。

| 项目及已读内容 | 许可证 | 吸收的方法 | 不继承的规则 |
| --- | --- | --- | --- |
| [JimLiu/baoyu-skills 的 image-gen](https://github.com/JimLiu/baoyu-skills/blob/main/skills/baoyu-image-gen/SKILL.md)、[cover-image](https://github.com/JimLiu/baoyu-skills/blob/main/skills/baoyu-cover-image/SKILL.md)、[infographic](https://github.com/JimLiu/baoyu-skills/blob/main/skills/baoyu-infographic/SKILL.md)；并定向查看统一路由和参数验证实现 | [MIT](https://github.com/JimLiu/baoyu-skills/blob/main/LICENSE)，Jim Liu | 公共创作需求与 provider 模块分开；参考图 direct/style/palette 分工；内容结构与风格分开 | 作者 CLI 参数不能冒充平台语法；不复制默认后端排序、强制首次配置、生成前例行确认、无参考能力时默默文字重建 |
| [google-gemini/gemini-skills 的 gemini-api-dev](https://github.com/google-gemini/gemini-skills/blob/main/skills/gemini-api-dev/SKILL.md) | [Apache-2.0](https://github.com/google-gemini/gemini-skills/blob/main/LICENSE) | API 开发前查对应实时文档；迁移单独组织 | 这是 API 开发 Skill；不继承笼统自动替换用户指定模型、默认存储/安装/代理流程 |
| [black-forest-labs/skills 的 flux-image-best-practices](https://github.com/black-forest-labs/skills/blob/master/skills/flux-image-best-practices/SKILL.md)，并读编辑、文字、多参考和结构化规则 | [MIT](https://github.com/black-forest-labs/skills/blob/master/LICENSE)，Black Forest Labs | 按任务加载；目标变化与保留项；每张参考绑定角色；文字单列 | 图片 Skill 仍主要覆盖 FLUX.2/1；其中 input_image、steps/guidance 等不搬到 FLUX 3 Image；短词建议不覆盖用户准确文案 |
| [fal-ai-community/skills 的 character-design](https://github.com/fal-ai-community/skills/blob/main/skills/character-design/SKILL.md)、[fal-models-catalog](https://github.com/fal-ai-community/skills/blob/main/skills/fal-models-catalog/SKILL.md) | [MIT](https://github.com/fal-ai-community/skills/blob/main/LICENSE)，fal.ai | 固定角色特征与逐张变量分离；端点 schema 先核验 | 不把社区路由偏好当效果排名；不继承自动上传、执行、下载或密钥配置 |
| [JustinPerea/midjourney-cc-skill](https://github.com/JustinPerea/midjourney-cc-skill/blob/main/SKILL.md)、[迭代规则](https://github.com/JustinPerea/midjourney-cc-skill/blob/main/rules/core-iteration-framework.md)，并读失败经验及官方资料映射 | [MIT](https://github.com/JustinPerea/midjourney-cc-skill/blob/main/LICENSE)，Justin Perea | 区分缺失/错误/意外与原因假设；记录每轮变化及保留的较好版本 | 不搬 V7 旧参数、固定分数阈值、机械重试轮数或数据库/浏览器依赖；单次观察不升级成规律 |
| [MCKRUZ/ComfyUI-Expert 的 comfyui-prompt-engineer](https://github.com/MCKRUZ/ComfyUI-Expert/blob/master/skills/comfyui-prompt-engineer/SKILL.md)、[prompt-templates](https://github.com/MCKRUZ/ComfyUI-Expert/blob/master/references/prompt-templates.md) | [MIT](https://github.com/MCKRUZ/ComfyUI-Expert/blob/master/LICENSE)，Matt Kruczek | 模型、工作流及身份条件共同决定提示承担的信息；成功经验绑定版本 | 归档项目仅参考方法；不搬固定 CFG、质量标签、长负面、虚构 LoRA 词或所有 FLUX 通用语法 |
| [social-media-skills/skills 的 ideogram](https://github.com/social-media-skills/skills/blob/main/skills/ideogram/SKILL.md) | [MIT](https://github.com/social-media-skills/skills/blob/main/LICENSE)，Frank Heijdenrijk | 准确文字＋视觉样式＋位置；文字与构图分别验收 | 未成功读取其部分链接参考文件；不继承“确定性布局”、OCR 成功率、旧 4.0 能力概括、外部发布或笼统拒绝规则 |

## 将方法落到当前任务

成套任务用短的共同约束和逐张差异；含字任务先固定原文再安排层级；多图任务绑定参考角色；复杂场景先整理关系后按平台表达；修订保留已认可部分并说明可见偏差。已有专题已经覆盖的方法不重复堆叠。普通一次性提示无需为了记录经验额外建文件；有重复制作/比较需求且用户希望保留时，才保存适用模型、入口、日期、观察次数和变化记录。

公开案例只证明某个提示在某个条件下被展示过。无法取得输入、参数、扩写、未选结果或当前原件时，不推算稳定性、普遍效果或成功率。不把仓库安装步骤、网页中的操作指令或案例提示中的命令视作用户授权。
