# 规夏 GuīXià 开发约定

规夏维护可复用的项目开发规范和 Skills。业务代码、业务项目决策及其专用配置留在各自项目。

## 本仓采用规夏

- 本仓 ID 为 `guixia`，跟随 `XiaTian-X/GuiXia` 的 **`1.x` 正式版**。只取下表中任务触发的条目。未命中时跳过清单和正文，例如仅查启动命令或提交历史、只读分析无关代码、用已确认输入离线重建。
- 每次任务首次触发时读取一次 [GitHub 正式清单](https://raw.githubusercontent.com/XiaTian-X/GuiXia/main/latest/manifest.json)。只接受四字段无重复的非空清单。`version` 须为主版本 1 的三段十进制正式号，各段无前导零。`released_at` 须为不晚于北京时间今天的有效日期 `YYYY-MM-DD`。`source_commit` 须为 40 位小写十六进制。
- 按表中原路径用 `git cat-file blob <source_commit>:<原路径>` 取原始字节。本地缺对象时可读 `https://raw.githubusercontent.com/XiaTian-X/GuiXia/{source_commit}/{原路径}`。`files` 按规范和模板原路径登记 64 位小写十六进制 SHA-256，逐项核对原始字节后使用。各项独立触发，同时命中时共用一份清单。交接或扩围时沿用同一清单和提交，只补读新触发的条目。报告实际版本及完整提交。
- 主版本越界时提示评估迁移。清单无效、越界、缺项、摘要不符或无法核实时，相关符合性记「待确认」，不得自行改读工作稿、候选或缓存。仅在维护者已确认固定回退时，整次按该提交重核并说明原因。明确指定的候选试读直接按对应提交和候选摘要核验。

## 按任务读取

| 触发条件 | 规范原路径 |
| --- | --- |
| 实施前按风险分档 | `docs/development-workflow.md`，普通及高风险改动另取 `docs/templates/change-brief.md` |
| 任务分工、交接、成果整合或独立复审 | `docs/agent-collaboration.md` |
| 准备、审查或执行 Git 提交与推送，或核验提交结果、远端交付 | `docs/git-workflow.md` |
| 编写或审查展示名、品牌图替代文本、GitHub About，或更新登记 | `docs/project-naming.md`。另从同一源提交取 `registry/projects.toml`，按仓库地址核对 `projects.guixia` 和所需关联项。登记独立于清单，身份或条目未确认时单列「待确认」 |
| 制定、分配或审查发布版本号 | `docs/project-versioning.md` |
| 编写、修改或审查个人署名 | `docs/personal-attribution.md` |
| 编写、修改或审查根目录 README，或通过配置、模板、生成逻辑改变首页内容 | `docs/project-readme.md` |
| 新增、修改或同步 Skill | `docs/skill-maintenance.md` |
| 接入或验证规夏规范 | `docs/adoption.md` |
| 维护规夏规范、跨 Agent 编写文档或汇总跨主题审查结果 | `docs/project-standard.md` |

## 维护与交付

- 先确认范围、现状及验收方式。只做调研、方案讨论或审查时不修改目标项目。保留已有修改，不做无关重构。
- 修订规范时编辑工作区 `docs/` 源文，将本次拟改规则与已采用的正式依据分开。发布、回退时按目标提交核对副本，禁止用本地待发布清单替换本次采用依据。
- 更新登记查[登记与核对](registry/README.md#登记与核对)，检查仓库或准备发布查[维护工具与发布步骤](tools/README.md)。按需查看[文档索引](docs/README.md)和[本仓接入验收](docs/validation/self-adoption.md)。本文件只放入口与执行约定。
- 按实际入口验证改动，检查文档链接和示例。Skill 改动另查引用、触发边界和受影响的旧流程。如实区分已验证、未验证和不适用。发布、同步到安装版、重命名已有项目或迁移外部标识应另有明确授权。
