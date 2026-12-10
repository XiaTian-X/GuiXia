# 海螺 / MiniMax 视频适配

基础资料核验：2026-11-22；国际站 H3 比例例外、扩写控制与海螺国际网页公开操作说明复核：2026-12-02。海螺网页/App、MiniMax 国际站与国内站 API 分别核验；以下 H3 参数依据国际站 M2/M5，不能据此推定国内站开放同样子型号。`MiniMax-H3` 和旧 `MiniMax-Hailuo-2.3` 使用不同接口体系。

## 当前与旧版路由

| 路由 | 已核验差异 | 写作动作 |
| --- | --- | --- |
| H3 系列 API | 当前总指南与 v2 创建接口使用多模态 `content` | 先分配素材角色，再写动作和镜头；不要复用旧请求结构 |
| Hailuo 2.3/02、T2V-01-Director | 旧 T2V 接口支持特定方括号运镜命令 | 仅对已核验版本输出该语法 |
| 海螺国际网页 | M6 公开说明覆盖基础图生与首尾帧路线，未逐项绑定型号 | 按下方网页分支分配素材，具体选项依当前模型确认 |
| 海螺 App／其他地区网页 | 未核验具体控件与型号组合 | 用自然语言草案，必要时依据当前官方资料或用户界面适配 |

## H3 素材和参数

- `first_frame`/`last_frame` 属于图生模式；`reference_image`/`reference_video`/`reference_audio` 属于参考模式。两组不能在同一请求混用。[M2]
- 图生模式的比例由图片决定，`ratio` 按 `adaptive` 处理；文生必须指定具体比例，不能用 `adaptive`。参考模式通常可用具体比例或 `adaptive`，但 `MiniMax-H3-Lite` 和 `MiniMax-H3-NC` 参考模式暂不支持 `adaptive`，需显式指定具体比例。通用枚举包含某值不代表每种模型/模式都可用。参考图用于维持外观，首帧规定开场状态，两种目标分别表达，不承诺身份完全锁定。[M2、M5]
- 用 `generate_audio` 控制有声或静音；正文描述说话者、台词、环境声和音乐，不能靠一句“无声”替代正确输出设置。[M1、M2]
- `MiniMax-H3-Max` 和 `MiniMax-H3-Max-Turbo` 的扩写由嵌套字符串字段 `extra.prompt_expansion_mode` 控制：`disabled` 关闭，`balanced` 均衡扩写，`quality` 优先扩写质量；省略 `extra` 或此属性时默认使用 `balanced`。需要保留精修正文时按目标选择；不传 `balance`、空字符串、布尔值或 `extra` 中未声明字段，不写成顶层字段或旧 `prompt_optimizer`，也不推广到其他 H3 子型号。[M2、M5]
- 子型号支持的画质、时长和比例不同，不预填全平台统一上限；仅列本次目标所需设置。
- 未核验 H3 通用独立负向字段，也未确认旧版方括号命令能原样用于 H3；保持自然语言控制，不补造参数。

## 海螺国际网页：公开操作路线

- M6 在图生编辑器说明中列出 `Image Reference`（让静态图动起来）与 `Start/End Frame`（控制起止画面）。先确认所选模型实际显示的模式，再分配图片；网页菜单名不等同于 API 的 `reference_image` 等素材字段。[M6]
- 正文按需写主体动作、镜头运动、背景变化和氛围，已有图像负责外观依据。[M6] 成片时长、输出格式、音频和扩写开关依所选模型及当前入口核验，不照搬 API 参数，也不把页面的生成耗时说明当作成片时长限制。
- 这条路线来自官网公开操作说明，未登录核对用户账号，也未核验 App 或各子型号的完整控件。图像用途或关键设置仍不明确时只补齐影响提交的缺项，不为普通文字稿强制索取截图。

## 具体改写

1. 文生：给主体、空间关系、事件次序和一个主要运镜；把抽象情绪转换成神态、姿态和速度。
2. 图生：先检查原图中角色姿态与可行动空间，写清本段初态、动作变化和终态；续接运动中画面时不重新起势。保留纹理与原始光影，不重复改造静态外观。
3. 参考生：逐项写参考范围，尤其区分参考视频的动作、运镜、节奏与人物身份；音频参考不能自动覆盖用户提供的台词。
4. 首尾帧：描述连接两端的可实现动作；两端差异过大时先减少变形目标或分段，避免一串镜头与动作抢同一短时长。
5. 多镜头：先按事件顺序写镜头段；若当前入口没有已核验的多镜头控制，则交付可逐镜生成的版本及衔接状态。

## 旧版专用运镜与优化

- M3 对 Hailuo 2.3/02 和 Director 明列 `[Truck left]`、`[Push in]`、`[Pan left]`、`[Static shot]` 等命令。横向平移、机位推进、原地摇摄、变焦分别表达，不把术语当同义词。
- 示例为本 Skill 原创：`角色把杯子轻放在桌上。[Push in] 镜头缓缓靠近；杯子停稳后，[Static shot] 保持构图。` 仅用于已核验的旧版入口。
- 同一对括号内可组合同时动作，按顺序出现可表达先后；复杂组合不是默认。原文列出的限制和有效命令以 M3 为准。
- 旧 API 的 `prompt_optimizer` 默认开启；需要精确保留已整理正文时可建议关闭。迁移到 H3 时删除旧字段，再核对所选子型号的新扩写控制，不把“没有旧字段”理解成不会扩写。[M3、M5]

## 已有 Skill 的借鉴边界

- 已读取 MiniMax 官方仓库的视频 reference；可以借鉴运镜说明、正文优化开关和生成流程分离。[M4]
- 该文件仍称 Hailuo-2.3 为最新，并有“10 秒 + 1080P”示例；其自身限制及 M3 却说明该旧模型 1080P 仅 6 秒。不要复制矛盾示例或“最新”称谓。
- 未运行仓库脚本、未调用生成 API；文档研究不能证明实际生成效果。

## 官方来源

- M1：[Video Generation 总指南](https://platform.minimax.io/docs/guides/video-generation)
- M2：[Create Video Generation Task：H3 v2](https://platform.minimax.io/docs/api-reference/video-generation-v2-create)
- M3：[Create Text-to-Video Generation Task：Legacy](https://platform.minimax.io/docs/api-reference/video-generation-t2v)
- M4：[MiniMax-AI/skills 视频 reference](https://github.com/MiniMax-AI/skills/blob/main/skills/frontend-dev/references/minimax-video-guide.md)
- M5：[H3 v2 官方 OpenAPI schema](https://platform.minimax.io/docs/api-reference/video/generation/api/v2-video-generation.json)
- M6：[Hailuo 国际网页 Image to Video 操作说明](https://hailuoai.video/tools/image-to-video)
