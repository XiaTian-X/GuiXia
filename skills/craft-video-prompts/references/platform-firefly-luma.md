# Adobe Firefly 与 Luma 适配

核验日期：2026-11-22。两家平台各自有多个模型与入口；以下规则必须绑定所列工作流，不代表整个品牌的统一能力。

## Adobe Firefly：先辨认底层模型与页面

- 确认是在 Firefly Generate video、Timeline、Boards、移动端或 API；读取实际选中的模型名称。Firefly 中的伙伴模型仍按其模型与宿主入口共同适配，不能套用 Firefly Video 全部规则。
- Firefly 官方提示结构覆盖镜头、角色、动作、地点、审美。用具体动词与速度写动作，需要时补充光照、色调及氛围；无需把每项都写成长段。[F1]
- 单次多个独立地点或复杂剧情时，建议拆成清楚的镜头单元；这是工作流建议，不宣称模型绝不支持多镜头。
- 图生要保留素材中用户认可的视觉，仅交代所需变化；不要把现有照片改写成一张风格完全不同的新海报。
- 在 Timeline 使用 Firefly 模型时，添加首帧或尾帧会禁用部分构图参考、运动参考、镜头尺寸／角度及风格控件。交付建议前查是否互斥，不能承诺一并启用。[F2]
- 有首尾帧时，文字重点解释两帧之间发生的可行动作；参考布局、运镜和角色身份分别说明，不把任意参考都当成首帧。
- 实际画幅、时长、模型、参考与 seed 单列为设置。同样 seed 需连同提示词、模型与其他设置比较，不能被解释为人物身份保证。[F2]
- 各模型的声音参考、未列音频功能、独立负向栏和 API 仍按具体入口核验；没有真实负向栏时不输出虚构字段。

## Firefly 伙伴模型：使用宿主实际控制

保留底层模型的创作写法，但素材槽位与设置以 Adobe 对应页面为准；Generate video、Timeline 和 Boards 不互相替代。

| 宿主入口与模型 | 已核验的关键适配 |
| --- | --- |
| Generate video／Veo 3.1 | 区分 Frames 首尾帧与 Images 参考；使用参考图时需 16:9、8 秒，最多三图。声音由 Audio 开关控制。[F3] |
| Generate video／Gemini Omni Flash | 宿主默认 Audio 开启，Images 最多四张参考图；按菜单实际版本适配，不自动等同 Gemini API 的 Omni 1.2 或复制其素材上限。[F3] |
| Generate video／Kling 3.0、3.0 Omni | 按宿主说明准备首帧；用 Audio 开关控制声音。Multi-shot 最多五镜，逐镜放正文与时长；Elements 先实际创建并加入，再描述角色／物件用途，不假造原厂 ID。[F4] |
| Timeline／Runway Gen-4.5 | 当前固定 720p、16:9，片长为 5／8／10 秒，可加首帧。不能照搬 Runway 原厂网页的画幅与时长选项。[F5] |

- Adobe 的 Kling 等中国模型当前仅向个人订阅开放；其 Seedance 专页说明美国用户当前不可用。按用户地区、账户及可见模型核验，不能由原厂或其他宿主可用推断 Firefly 可用。[F4、F6]
- Adobe Omni 页正文只明确首帧，图片说明泛称首尾帧；未见实际控件前不据图片说明承诺尾帧能力。[F3]

## Luma：分清网页旧教程与当前 API

- 区分 Dream Machine 网页／App、当前 Luma Agents API 以及第三方包装，并读取实际 Ray 模型版本。
- 旧 `docs.lumalabs.ai/docs/video-generation` 的 Ray2 指南已指向当前 Agents API。后者当前视频指南使用 Ray3.2，不能混抄旧请求字段或将旧版教程当成新版参数说明。[L1–L3]
- 当前 API 区分生成／续写、编辑、重构画幅。生成的提示词描述画面和变化；编辑的提示词写“改变什么、保留什么”，重构画幅则优先使用对应功能，避免无必要地重生成整段。[L2]
- 图生先说明首帧、尾帧或中间关键帧各自作用，再写之间的动作；不要把多个图仅罗列在正文里却不给实际素材入口。[L3]
- Ray3.2 生成时，首尾锚点不能搭配 10 秒；多关键帧与首尾锚点、`loop` 互斥。循环不能搭配 10 秒、HDR 或尾帧，且不能用于编辑／重构画幅。HDR 不能搭配 10 秒或循环；特殊组合仍查当前模式，不靠正文代替控件。[L3、L5]
- 当前 Agents API 没有独立 `negative_prompt`；将排除意图改成正向可见结果，不套其他平台的负向栏。[L5]
- Ray3.2 编辑不接受 `image_ref`。用源视频加单个 guide frame，或 `video.edit.keyframes` 与对应帧位置；两种锚定方式互斥。自动控制 `auto_controls: true` 与手动 `controls` 也互斥，保留动作时根据所需约束选择其一。[L5]
- Dream Machine 的 Ray3 Modify 历史官方工作流包含源视频、角色参考、关键帧和修改强度；强度越倾向重构，原有形状和镜头运动越可能改变。用户要保留原片动作时，应匹配实际可用强度而非只堆保留词。[L4]
- Ray3 Modify 文档发布于 2025-12-12；先确认网页仍在对应模式，再采用该操作。不得由这个旧教程推断今天网页的全部功能或 Ray3.2 API 语法。
- 多镜头按用户目标分段或分关键帧处理；未核验时不承诺一个提示词就能稳定完成所有剪点。
- 本轮未充分核验 Dream Machine 当前全部模型入口及 Ray3.2 原生音频／声音参考。未知应标“待核验”，不能用旧 Ray 模型或平台独立声音工具推断支持／不支持。

## 实际输出与检查

- 显示宿主平台、底层模型、入口和任务；交付可复制正文、素材放置及必要设置。
- 相同创意跨平台转换时保留主体、动作和结尾，只按能力改变素材路由、控件及措辞。
- 平滑循环须检查首尾姿态、运动速度与声音接点；首尾图相似或循环开关均不能代替观看验收。
- 未进行本用户素材上的付费生成或效果验证，不承诺纹理、身份、动作、台词或精确时序完全一致。

## 官方来源

- F1 [Writing effective text prompts for video generation](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/writing-effective-text-prompts-for-video-generation.html)
- F2 [Generate video with Firefly models and add it to the timeline](https://helpx.adobe.com/firefly/web/firefly-video-editor/generate-videos/generate-video-using-firefly-models.html)
- F3 [Generate videos using partner models](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-non-adobe-models.html)
- F4 [Generate videos using Kling](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-kling.html)
- F5 [Generate videos using Runway in Timeline](https://helpx.adobe.com/firefly/web/firefly-video-editor/generate-videos/generate-videos-using-runway-video-models.html)
- F6 [Generate videos with Seedance](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-seedance.html)
- L1 [Video Generation：旧 Ray2 文档及迁移指向](https://docs.lumalabs.ai/docs/video-generation)
- L2 [Videos：Luma Agents API](https://docs.agents.lumalabs.ai/guides/videos/)
- L3 [Video generation：Ray3.2 参数与关键帧](https://docs.agents.lumalabs.ai/guides/videos/generation/)
- L4 [Ray3 Modify User Guide](https://lumalabs.ai/learning-hub/ray3-modify-user-guide)
- L5 [Luma Agents API FAQ：负向提示与视频编辑限制](https://docs.agents.lumalabs.ai/guides/faq/)
