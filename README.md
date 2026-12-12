<div align="center">

<img src="https://raw.githubusercontent.com/XiaTian-X/xia-logo/main/guixia/latest/guixia-primary-latest.svg" alt="规夏 GuīXià" width="360">

# 规夏 GuīXià

供项目维护者和 Agent 按需采用的开发规范、文档模板与 Skills

<sub>公开试用</sub>

**目录** · [快速开始](#快速开始) · [规范索引](#规范索引) · [Skills](#skills) · [在其他项目中采用](#在其他项目中采用)

</div>

## 快速开始

从下方[规范索引](#规范索引)选一条与你的任务有关的规则。例如，审查项目 README 时，打开[README 规范](docs/project-readme.md)，逐项核对项目用途、第一条上手路径和使用边界。

## 规范索引

| 要做什么 | 规范或模板 |
| --- | --- |
| 确定项目展示名和机器标识 | [项目命名](docs/project-naming.md) · [项目登记](registry/README.md) |
| 编写或审查 README | [README 规范](docs/project-readme.md) |
| 评估改动、审查与验收 | [开发流程](docs/development-workflow.md) · [变更单模板](docs/templates/change-brief.md) |
| 用不同 Agent 交接或审查文档 | [跨 Agent 文档约定](docs/project-standard.md) · [试跑与判定表](docs/validation/cross-agent-trial.md) |
| 开发或维护 Skill | [Skill 维护](docs/skill-maintenance.md) |

[完整规范索引](docs/README.md) · [规夏仓库的 Agent 开发入口](AGENTS.md)

## Skills

| 任务 | Skill 入口 |
| --- | --- |
| 编写图片与动图生成提示词 | [图片提示词](skills/craft-image-prompts/SKILL.md) |
| 编写视频生成提示词 | [视频提示词](skills/craft-video-prompts/SKILL.md) |
| 编写音乐、配乐和音乐性提示音 | [音乐提示词](skills/craft-music-prompts/SKILL.md) |
| 编写旁白、对白和音效提示词 | [语音与音效提示词](skills/craft-audio-prompts/SKILL.md) |
| 起草、修改和审查平台文案 | [平台文案](skills/craft-platform-copy/SKILL.md) |
| 管理自媒体账号、协作与排程 | [自媒体运营](skills/manage-media-operations/SKILL.md) |
| 从参考素材提取和应用设计规则 | [Design DNA](skills/design-dna/SKILL.md) |

打开所选 Skill 的 `SKILL.md` 查看适用情形和依赖。安装与同步在实际使用的宿主中另行处理。

## 在其他项目中采用

先选一项规范做只读审查。例如，只在编写或审查根目录 README 时读取对应规则。项目可以跟随已发布的规范，也可以固定在一个 Git 提交。发布清单为空时可用固定提交试用。

[接入示例](docs/adoption.md#只接入-readme-规范) · [最新发布规范](latest/) · [项目登记](registry/README.md) · [维护工具](tools/README.md)
