# 通用内容提示标识显示规范

个人创作者版 · 规范 `0.1.0` · 配套 Skill `0.1.0` · 开发期请按确切版本取用

能不能保留原片？需要加一句话时，放在哪里才不打断故事？从观众第一次看到这条视频的地方开始判断。

**[打开快速使用指南](standard.md#start)　·　[查看八项自检](standard.md#check)　·　[阅读完整规范](standard.md)**

| 手头有什么 | 可以直接从哪里开始 |
| --- | --- |
| 手机随拍或已有成片 | [没有时间线时如何自检](standard.md#start) · [最低复核](standard.md#minimum) · [发布前后](standard.md#release-check) |
| 一段口播稿、AI 生成或重绘的素材 | [实际采用的表达](standard.md#ai-boundaries) · [只用 AI 制作提示](standard.md#extra) |
| 剧本或系列短片 | [从剧本到成片](standard.md#script-example) · [复用与逐集检查](standard.md#series-reuse) |
| 已有题材说明，担心再提醒会剧透 | [哪些需要再说](standard.md#repeat) · [频率与最小剧透](standard.md#rule-cadence) |
| 道具、画面文字或动态图标 | [剧情融合](standard.md#style) · [AR 式呈现](standard.md#ar) · [运动与遮挡](standard.md#ar-reading) |
| 需要对照的例子 | [六类创作场景](standard.md#by-type) · [改一句片尾文案](standard.md#review-example) |

## 想让 AI 帮忙

可把[正文](standard.md)和本次愿意提供的材料交给 AI，或使用[配套 Skill](../../../skills/apply-video-notice-standard/SKILL.md)。例如可以这样问。

> 我提供了自己的经历，AI 整理成口播稿，还没录音。请判断需要说明哪些来源，给我一句能直接使用的文案，再列出成片时才需要核对的事项。

材料只有文字时，先核对文意和来源。音轨、字幕和平台实际显示要等拿到对应版本才能确认。无需新建项目或提供历史记录。

## 用自己的工具读取

[结构化规则](standard.json) · [只读脚本](reader.py) · [参数、示例与恢复方法](standard.md#tools)

从当前目录运行，使用 Python 3.11 以上版本和标准库。可以先列目录，也可以直接查一条。

```sh
python3 -B reader.py --catalog
python3 -B reader.py --id ai-role.narration --level core
python3 -B reader.py --stage final --facts '{"sensory":true}' --level core
```

脚本只处理本次输入。它不会扫描作品、实测视频或保存核查历史。日常自检、必要的专项和完整验证按任务选择。规则读取量与修改影响范围分别判断。

在独立入口和 Skill 之间切换时，查询正文统一显式指定 `--level core`。局部结果按 [required_followups](standard.md#conditions) 补读所列条款，另核事实和证据。独立作品不填集号，遇到身份冲突先核实再查。遇到 [missing_identity](standard.md#tool-receipts) 时先查清作品和集号，不覆盖已有记录。

## 创作与转载

本版[规范](standard.md#license)和[配套 Skill](../../../skills/apply-video-notice-standard/SKILL.md#许可与署名)分别随附许可说明。按方法自行或借助 AI 独立创作的视频可用于商业项目。使用方法本身无须给成片加规夏署名或图标。转发资料、软件，或复制改编受保护的示例表达时，按对应许可保留适用声明。示例没有额外的免声明授权。本包不附片内图标。

## 维护与复验

调整条文只编辑 [standard.json](standard.json)。阅读稿由 `reader.py --render` 生成，用 `reader.py --check` 校对。Skill 中的三件随包文件从已验规范包装入，勿直接改副本。变更时复核原件，再更新[规范配方](plans/standard.json)与 [Skill 配方](plans/skill.json)的版本和摘要。

[独立构建与核验](../../special-release.md) · [本轮验收](../../validation/video-notice-r8.md) · [离线回归](../../../tools/test_video_notice.py)
