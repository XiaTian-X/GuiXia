# Midjourney 提示词适配

核验日期：2026-12-10。先执行主指令与平台路由；仅在涉及本平台时读取本文件。以下是提示与操作规则，不代表本会话具备 Midjourney 调用权限。具体版本、当前界面或参数兼容与本文不符时，复核对应官方页。

## 依版本区分生成与编辑

- 沿用用户已选的版本和网页/Discord 入口。只写通用画面正文时不强制追问版本；参考机制或专用参数会改变方案时再澄清。
- 官方默认生成版本于 2026-12-09 切换为 V9；账户可自定义默认版本，已选版本不静默改动。编辑 V9 图片走 V8.2 Edit Model，编辑结果由 V8.2 模型生成；按实际界面区分 V9 的 Edit 操作与旧版 Editor 界面，不假定控件位置相同。
- 普通文生图描述目标画面。Edit Model 可直接写“改哪里、改成什么、保留什么”，不要用普通生成的写法限制去禁止编辑指令。

| 已确认路线 | 采用的规则 |
| --- | --- |
| V9 生成／编辑 | 生成按 V9；Edit、Pan、Zoom Out 走 V8.2 Edit Model。不得把 V9 生成设置自动带入编辑。 |
| V8.1 / V8.2 | Edit Model 可编辑、组合最多四张参考图，支持在 Editor 中局部重绘和扩图；Discord 使用 `--edit`。 |
| V7 | 人物、物体等的 Omni Reference 使用 `--oref`，仅一张图；此语法不适用于 V8.1、V8.2 或 V9。 |
| 旧版本示例迁移 | 按所选版本重新核对 Character/Omni/Edit Reference、权重和编辑功能，不能只替换 `--v` 数字。 |

- Edit Model 会尝试沿用第一张图的比例；目标比例不同时明确设置 `--ar`，不要假定账户默认比例会覆盖它。
- 当前 Edit Model 不兼容 `--tile`，其结果也不兼容 Remix；不要把普通版本能力表当作每种操作的兼容表。
- 多角色合成先明确图号与身份、服饰、物件的对应。模型建议合并参考不等于授权制作拼板；需要改造用户素材或超过输入上限时按主流程处理。

官方来源：[Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version)、[Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)、[Omni Reference](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference)。

## 组织正文与专用参数

- 普通生成以清楚、紧凑的视觉描述为主：主体和数量、关系与动作、环境、媒介、构图，再补影响结果的光线、颜色和情绪。不为凑长度堆叠质量词，也不删掉用户必须保留的复杂关系。
- 直接描述希望出现的画面，少用“请帮我画”“展示一张”等空泛命令。用户要修改已有图且选中了 Edit Model 时，使用明确的变更指令。
- 把参数放在正文末尾；正文与 `--` 之间留空格，不把正文继续写在参数后，不把句末逗号或句号粘到参数值上。`--no` 的对象列表允许逗号，按它的专门规则处理。
- 比例、版本、风格强度等仅在有需求时设置。不把其他平台的 JSON、负面栏标签、LoRA 或括号权重机械粘进正文。
- 当前版本表中，普通 `文本::权重` 多提示机制不适用于 V7、V8.1/8.2 或 V9；`--q` 不适用于 V8.1/8.2 或 V9。旧模板里的这些字段必须检查后删除或改写。
- V9 可用 `--thinking`；如确需单方向平铺才用 `--tile x` 或 `--tile y`，双向用 `--tile`，都不带入 Edit Model。需要 4K 时用 V9 的 4K 放大操作而非正文写“4K”；不把旧的 Subtle/Creative 放大当现行 V9 控件。
- Style Reference 的独立权重有自己的规则；不要把“不支持普通多提示”误写成“所有包含双冒号的参考语法均无效”。确需该语法时查 Style Reference 的当前说明。
- 需要减少默认审美干预时可考虑 `--raw`，但不承诺完全服从、像素不变或身份锁定。选项与实际传入分开表述：写在建议里不能称为已设置。

官方来源：[Prompt Basics](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics)、[Parameter List](https://docs.midjourney.com/hc/en-us/articles/32859204029709-Parameter-List)、[Version](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version)、[Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)。

## 分配参考图角色

| 参考机制 | 用途与正文 | 入口与边界 |
| --- | --- | --- |
| Image Prompt | 借用内容、构图、色彩等；正文描述希望得到的完整画面。 | Discord 把图片 URL 放在正文前；网页选 Image Prompt 槽位。它提供启发，不是精准编辑；`--iw` 范围随版本核对。 |
| Style Reference | 借用媒介、纹理、配色、光线等外观；正文以目标内容为主，避免冲突风格词。 | 网页选 Style Reference；Discord 使用尾部 `--sref`。它不负责复制人物或物体身份，`--sw` 调节风格影响。 |
| Omni Reference | V7 中引用人物、物体、车辆或生物形态。 | 一张图与清楚的场景正文共同使用；局部细节和标志仍可能变化。`--ow` 不迁移为 V8 或 V9 的通用字段。 |
| Edit Model Reference | V8.1/8.2 或从 V9 图像进入 V8.2 编辑，改变已有图、组合元素或引用多个主体。 | 网页 Attach to prompt / Quick Edit / Editor；Discord 尾部 `--edit` 后接参考 URL，最多四张。 |

- 多张参考先写清各图借用什么；风格、身份、背景和姿势不能未经用户授权相互覆盖。同一张图兼任多个角色时明确说明。
- Discord 的 URL 必须是真实可用的图像地址；不要伪造 URL，也不为写提示词擅自上传图片。网页上传槽位与聊天附件是不同输入位置。
- 迁移样式代码时保留来源版本。官方说明部分旧代码跨版本会改变效果，不能宣称同一代码永久对应同一风格。
- 精确修改应选择已支持的编辑入口；不要向普通 Image Prompt 写一长串修图命令后声称区域外不变。

官方来源：[Image Prompts](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Image-Prompts)、[Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)、[Omni Reference](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference)、[Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)。

## 准确文字、排除项与文件格式

- V6 及以后使用英文双引号包住要出现的字面文字，并交代载体与位置；单引号不等价。保留用户原串、大小写、标点和必要换行，不擅自翻译画中文字。
- 官方建议短词或短语，并说明标准拉丁字母表现更好。中文、长段内容、字体与精准排版均需检查成图；引号不能保证逐字正确或生成可编辑文字层。
- 文字偏差可考虑降低风格干预或使用合适编辑入口；优先修正相关问题，不通过擅自改字、删字或更换语言冒充完成。
- 用 `--no` 表达必要的排除对象。官方的逐词读取提醒明确针对内容审查系统，不将其概括为全部渲染行为的实测结论；复杂短语可能引起误读，例如想避开某类服装时优先正面写清需要的服装。
- 不把“透明背景”这几个字当成 alpha 输出保证。Editor 对擦除后的当前编辑提供透明 PNG 导出（Save Current Edit）；与保存原始生成结果的选项分清。
- 本次未核实到通用原生 SVG 输出承诺。“矢量风格”只描述外观；硬性 SVG、可编辑路径或精确透明要求，按成品证据规则核验，缺少支持时说明缺口。

官方来源：[Text Generation](https://docs.midjourney.com/hc/en-us/articles/32502277092109-Text-Generation)、[No](https://docs.midjourney.com/hc/en-us/articles/32173351982093-No)、[Editor](https://docs.midjourney.com/hc/en-us/articles/32764383466893-Editor)。

## 区分静态图片与视频

- Midjourney Video 使用图片作为起始帧，运动文字可选；普通图片提示、Edit Reference 和 Style Reference 不能直接视为视频的同类输入。
- Discord 用自己的图片进入视频时，图片 URL 在前并使用入口参数 `--video`；网页使用 Starting Frame / Animate。不要把静态参考槽位当视频起始帧槽位。
- 视频兼容控制单独处理：`--motion low/high`、`--raw`、`--loop`、`--end`、`--bs`；不要保留整串静态图的版本、风格、质量参数。
- 循环与结束帧是明确的输入或设置，不能只写“无缝”就称为已设置。只准备静态关键帧时标明交付范围；用户要动作、镜头、循环或播放检查时，按主指令的动图流程继续。
- 不从平台具有 Video 推导当前会话有视频工具；仅有静态生成工具时不能交付静图后宣称动画完成。

官方来源：[Video](https://docs.midjourney.com/hc/en-us/articles/37460773864589-Video)、[Parameter List](https://docs.midjourney.com/hc/en-us/articles/32859204029709-Parameter-List)。
