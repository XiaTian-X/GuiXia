<div align="center">

<img src="https://raw.githubusercontent.com/XiaTian-X/xia-logo/main/guixia/latest/guixia-primary-latest.svg" alt="规夏 GuīXià" width="360">

# 规夏 GuīXià

为项目维护者和 Agent 提供可按需采用的开发规范、文档模板与创作 Skills。

[规范发布状态](latest/README.md) · [查看发布清单](latest/manifest.json)

[快速开始](#快速开始) · [项目接入](#在其他项目中采用) · [规范索引](#规范索引) · [Skills](#skills) · [开发与维护](#开发与维护) · [许可与署名](#许可与署名)

</div>

## 快速开始

**先做一次 README 审查。** 打开[当前源码中的 README 规范](docs/project-readme.md)，沿着目标项目的首页找到第一条可用路径。比如，第一次运行工具前需要安装依赖，就检查读者能否在运行命令之前看到安装步骤。

也可以把规范和待审查的 README 一起交给 Agent，发送下面这段话。

> 请按随附的规夏 README 规范做只读审查。先说明读者能完成的第一件事，再逐项列出规则、位置、证据、判定和建议。区分必须项与建议项。若页面由工具生成，请指出应修改的来源，无法确认的部分标为待确认。

## 在其他项目中采用

**首次接入**　把下面的指令连同链接发给目标项目的 Agent。它会读取[首次接入模板](docs/templates/adoption-prompt.md)，按需核对正式规范。示例只接入 README 规范，可按需更换采用范围。

```text
请按以下模板为当前项目首次接入规夏。只采用 README 规范，跟随 1.x 正式版。
遵守本仓约定，隔离试跑通过后只更新本仓 Agent 入口，不提交、不推送。
https://raw.githubusercontent.com/XiaTian-X/GuiXia/main/docs/templates/adoption-prompt.md
```

接入后，Agent 按项目入口中的触发条件读取规范。例如，修改首页或改变首页内容的生成模板时读取 README 规范，仅查启动命令时跳过。其他[版本方式](docs/adoption.md#选择版本)可按接入指南配置，试用候选版时固定到已核对的 Git 提交。

主项目和配套仓库各自选择采用范围。核对名称时，先在[项目登记](registry/README.md)找到本仓，再按需查关联项目。例如，读者可以在 [养夏 YǎngXià](https://github.com/XiaTian-X/YangXia) 了解系统用法，也可以直接在[养夏计划模板](https://github.com/XiaTian-X/YangXia-templates)中选取计划。

[接入示例](docs/adoption.md#只接入-readme-规范) · [受限仓库接入](docs/adoption.md#无法新增-agentsmd-时) · [主项目与配套项目](docs/project-readme.md#主项目与配套项目) · [最新发布规范](latest/)

## 规范索引

下表链接指向编辑源，可能包含尚未发布的修订。采用正式规范时，请按[发布清单](latest/manifest.json)核对版本和文件。

| 要做什么 | 规范或模板 |
| --- | --- |
| 确定项目展示名和机器标识 | [项目命名](docs/project-naming.md) · [名称间距](docs/project-naming.md#项目名称前后的间距) · [登记规则](docs/project-index.md) |
| 为项目、模板或实际成果选择版本号 | [版本号规范](docs/project-versioning.md) · [发布与审查](docs/project-versioning.md#发布与审查) |
| 规范个人署名和前后空格 | [个人署名](docs/personal-attribution.md) · [历史原文与审查](docs/personal-attribution.md#历史原文与审查) |
| 编写或审查 README | [信息展示顺序](docs/project-readme.md#信息展示顺序) · [维护方式与生成来源](docs/project-readme.md#维护方式与生成来源) · [交付前核对](docs/project-readme.md#交付前核对) |
| 评估改动、审查与验收 | [开发流程](docs/development-workflow.md) · [变更单模板](docs/templates/change-brief.md) |
| 分工、交接与整合 | [Agent 协作与交接](docs/agent-collaboration.md)（工作稿） |
| 审查提交范围、推送与远端核验 | [Git 提交与推送](docs/git-workflow.md)（工作稿） |
| 用不同 Agent 交接或审查文档 | [跨 Agent 文档约定](docs/project-standard.md) · [审查判定](docs/project-standard.md#文档维护与审查判定) · [试跑与判定表](docs/validation/cross-agent-trial.md) |
| 开发或维护 Skill | [Skill 维护](docs/skill-maintenance.md) |

[完整规范索引](docs/README.md)

## Skills

从各项的 `SKILL.md` 查看适用情形和依赖。需要安装时，按宿主要求使用所选版本的完整目录。安装和升级由使用方单独执行。

| 任务 | Skill 入口 |
| --- | --- |
| 编写图片与动图生成提示词 | [图片提示词](skills/craft-image-prompts/SKILL.md) |
| 编写视频生成提示词 | [视频提示词](skills/craft-video-prompts/SKILL.md) |
| 编写音乐、配乐和音乐性提示音 | [音乐提示词](skills/craft-music-prompts/SKILL.md) |
| 编写旁白、对白和音效提示词 | [语音与音效提示词](skills/craft-audio-prompts/SKILL.md) |
| 起草、修改和审查平台文案 | [平台文案](skills/craft-platform-copy/SKILL.md) |
| 管理自媒体账号、协作与排程 | [自媒体运营](skills/manage-media-operations/SKILL.md) |
| 从参考素材提取和应用设计规则 | [Design DNA](skills/design-dna/SKILL.md) |

## 开发与维护

维护规夏时，先按 [Agent 开发入口](AGENTS.md) 选择任务。使用 Git 和 Python 3.11 或更高版本，在仓库根目录按需核对登记表、首页名称、内部链接、Skill 入口和变更单结构。

```sh
python3 tools/check_registry.py
python3 tools/check_registry.py --readme guixia README.md
python3 tools/check_links.py
python3 tools/check_briefs.py
```

[维护工具与发布步骤](tools/README.md) · [按需读取试跑记录](docs/validation/muxia-readme.md)

## 许可与署名

夏 Xià 对[授权范围表](PROJECT-RIGHTS.md)中选定的原创部分采用[《允夏宽松许可证》`2026.12.12`](LICENSE.md)。接收者可在该范围内完整选用本版或同一协议的任一后续正式版。

- **Design DNA**　该 Skill 随附 MIT 许可，版权署名为 `Copyright (c) 2026 the design-dna authors`。[许可原文](skills/design-dna/LICENSE)
- **页首标识**　[规夏 r1 图样](https://github.com/XiaTian-X/xia-logo/blob/6156595e5b722fb5307e733b2fd55d980b73316f/guixia/releases/r1/layouts/primary.svg)署名为 夏 Xià，适用[《允夏品牌标识展示许可证》`2026.12.12`](https://github.com/XiaTian-X/xia-logo/blob/bf4b947a81aa528db1d85ff9a469ea1c0b824e30/LICENSE.md)。根据[使用声明](https://github.com/XiaTian-X/xia-logo/blob/bf4b947a81aa528db1d85ff9a469ea1c0b824e30/README.md#使用声明)，接收者可在图样授权范围内完整选用本版或同一协议的任一后续正式版。
- **其他材料**　除 Design DNA 外，六个 Skill 的 `assets/icon.svg` 不在本次授权范围内。第三方材料和引文沿用各自的许可及署名要求。另见[第三方与保留声明](THIRD-PARTY.md)。
