# Seed Audio 与 MiMo：专门适配参考

整理日期：**2026-12-02**。执行时确认用户实际版本和入口；未来型号或同品牌其他产品不能直接继承本文件字段。这里只处理非音乐声音。

本参考仅用于说明文字输入应该如何分工，不授权执行 API、上传录音或建立克隆声音。涉及真人参考时仅适用于本人或明确获准的声音，不协助身份冒充或绕过平台验证。

## 目录

- MiMo：先选正确的语音任务
- MiMo：输入位置与逐字台词
- MiMo：素材和能力边界
- Seed Audio：先确认版本与入口
- Seed Audio：场景提示组织
- 两类工具混合使用

## MiMo：先选正确的语音任务

用户只说“用 MiMo”时，问使用 Studio 还是 API、预置声音还是文字设计／参考复刻；可以提供简短选项，不默认当作同一个型号。

| 云型号 | 任务 | 声音身份的输入方式 |
| --- | --- | --- |
| `mimo-v2.5-tts` | 用预置声音读台词 | `audio.voice` 为官方预置音色；不填写项目自造的角色编号 |
| `mimo-v2.5-tts-voicedesign` | 用文字描述设计人物声音 | `user` 消息必须含声音设计描述；不使用 `audio.voice` |
| `mimo-v2.5-tts-voiceclone` | 按实际参考录音复刻 | `audio.voice` 为所需参考音频的 Base64 data URI；不能填成预置音色名称 |

云端 V2.5-TTS 与本地 MiMo-Audio 是不同路线。需要本地模型时查对应代码／权重与推理调用，不输出云端请求充当本地配置。

依据：[官方 API](https://mimo.mi.com/docs/zh-CN/api/audio/tts-post)、[使用指南](https://mimo.mi.com/docs/zh-CN/quick-start/usage-guide/audio/speech-synthesis-v2.5)、[本地 MiMo-Audio](https://github.com/XiaomiMiMo/MiMo-Audio)。

## MiMo：输入位置与逐字台词

- 当前云 API 使用 `POST https://api.xiaomimimo.com/v1/chat/completions`，但不能按普通聊天习惯放置台词。
- **`user` 放风格／声音设计和导演说明，`assistant` 放实际需要说出的台词及适用局部标签。** 不把台词只放在 `user` 中。
- VoiceDesign 中 `audio.optimize_text_preview=true` 会改写或生成播报文本。逐字任务显式提供 `assistant` 台词，并保持该选项为 `false`；该选项是 VoiceDesign 的能力，不给其他型号强加同名字段。
- 当前指南允许整体风格与局部人声控制；具体标签、位置和括号形式按实际说明核验。优先把完整导演说明放 `user`，不要把剧情说明全部嵌入台词。
- VoiceDesign 的声音描述聚焦人物声线与说话方式；依当前指南，混响、回声、EQ、压缩等后期效果要求移到制作目标，避免塞进音色设计描述。
- Studio 交付对应可见输入框的内容；API 交付消息角色和参数。不能把 API 的角色字段当作 Studio 一定存在的界面名称。

### 输入映射示范

这是**字段分工示范**，不是缺少必要请求属性时仍可直接运行的完整请求。用于 VoiceDesign，台词为本例原创：

`messages[user].content`：

```text
声音设计：成年人的中低音，音色清晰、温暖，咬字利落，普通话。
本句表演：保持镇定，像在安抚身边的人；前半句轻一些，后半句温和而坚定。
```

`messages[assistant].content`：

```text
别着急，我会陪你一起找。
```

逐字任务的相关设置：`audio.optimize_text_preview=false`；VoiceDesign 不提供 `audio.voice`。以上示范不能替用户决定其未选的型号或虚构已创建的持久声音 ID。

依据：[消息与参数定义](https://mimo.mi.com/docs/zh-CN/api/audio/tts-post)、[风格／标签说明](https://mimo.mi.com/docs/zh-CN/quick-start/usage-guide/audio/speech-synthesis-v2.5)。

## MiMo：素材和能力边界

- 有声角色的呼吸、哭笑等可纳入语音表演设计；环境和动作音效在所查发布说明中属于后续方向，不能据此给 MiMo 云 TTS 编造通用 SFX 模式。
- 用户同时要人物说话和雷声／风声时，完成已确认的语音分支；说明音效需另一个入口，并询问工具或代选授权。不能把“雷声”写入 `assistant` 就当成音效生成。
- 预置型号与设计／克隆的流式体验不同；当前后两者的兼容流不能当作低延迟实时合成保证。后续更新按当前指南复核。
- 克隆参考格式、编码大小、采样等按指南要求准备。文档中的 Base64 字符串大小与原始文件大小不同；不发明通用固定样本秒数。
- 输入音色描述可重复使用，但不等于已建立可调用的独立人物声音；严格跨段一致性需核实平台实际复用能力并通过生成检查。
- 模型的接入开放、限免或代码许可不代替真人声音授权、商用条件和样本数据规则。仅在相应实际用途涉及这些问题时查当前 API／Studio 条款。

依据：[发布范围与后续方向](https://mimo.mi.com/docs/zh-CN/news/latest/v2.5-tts-release)、[操作指南](https://mimo.mi.com/docs/zh-CN/quick-start/usage-guide/audio/speech-synthesis-v2.5)。

## Seed Audio：先确认版本与入口

Seed Audio 是场景音频路线，与 Seed-TTS、Seed-ICL、SeedRealtime 及名为 Seed-VC 的其他项目分开。用户说“豆包声音”不能自动判定为 Seed Audio。

### Seed Audio 1.0 的已查接口

官方音频生成接口使用 `model: seed-audio-1.0`，场景提示为 `text_prompt`，参考为 `references`。`@音频N` 必须对应 `references` 中实际存在的第 N 个参考项。参考可使用该入口允许的有效 `speaker` 音色 ID、`audio_url` 或 `audio_data`；三者在同一参考项中互斥，不要求所有路线都先上传本地录音。图片参考使用独立字段，并核对其与音频／音色参考的互斥限制。不得编造不存在的参考项；其他长度和输出限制在实际采用该入口时再核查，不借用到新版。

依据：[1.0 音频生成接口](https://docs.volcengine.com/docs/doubao-voice/audio-generation-http?lang=zh)。

### Seed Audio 1.5 的入口与能力

2026-11-30 官方发布材料强调视频／音频参考、较长场景与按角色／声音类别分轨；国内即梦和剪映有对应创作入口，API 在当时处于上线阶段。**这份发布信息不能证明当前每个账号、地区、集成已开放全部能力。**

- 明确是即梦网页、剪映、火山 API、BytePlus 还是其他封装，再查对应输入和模式。
- 不照搬 1.0 的字段、`@音频N`、数量和上限给 1.5；没有当前 API schema 就不生成所谓“通用 1.5 JSON”。
- 同一公告中的视频翻配语言数不能扩大成所有任务同样的语言保证。
- 官方声称的分轨和时序能力是制作选择依据，不能表述为已实现逐帧同步或完全没有串音。
- 某个早期集成仅支持部分任务，不代表整个模型家族都没有其他能力；纯 SFX 模式按实际入口核验。

依据：[官方发布与国内入口](https://seed.bytedance.com/zh/blog/introducing-seed-audio-1-5-audio-creation-for-professional-production)、[BytePlus 产品说明](https://www.byteplus.com/en/contact-us/seedaudio)。

## Seed Audio：场景提示组织

在已确认的创作入口中，用下列结构组织自然语言；它不是跨入口统一字段表：

1. **片段场景：** 地点、时间、人物关系和可听空间，只保留对声音有影响的事实。
2. **人物绑定：** 谁说哪句，稳定声线或真实参考；不把两个角色的台词合为未标说话人的段落。
3. **精确台词：** 保留原句，明确需要朗读的内容；导演说明与对白可辨认。
4. **声音事件与时间关系：** 环境持续、动作声落点、人物停顿与重叠。原时间与相对锚点分清。
5. **交付目标：** 整体混音或独立轨道，只有入口确实支持才作为操作要求；精确同步仍需试听与后期检查。

参考视频主要提供动作与时序依据；参考音频按任务指定其用于身份、表演或声学质感。文本补充画面无法提供的台词、画外音、说话意图等。不得声称看过／听过未实际读取的参考。

没有支持的参考引用语法时，先交清楚的素材映射与待填项，而不是编造上传编号。已有有效音色 ID、参考 URL 或入口接受的其他引用时，不重复要求上传本地文件。用户要直接可运行的完整输入时先补齐该依赖；只写文字提示时说明后续引用条件即可。

默认不加配乐。若场景模型可能顺带生成音乐，在支持的自然语言提示中明确本任务只要人物声音、环境和动作声；不新增不存在的 `disable_music` 参数。

## 两类工具混合使用

可以把人物声音交给 MiMo，整段环境／动作交给已选的场景或音效工具，但两条分支要分别确认平台、入口和输出目标。用统一角色与声音事件索引保持剧情一致，不互换声音 ID、提示标签和参考字段。

用户只指定 MiMo 又要求整段场景时，先说明已确定的语音部分与尚缺的音效工具；未授权时不要自动指定 Seed Audio。用户已说“其余工具你选”时可核验后继续选择，无需再次询问许可。
