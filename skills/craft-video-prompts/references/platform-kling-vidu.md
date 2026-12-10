# 可灵 / Kling 与 Vidu 适配

基础资料核验：2026-11-22；Vidu 国际网页公开操作说明复核：2026-12-02。两个平台分别适配；共同写法是创作方法，专用控件、素材引用与接口字段不互通。

## 可灵 / Kling

### 版本和入口

- K1 核验的是 VIDEO 3.0 网页工作流；不把 VIDEO 3.0、VIDEO 3.0 Omni、旧版 2.6 或不同地区网页/App 混为一个入口。
- 3.0 网页的 `Multi-Shot` 开启多镜头；`Custom Multi-Shot` 用于分镜内容与时长。它们是网页功能名称，不据此杜撰同名 API 参数。[K1]
- 首帧加 Element 绑定用于增强主体一致性；已绑定的音色不宜在正文重复另设。主体视频录制入口还可能属于 App。[K1]
- 用户选 Omni 时读 K3，区分参考图、已建立 Element、视频输入和编辑任务；不能直接套用普通 VIDEO 3.0 的组合规则。用户选动作控制时读 K4 的对应版本段，确认人物朝向跟随视频还是图片，再分配动作与运镜控制。

### 改写规则

1. 单镜头：先给主体动作，再给相机跟随或静止方式；明确连续拍摄的意图，并检查网页多镜头开关。
2. 多镜头：给共享角色与场景说明，再逐镜写景别、动作、结束状态；采用自定义分镜时把每镜时长放到相应控件。
3. 图生/角色：首帧负责开场构图；Element 负责身份与可选音色。保留用户已有主体名，不用单纯重复外貌形容替代正确绑定。
4. 对白：使用稳定的角色标签配对台词、情绪与语速。多人的“他/她说”改成明确角色名；区分画内说话和画外旁白。
5. 音画：K2 的 2.6 原生人声支持中英，其他语言会自动译成英语；K1 的 3.0 列出中、英、日、韩、西语。用户要求保留其他语言原台词时先处理版本能力冲突，不擅自翻译台词。声音描述与原生音频开关分别交付。[K1、K2]
6. 负向、首尾帧组合、运镜控制：仅在当前模式有对应字段/控件且已核验时提供专用设置；普通正文用少量、具体的保留约束。
7. 动作控制：K4 的 2.6 操作说明中，朝向跟随视频时，动作、表情、运镜和朝向跟随动作参考；朝向跟随图片时，动作/表情仍参考视频，人物朝向取自图片，运镜可由正文另控。先检查人物全身/半身对应和运动空间，避免正文与所选控制模式冲突；新版本按对应说明重新核验。[K4]

### 可灵未核验

- 已读取 K3 的 Omni 网页指南和 K4 的动作控制指南；其中的版本段、历史示例不能证明所有当前入口都开放相同组合。API 对应字段、用户地区版本、Omni/动作控制新版本的组合限制仍须按具体请求核验。K1 的一致性或文字能力宣传不是逐帧准确保证。

## Vidu

### 先区分任务入口

- Q4 Preview 图生 API 的单张 `images` 输入是首帧；参考 API 的多图承担主体参考。上传一张图不自动等于同一种任务。[V1、V2]
- Q3 首尾帧入口按两图顺序指定起止边界，具体子型号另核验；不能把 Q3 首尾帧能力默认为 Q4 Preview 支持。[V3]
- Q4 Preview 参考页明确暂不支持主体库调用；页面又出现主体引用格式示例，因此不能仅凭 `@` 写法承诺已绑定主体库。[V2]

### Vidu 国际网页：公开操作路线

- 官网图生说明以第一张图作首帧，可另加第二张图作尾帧；按当前模型实际显示的输入组合操作。正文优先写主体动作、镜头运动和场景变化，避免重复改写已有画面。[V5]
- 该说明页列出时长、分辨率、运动幅度和 `Amount` 生成数量设置，具体可选值仍按所选模型确认；数量与运动幅度分开理解。跨镜头角色/场景参考需求可用 `Reference to Video` 路线，逐项说明参考用途。[V5、V6]
- V5/V6 未逐项绑定 Q3、Q4 Preview 等型号；不据此推定 API 的 `is_rec`、音频默认值、负向字段或主体库限制能用于网页，也不把官网效果展示当作身份锁定保证。用户实际界面、地区及 App 仍另核验。

### 改写规则

1. 图生：围绕首帧补动作、运镜、结束姿态。Q4 Preview 的 `is_rec=true` 会采用系统推荐提示词；需要按精修正文生成时，建议在 API 设置 `is_rec=false`。[V1]
2. 参考生：说明每张图用于哪一角色、物品或场景；只使用本次上传/入口实际支持的名称或编号。不要复制 Kling 的 Element 控件说明。
3. 首尾帧：写连接两端的动作路线与物理变化；核对图片顺序及尺寸要求。首尾相同只约束边界，仍要设计完整循环动作。
4. 音频：Q4 Preview 参考 API 有 `sounds` 素材与 `audio` 输出开关；两者作用不同。明确声音用作音色参考还是指定内容。[V2]
5. 多镜头与时间：可写顺序和分镜事件，但不把镜头时间描述当作帧级保证；子型号与入口决定时长和自动切镜行为。
6. 负向：本次未核验通用独立负向字段；不发送想当然的 `negative_prompt`。把希望保持的画面状态写入正常正文。

### Vidu 迁移和未核验

- 旧 `/docs/reference-to-video` 等路径的搜索缓存仍有正文，打开已是 Document not found；使用下列按模型划分的新路径。
- Q3 页包含多个调用方式，音频默认值会随子项变化；精确提交时显式设置已核验的音频开关。
- V1 的 Q4 Preview 图生页将 `images` 标为 `string`，但请求示例使用数组，存在类型冲突；“只接收一张首帧图”与 JSON 容器类型是两件事。提供 API JSON 前查该入口的当前 schema 或明确说明，未解决时标明此字段待核验，不把任一写法宣称为已通过验证。
- 已读 V5/V6 的网页基础说明；用户网页当前控件、账号权限、所有子型号及负向功能仍未核验，不将 API 功能全部映射到网页。

## 官方来源

- K1：[Kling VIDEO 3.0 Model User Guide](https://kling.ai/quickstart/klingai-video-3-model-user-guide)
- K2：[Kling VIDEO 2.6 Audio User Guide](https://kling.ai/quickstart/klingai-video-26-audio-user-guide)
- K3：[Kling VIDEO 3.0 Omni User Guide](https://kling.ai/quickstart/klingai-video-3-omni-model-user-guide)
- K4：[Kling Motion Control User Guide](https://kling.ai/quickstart/motion-control-user-guide)
- V1：[Vidu Q4 Preview Image to Video](https://platform.vidu.com/docs/api-reference/video-models/vidu-q4-preview/image-to-video)
- V2：[Vidu Q4 Preview Reference to Video](https://platform.vidu.com/docs/api-reference/video-models/vidu-q4-preview/reference-to-video)
- V3：[Vidu Q3 Start-End to Video](https://platform.vidu.com/docs/api-reference/video-models/vidu-q3/start-end-to-video)
- V4：[Vidu Q3 Reference to Video](https://platform.vidu.com/docs/api-reference/video-models/vidu-q3/reference-to-video)
- V5：[Vidu 国际网页 Image to Video 操作说明](https://s.vidu.com/ai-image-to-video)
- V6：[Vidu 国际网页 Reference to Video 操作说明](https://go.vidu.com/ai-reference-to-video)
