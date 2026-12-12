# 规夏 GuīXià 开发规范

规夏集中维护项目共用的规范和技能。各项目保留自己的技术栈、品牌、目录和发布方式。

| 我想做什么 | 从哪里开始 |
| --- | --- |
| 维护规夏规范、跨 Agent 生成或审查文档 | [项目规范与跨 Agent 文档约定](project-standard.md) |
| 了解改动、审查、验证和交付怎么做 | [开发流程](development-workflow.md) |
| 确定展示名、仓库名和程序标识，核对 GitHub 简介 | [项目命名](project-naming.md) · [GitHub About](project-naming.md#github-about) |
| 核对个人署名、正文间距或历史引文 | [个人署名](personal-attribution.md) |
| 写一份能让读者马上上手的 README | [README 规范](project-readme.md) |
| 修改或复用规夏里的 Skills | [Skill 维护](skill-maintenance.md) |
| 检查不同 Agent 是否读到并执行规夏 | [试跑样例与判定表](validation/cross-agent-trial.md) |
| 查展示名、配套仓库和项目关系 | [项目登记](../registry/README.md) · [角色与关系](project-index.md#角色与关系) |
| 检查仓库或准备规范发布 | [维护工具](../tools/README.md) |
| 查看按需读取的实测情况 | [幕夏隔离试跑](validation/muxia-readme.md) |

## 怎样读规则

- **必须**：采用该规范后，适用时要满足；未满足时记录差异或经确认的例外。
- **建议**：有明确收益时采用；不符合不等于失败。
- **不适用**：规则依赖的场景不存在，例如纯文档项目无需启动命令。审查时写清原因。
- **待确认**：缺少证据，暂不判断为通过或不通过。示例是示例，不是默认值。

## 其他项目怎么采用

先选任务和版本方式，核对真实入口，再把已确认的触发条件写入项目自身的开发约定。 [接入指南](adoption.md) · [README 接入示例](adoption.md#只接入-readme-规范)

## 发布最新规范

编辑源在本目录，已发布副本保留在仓库根目录的 `latest/` 中。 [发布步骤与校验命令](../tools/README.md#准备规范发布)
