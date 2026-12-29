# 规夏 GuīXià 开发规范

本目录存放规范的编辑源，可能包含未发布的修订。采用开发规范时查[开发规范清单](../latest/manifest.json)，采用专项规范及配套 Skill 时查[专项清单](special/manifest.json)。各项目保留自己的技术栈、品牌、目录和发布方式。

| 我想做什么 | 从哪里开始 |
| --- | --- |
| 让 Agent 为当前项目首次接入规夏 | [首次接入模板](templates/adoption-prompt.md) · [一条指令接入](../README.md#在其他项目中采用) · [验证接入](adoption.md#验证接入) |
| 编写或精简 `AGENTS.md` | [哪些规则留在入口](project-standard.md#编写和维护-agentsmd) · [进入 Skill](skill-maintenance.md#从项目入口进入-skill) · [复验方法](adoption.md#调整入口后怎样复验) · [印夏与养夏案例](validation/adoption-cases.md#精简入口后的业务试读) |
| 维护规夏规范、跨 Agent 审查文档 | [项目规范与跨 Agent 文档约定](project-standard.md) · [审查判定](project-standard.md#文档维护与审查判定) |
| 了解改动、审查、验证和交付怎么做 | [开发流程](development-workflow.md) |
| 安排并行工作、接手任务或整合结果 | [Agent 协作与交接](agent-collaboration.md) |
| 核查待提交内容、推送范围与实际结果 | [Git 提交与推送](git-workflow.md) |
| 验证协作与 Git 交付判断 | [隔离案例](validation/agent-git-cases.md) |
| 确定展示名、仓库名和程序标识，核对 GitHub 简介 | [项目命名](project-naming.md) · [兼容拼音](project-naming.md#兼容拼音) · [GitHub About](project-naming.md#github-about) |
| 为项目、模板或实际成果编号 | [版本号规范](project-versioning.md) · [试读样例](validation/versioning.md#试读样例) |
| 核对个人署名、正文间距或历史引文 | [个人署名](personal-attribution.md) |
| 编写或审查 README，定位生成内容的修改来源 | [README 规范](project-readme.md) · [维护方式](project-readme.md#维护方式与生成来源) · [许可顺序](project-readme.md#许可提示与完整声明) |
| 生成或更新首页 | [写入保护](project-readme.md#自动生成前的写入保护) · [多个工具协作](project-readme.md#多个工具协作) · [离线生成](adoption.md#离线生成与规范核对) |
| 修改或复用规夏里的 Skills | [Skill 维护](skill-maintenance.md) · [选择与按需读取案例](validation/skill-cases.md) |
| 给个人短剧、随拍、口播或切片安排观众提示 | [通用内容提示标识显示规范](special/video-notice/README.md) · [配套 Skill](../skills/apply-video-notice-standard/SKILL.md) |
| 检查不同 Agent 是否读到并执行规夏 | [试跑样例与判定表](validation/cross-agent-trial.md) |
| 复测生成协作、许可布局、署名和只读判定 | [文档审查验收案例](validation/document-review-cases.md) |
| 查展示名、配套仓库和项目关系 | [项目登记](../registry/README.md) · [角色与关系](project-index.md#角色与关系) |
| 按实际目录查找本机关联项目 | [本机私有项目表](../tools/README.md#本机私有项目表) · [让创作助手按需查询](../tools/README.md#让创作助手按需查询) |
| 检查仓库或准备规范发布 | [维护工具](../tools/README.md) |
| 单独交付或引用专项应用规范及配套 Skill | [专项清单与按需获取](special/README.md) · [交付指南](special-release.md) · [联验记录](validation/special-index.md) |
| 验证按需读取和多仓接入 | [分流与交接案例](validation/adoption-cases.md) · [规夏本仓接入](validation/self-adoption.md) |

## 怎样读规则

**必须**和**建议**表示要求的级别。采用的必须项用于验收，建议项按实际收益选择。示例只说明一种做法。按[审查判定](project-standard.md#文档维护与审查判定)分别记录通过、不通过、待确认或不适用。

## 其他项目怎么采用

先选任务和版本方式，通常在目标项目已有的 `AGENTS.md` 写明触发条件和读取入口。[接入指南](adoption.md) · [README 接入示例](adoption.md#只接入-readme-规范) · [受限仓库接入](adoption.md#无法新增-agentsmd-时)

## 发布最新规范

候选版从固定提交试读。参见[发布步骤与校验命令](../tools/README.md#准备规范发布)。

## 验收与归档

`validation/` 保留可复测的案例和本仓当前接入记录。结项的变更单和试跑报告随 Git 提交归档。移出前先核对原件可恢复，并更新引用。

[查看 1.1.0 及此前的验收记录](https://github.com/XiaTian-X/GuiXia/tree/2a5742e4364e69c48b7eff47af23b295a8f6fd9e/docs/validation)
