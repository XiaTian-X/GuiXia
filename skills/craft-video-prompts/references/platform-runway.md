# Runway 适配

基础资料核验：2026-11-22；末帧续段与 Extend 返回规则复核：2026-11-23。先确认模型、网页／API／第三方入口，以及文生、图生、视频编辑或表演驱动模式。

## 版本与任务边界

- Gen-4.5 官方网页文档覆盖文生和图生，并支持按顺序组织镜头与动作；不要把旧 Gen-4 的输入、时长或简化建议视为新版硬限制。[R1]
- Gen-4 旧指南以输入图片加运动描述为中心；用户确实选择旧版时再按该版本处理。[R5]
- Aleph 编辑、Act 系列表演及参考角色工具是不同工作流。不能把 Gen-4.5 图生写法与它们的能力或素材入口合并。
- Runway 也承载第三方视频模型。先读实际模型及 Tools／Workflows／Agent 入口；同模型在不同页面暴露的输入和设置可能不同。Agent 自动选模型时，不把“Runway”当成 Gen-4.5。[R7]
- Runway Dev 中使用 HappyWan 时读 [HappyWan 档案](platform-happywan.md) 的 Runway Dev API 分支；这些规则不代表 Tools／Workflows／Agent 网页开放了同一组控件。

## Gen-4.5：实际改写

- 文生视频需同时交代画面和运动：谁／什么、在哪里、必要外观与光照，以及主体、环境、镜头如何变化。无需填满所有摄影术语。[R2]
- 图生视频由图片提供构图、主体、光照和风格，正文主要写后续动作、运镜及时间顺序。使用“左侧人物”“狗”等明确短称呼。[R3]
- 图生引入新对象、转变外形或安排互动时，可以补充必要视觉描述；不要把“以运动为主”写成禁止描述视觉。[R3]
- 把评价词变成动作：“很有力量”可改为“稳稳落脚，肩膀向前压，停顿后抬头”；风格已有时，避免加入与原图冲突的新画风。
- 首次可简洁探索；需求明确时也可直接详细起草。没有统一最佳字数或必须遵循的语序，重点是消除含混与矛盾。[R2、R4]
- 默认用正向可见结果：把“不要晃镜头”改为“固定机位，镜头保持稳定”。不要自动附加一长串负向词。[R4–R5]
- 用户需要多个动作时，用“先……随后……最后……”说明因果与顺序；仅在时间安排有用时加入粗略时间戳，并检查动作能否在片长内完成。[R2–R3]
- “主体转动”和“镜头环绕”分别写明；不要用一个含混的“旋转”替代。锁定机位时仍需说明画面内部应发生的动作。[R3]

## Gen-4.5：素材、连续性与修正

- 检查源图是否已有运动模糊、腾空姿态、尘土或方向线索；与文本动作冲突时，先解释原因，再建议调整图像或动作，不默默重画。[R3]
- 视觉瑕疵可能在图生中被放大。需要用户补图时指出实际可见问题，不能仅凭文件名声称已检查。[R3]
- 不想切镜时可明确连续镜头，并检查动作密度和时长；仍出现切镜则调整这两者。连续镜头要求不是效果保证。[R3]
- 官方网页的末帧续段是从上一段实际生成视频提取最后一帧，再创建新的图生片段。它提供可见边界状态，不等于传入原视频的完整运动或声音上下文；用正文承接动作阶段与动势，并在剪辑中核对共享帧和接点，不保证长序列持续一致。[R3]
- 每轮针对最明显问题修改一项或一个相关组；保留已成功的主体、视觉方向和动作关系。[R4]

## Runway 宿主中的 Seedance 2.5

以下绑定 Runway Tools；Workflows／Agent 的控件须另查，不套用即梦或方舟字段。[R7]

| 模式 | 提示词与素材交接 |
| --- | --- |
| Reference | 可组合图片、视频、音频；按真实素材标识直接引用，分别说明身份、环境、运动或声音作用 |
| Keyframe | 将起止图片放 First／Last Video Frame，正文描述中间变化；其余参考按此入口实际绑定 |
| Edit | 放源视频，写具体变化；可用源片画面上的草图定位。画幅与片长随源片，不能另承诺独立控制 |
| Extend | 放源视频，明确向后续写或向前补写及新增事件；画幅随源片，Duration 表示新增段时长 |

- Extend 返回**仅含新生成部分的独立片段**，不会自动带上原片；交接时注明拼接顺序和新增时长。原片与新增片段需组合后才形成完整连续视频。[R7]
- Extend 的源视频是必要输入；附加外观等参考仅按需使用。已有合格的源片时，不将同一边界截图列为必需，也不能用截图替代源视频或替代实际裁切。
- Audio 是实际开关；需要声音时说明对白、环境声、音乐的作用。用宿主真实引用与控件，不套 Gen-4.5 的静音结论，也不凭原厂音频能力假造该入口参数。[R7]

## Aleph 2.0 与 Act-Two 的最小分支

- **Aleph 2.0／Edit Studio**：输入源视频，选关键帧，用“改变动词＋目标变化”写短指令；必要时为人物、商品或风格加图像参考。先预览关键帧修改，再把选定版本用于视频编辑；只要提示词时交付这两阶段的必要文字，不启动生成。[R8–R9]
- **Extra motion**：只有新增运动不能从源片或关键帧编辑自然得到时才写，例如让新增火焰扩散。它是可选运动指令，与关键帧外观修改分开；不把完整图生描述塞进每次局部编辑。[R8–R9]
- **Act-Two**：需表演驱动视频及角色图片或视频；表演视频提供动作、表情、声音。角色图支持手势／身体动作迁移；角色视频保留其原有身体、环境和机位运动，不能启用手势迁移。素材角色不能用普通文字提示替代。[R10]
- 角色视频尽量与表演时长接近；较短时会用往返循环补齐。要求特定机位或环境运动时，按角色视频路径准备素材；角色图路径会自动加入环境与相机运动，不能承诺完全固定。[R10]

## 交付方式与未核验项

- 给出具体“Runway／模型／入口／模式”，正文与时长、画幅、素材选择等实际控件分开。
- 本轮充分核验 Gen-4.5 官方网页提示指南；2026-09-12 官方资源明确 Gen-4.5 本身不生成内嵌音频。该模型下把雨声、对白等作为独立声音制作或后期交接，不能仅写进视觉正文便声称能生成声音。[R6]
- 已核验上述网页基础流程；API、第三方封装及未列出的控制／音频处理仍需按具体工具查证。Runway 提供声音工具不等于每个视频模型都原生有声。
- 未核验独立负向栏时不给假字段；用户明确提供真实字段后按该入口官方资料适配。
- 尚无本用户素材的生成实测；时间戳只指导大致节奏，不能声称逐帧精确或身份完全锁定。

## 官方来源

- R1 [Creating with Gen-4.5](https://help.runwayml.com/hc/en-us/articles/46974685288467-Creating-with-Gen-4-5)
- R2 [Text to Video Prompting Guide](https://help.runwayml.com/hc/en-us/articles/47313737321107-Text-to-Video-Prompting-Guide)
- R3 [Image to Video Prompting Guide](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide)
- R4 [Introduction to Prompting](https://help.runwayml.com/hc/en-us/articles/46182941379347-Introduction-to-Prompting)
- R5 [Gen-4 Video Prompting Guide](https://help.runwayml.com/hc/en-us/articles/39789879462419-Gen-4-Video-Prompting-Guide)
- R6 [Can AI generate videos with sound?](https://runway.com/resources/can-ai-generate-videos-with-sound)
- R7 [Creating with Seedance 2.5](https://help.runwayml.com/hc/en-us/articles/53542207042323-Creating-with-Seedance-2-5)
- R8 [Creating with Edit Studio](https://help.runwayml.com/hc/en-us/articles/51683104370451-Creating-with-Edit-Studio)
- R9 [Aleph 2.0 Prompting Guide](https://help.runwayml.com/hc/en-us/articles/52150503729171-Aleph-2-0-Prompting-Guide)
- R10 [Performance Capture with Act-Two](https://help.runwayml.com/hc/en-us/articles/42311337895827-Performance-Capture-with-Act-Two)
