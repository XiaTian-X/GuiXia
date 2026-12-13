# 规夏 GuīXià 开发约定

规夏维护可复用的项目开发规范和 Skills。业务代码、业务项目决策及其专用配置留在各自项目。

## 开始前

- 先按任务读取下列规范；需要实施时，按 [开发流程](docs/development-workflow.md#按风险分档) 分档。需要查其他规范时再打开 [文档索引](docs/README.md)。只做调研、方案讨论或审查时，不修改目标项目。
- 先确认改动范围、现状和验收方式。保留已有修改，不借机做无关重构。
- 本文件只放工作入口和执行约定。通用规则改在 `docs/`，同一规则不在多个文件重复维护。

## 按任务读取

| 任务 | 必读 |
| --- | --- |
| 编写或审查项目名称、GitHub About，或更新登记 | [项目命名](docs/project-naming.md) · [登记与核对](registry/README.md#登记与核对) |
| 制定、分配或审查发布版本号 | [版本号规范](docs/project-versioning.md) |
| 编写、修改或审查个人署名 | [个人署名](docs/personal-attribution.md) |
| 编写或审查 README，或通过配置、模板改变首页内容 | [README 规范](docs/project-readme.md) |
| 新增、修改或同步 Skill | [Skill 维护](docs/skill-maintenance.md) |
| 在其他项目采用规夏 | [接入指南](docs/adoption.md) |
| 检查仓库或准备规范发布 | [维护工具与发布步骤](tools/README.md) |
| 维护规夏规范、跨 Agent 编写文档或汇总跨主题审查结果 | [项目规范与跨 Agent 文档约定](docs/project-standard.md) |

## 交付前

- 按实际入口验证改动，检查文档链接和示例。Skill 改动还要检查引用、触发边界和受影响的旧流程。
- 如实区分已验证、未验证和不适用。发布、同步到安装版、重命名已有项目或迁移外部标识应另有明确授权。
