# 百炼宿主与 HappyHorse 适配

核验日期：2026-11-22。百炼是服务入口，Wan 与 HappyHorse 是不同模型系列；本页只详细说明 HappyHorse。官方 API 的规则不能直接证明网页、地区账号或第三方封装开放了同样能力。

## 先识别宿主内的模型

- 用户只说“百炼”时，从上下文/界面确认所选模型；普通创意稿可先写，专用引用与设置再绑定到模型。不能默认百炼等于 Wan，也不把同宿主的新模型自动替换到旧项目。[B1]
- 用户选 HappyWan 或 HappyWan Prime 时单独读 [HappyWan 档案](platform-happywan.md)，不沿用本页 HappyHorse 的模型 ID、素材标签或编辑字段。
- 用户选 Wan 时读 [Wan 档案](platform-wan.md)。用户选 HappyHorse 时区分文生、首帧图生、参考生成或视频编辑，再读下表对应 API。保留已选择的版本，不把旧版本自动改成 1.1。
- 精确 API 交付还需核对模型、Endpoint 与 API Key 所属地域一致；不要因同属百炼就沿用另一个模型的全部字段。[B2—B5]

## HappyHorse 已核验的差异

| 模式 | 提示词与素材处理 | 来源 |
| --- | --- | --- |
| 文生 | 独立的 `happyhorse-1.1-t2v` / `happyhorse-1.0-t2v` 模型；描述主体、事件、镜头与所需声音，再映射该接口设置 | B2 |
| 首帧图生 | `happyhorse-1.1-i2v` / `happyhorse-1.0-i2v`；`media` 中单张 `first_frame` 用于开场边界，正文重点补动态，不与参考生视频混同 | B3 |
| 参考生成 | `happyhorse-1.1-r2v` / `happyhorse-1.0-r2v`；当前接口的 `media` 使用 `reference_image`，正文按顺序写 `[Image 1]`、`[Image 2]`，并点明图中具体对象 | B4 |
| 视频编辑 | `happyhorse-1.0-video-edit`；`media` 中的 `video` 是源片，`reference_image` 是可选辅助图；正文明确变化及保留项 | B5 |

参考生成的 `[Image 1]` 不是 Wan 的“图1”、Kling 的 Element，也不是上传文件名；提示词中的编号必须与本次 `media` 顺序一致。不要将 Wan 的视频/音频参考、扩写或负向字段直接搬入 HappyHorse。[B4]

编辑时，`parameters.audio_setting=origin` 用于保留原声，默认 `auto` 由模型控制；不将它替换为其他模型的 `audio` 布尔开关。当前编辑接口会截取超过 15 秒输入的前 15 秒，用户要修改后段或全片时先确定有效片段，不能承诺整片已被编辑。[B5]

提示词语言服从用户；已读 API 支持多语言文本输入，但这不能证明每一种语言都支持准确的原生对白或口型。台词保留原文，声音输出、语种、首尾帧、独立负向与扩写控制按所选模式重新核验，未证实的能力不写成可用开关。

## 尚未核验

用户网页/App 控件、地区权限、所有子型号组合和实际生成效果。本档案提供模式路由与已读 API 的关键差异，不据此承诺账号可用性或成片效果。

## 官方来源

- B1：[百炼视频生成与编辑总览](https://help.aliyun.com/zh/model-studio/video-generate-edit-model/)
- B2：[HappyHorse 文生视频 API](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- B3：[HappyHorse 首帧图生视频 API](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- B4：[HappyHorse 参考生视频 API](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- B5：[HappyHorse 视频编辑 API](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
