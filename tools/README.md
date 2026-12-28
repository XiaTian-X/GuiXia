# 维护规夏

在规夏仓库根目录使用 Git 和 Python 3.11 或更高版本。工具只使用标准库。校验发布需要本地 Git 历史包含源提交。

## 日常检查

```sh
python3 tools/check_registry.py
python3 tools/check_registry.py --readme guixia README.md
python3 tools/check_links.py
python3 tools/check_briefs.py
python3 tools/check_latest.py
```

- 登记工具默认核对工作区的[项目数据和生成索引](../registry/README.md)，检查角色、关系和目标 ID。修改登记后按[更新登记索引](#更新登记索引)操作。回查历史时加 `--source` 和完整提交哈希，按该提交的登记核对表格内容，允许不同版本的索引说明文字有差异。
- 核对外部 README 时传入本仓 ID 和文件路径。配套仓的一级标题按本仓名称检查，显式登记共用标识时另查关联项目的名称。工具只读目标文件，用 NFC 比较页首标题和可识别的品牌图名称，保留空白差异。正文中的多品牌清单、生成来源、信息顺序和许可范围仍按 [README 规范](../docs/project-readme.md)复核。修改名称比较逻辑后可运行 `python3 -B tools/test_registry.py`。
- 链接工具检查公开目录中的相对链接和标题锚点，覆盖仓库使用的行内链接、引用定义和常见 HTML 链接。外部网址和具体业务事实由维护者核实。
- 改动 Skill 或变更单时，按下节核对对应结果。链接和变更单工具默认检查工作区，含未忽略的新文件。加 `--staged` 时只读暂存区。
- 发布工具默认检查工作区。初始的空清单表示尚无发布，命令会明确报告这一状态。正式发布校验加 `--release`，空清单会失败。运行 `python3 -B tools/test_publish.py` 可在无远端的临时仓库复测发布和回退。

## Skill 与变更单检查

**Skill 入口**　`check_links.py` 核对各公开包的名称、非空描述与正文、默认提示引用、图标和文档中的脚本路径。包内 `references/` 下的 Markdown 应能从主入口沿仓内链接到达，允许经其他专题转入。行内代码中明确写出的 `references/文件名.md` 也核对文件存在。检查针对本仓写法，支持单行及块式描述，不代替完整 YAML 解析或客户端试跑。

**变更单**　`check_briefs.py` 核对[模板](../docs/templates/change-brief.md)和 `docs/validation/` 中一级标题含「变更单」或有「现状与目标」二级标题的记录。按本仓模板检查列表字段、验收节第一张表的四列、级别、状态和后续说明。高风险补充段存在时查五个字段。已知高风险的单份输入可强制要求该段。工具不自行分档，不判断证据是否充分，也不把结构正确当作验收通过。

```sh
python3 -B tools/check_links.py --skill-catalog
python3 -B tools/check_briefs.py --stdin < docs/validation/self-adoption.md
git show 2a5742e4364e69c48b7eff47af23b295a8f6fd9e:docs/validation/release-readiness.md | python3 -B tools/check_briefs.py --stdin --high-risk
python3 -B -m unittest discover -s tools -p 'test_*.py'
```

`--skill-catalog` 按 ID 排序输出名称和描述，可用作[对照案例](../docs/validation/skill-cases.md)的选择输入。对照时在两个隔离目录放入各自版本的选项，正文试读再放入对应公开包。不给待测会话判定表或上次输出。

`git show` 示例复查归档的首发变更单，需要本地有 `1.1.0` 的发布提交。上述工具都不调用模型。

## 更新登记索引

`--write` 会整页覆盖 `registry/README.md`，不会自动判断手改是否应保留。按[写入保护](../docs/project-readme.md#自动生成前的写入保护)先核对现文件。常规更新可在本地完成。

1. 修改登记前运行 `python3 -B tools/check_registry.py`，确认索引与来源一致。若已修改来源，另用已核实的提交或原输入确认上次生成结果。
2. 用 `git diff HEAD -- registry/README.md` 核对暂存和未暂存改动的合并结果，另用 `git diff --cached -- registry/README.md` 检查单独暂存的内容。遇到无法解释的差异，先保留现场，在隔离副本中预览。
3. 确认预期差异只来自本次来源变化、目标未被另行改动后，运行 `python3 -B tools/check_registry.py --write`。检查差异并重复运行校验。索引已一致时无需重写。

## 专项应用规范与配套 Skill

[专项交付指南](../docs/special-release.md)介绍如何用 [special_release.py](special_release.py) 构建规范和固定版本的 Skill。[专项清单与按需获取](../docs/special/README.md)介绍如何用 [special_index.py](special_index.py) 登记、更新、回退和取用。日常检查运行 `python3 -B tools/special_index.py check --index docs/special/manifest.json --repo .`。正式入口可以为空，准备实际交付时增加 `--nonempty` 及 `--previous 上次核实的清单`。通用开发规范沿用下节流程。

## 准备规范发布

### 固定候选

1. 按[版本号规范](../docs/project-versioning.md#候选返工与转正式)核对目标版本、范围和本地及远端标签。候选仅供试读，保留当前正式入口。首发之前，`version`、`released_at`、`source_commit` 均为 `null`，`files` 为 `{}`。旧两字段格式仅兼容空清单。
2. 先定稿源码、入口、发布工具和验收记录。运行日常检查及发布回归测试。核对 Git 候选文件及许可范围，按[许可同步与归档核验](#许可同步与归档核验)完成候选归档核验。经独立复审并取得授权后，提交源码，记为 A。
3. 使用附注标签固定候选，例如 `standards/v1.0.0-rc.1` 指向 A。在标签说明中逐行记录候选文件，每行按「64 位小写 SHA-256、两个半角空格、原路径」填写，以 A 的原始 Git 对象计算。说明里保留试读范围和已知限制。需要重新冻结时使用新候选号。
4. 推送后核对远端标签指向的完整提交及每份文件摘要。让试点项目以同一 A 读取所需规范，涉及命名登记时从 A 读取登记。记录试读结果、阻塞项及处理决定。不得把未通过的候选写入正式入口。

### 生成正式副本

确认候选通过本次验收，核对授权范围。下例在仓库根目录使用 Bash，演示首版九份材料。路径参数是完整集合，下一版仍需包含沿用的文件和全部依赖。

```bash
candidate=1.0.0-rc.1
source_commit=$(git rev-parse --verify "refs/tags/standards/v${candidate}^{commit}")
release_day=$(TZ=Asia/Shanghai date +%F)
files=(docs/{project-naming,project-versioning,personal-attribution,project-readme,adoption,project-standard,development-workflow,skill-maintenance}.md docs/templates/change-brief.md)
args=(--source "$source_commit" --version "${candidate%-rc.*}" --released-at "$release_day")
python3 -B tools/check_registry.py --source "$source_commit"
python3 -B tools/publish.py "${args[@]}" "${files[@]}"
```

核对预览的版本、日期、来源和路径后，在同一会话按相同参数写入。撤下原有条目需另加 `--allow-remove`。工具会先检查旧副本，最后写清单。它不会创建提交、标签或更新许可表。

```bash
python3 -B tools/publish.py "${args[@]}" --write "${files[@]}"
python3 -B tools/check_latest.py --release
```

正式号限定为三段十进制版本，日期使用北京时间 `YYYY-MM-DD`。重复生成必须与原清单四个字段完全一致。新发布按数字段升版，发布日期不得倒退。工具检查本地历史和同名正式标签，仍需维护者确认远端占号、首次交付日期和审批记录。

若首次交付前跨日，先核实远端是否已经生效。尚未交付时，在干净的发布前基线上按实际发布日重新准备并复核全部差异，勿直接改摘要。已交付的重试或补验保留原日期。

### 许可同步与归档核验

候选和正式交付分别执行。使用可信安装版的 `yunxia` Skill，令 `YUNXIA_ENGINE` 指向该安装目录内的 `scripts/yunxia.py`。只有维护者执行交付核验时需要此工具。下游取用规范无需安装它。

1. 对照已有授权表和本次交付文件。候选核对源码和入口，转正式时另核 `latest/manifest.json` 及所有新增、变动和撤下的副本。正文相同也要核对各交付路径。保留独立许可、排除项及历史依据。
2. 按已确认的授权范围更新采用单元、扫描并预览。遵循允夏的范围确认和重新生成流程，变动范围缺少依据时停在这里。只从授权材料生成公开声明，禁止直接改写表内摘要。发布清单仅记录规范与模板的摘要，避免与范围表相互引用。
3. 只暂存本次审定文件，检查完整差异和新增路径，排除私有采用记录、凭证和本地产物。运行下列核验。候选使用前三条，转正式还须执行后两条。

```bash
git diff --cached --check
python3 -B tools/check_links.py --staged
python3 -B tools/check_delivery.py --staged --engine "$YUNXIA_ENGINE"
python3 -B tools/check_latest.py --staged --release
python3 -B tools/check_delivery.py --staged --engine "$YUNXIA_ENGINE" --candidate "$candidate"
```

`check_latest.py` 单独验证规范副本与来源。`check_delivery.py` 另对暂存树的临时 Git 归档执行允夏 `verify-all`，要求全部单元就绪。指定候选号时，还会将标签、目标版本、源提交、路径和摘要与正式清单核对。核验失败时保留现场，先处理差异。结构通过不能代替对权属、许可兼容性和发布决定的复核。

### 对外发布

按[高风险执行前停线](../docs/development-workflow.md#高风险执行前停线)完成独立复审，确认恢复演练、试点结果和本次发布授权。正式副本、清单和对应的范围表单独提交为 B。提交后去掉上例的 `--staged` 再验，确认 `git rev-parse 'HEAD^{tree}'` 与审定的 Git 树相同。

正式标签如 `standards/v1.0.0` 指向 B，清单仍指向 A。经授权推送后，从实际渠道读回标签、清单和 A 的正文，核对版本、日期、原路径和摘要。未核实交付结果时保留证据，先查渠道，不能以本地校验代替对外发布。

## 回退与恢复

1. **选择恢复点。** 首发前没有可重新生成的规范集合。核实 B 为独立发布提交，以 B 的父提交为恢复点。已有正式版时，选择此前核验过的发布提交，沿用原日期、原来源和原文件。先检查本地和远端状态，存在未提交工作、后续独立修改或范围冲突时先核对影响。
2. **仅恢复规范入口。** 经确认后，在干净分支上将 `restore_commit` 设为已核实的完整恢复点哈希，执行 `git restore --source="$restore_commit" --staged --worktree -- latest/`。保留当前受允夏管理的声明，直接还原旧许可表会使本地生成记录与文件不符。首发回退后普通清单检查应通过，`--release` 应拒绝空清单。
3. **重新核验。** 按恢复后的实际文件调整采用范围，按既有依据核对或补充授权，重新生成范围表后再暂存。按上节检查清单、链接及归档。核验失败时保留现场，事务中断按允夏的恢复流程处理。经独立复核和授权后以新提交回退，推送后按实际入口复验。禁止移动或复用旧标签，保留已交付的历史版本及授权记录。

## 发布范围

可选正文位于 `docs/`，模板位于 `docs/templates/`。从选定提交逐字节生成 `latest/docs/`。链接到的相对文件也必须列入同一次发布。例如发布开发流程时需要同时列出 `docs/development-workflow.md` 和 `docs/templates/change-brief.md`。命令遇到缺失文件或锚点时会报告引用位置。

文档总索引、项目索引、试跑记录、维护工具、登记表和 Skill 分别从各自的入口维护。规范清单只列正文和模板。使用方按[接入指南](../docs/adoption.md)决定何时取用规范、核对登记或采用固定版本。
