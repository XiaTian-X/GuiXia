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

## 本机私有项目表

[登记工具](local_projects.py)只维护当前用户的 `~/.xia/projects.json`。目录、原生 ID、项目名、备注和查询结果都留在本机，与[公开登记](../registry/README.md)分开。每个实际项目目录一行，同一系列的各集和同一设计的各稿留在所属项目。每对关联只保存一次，可双向查询。

运行 `python3 -B tools/local_projects.py [--lock-timeout 秒] 子命令`。使用支持目录锁和原子替换的本地 POSIX 文件系统。锁最多等 2 秒，可在子命令前调整，0 表示只尝试一次。调用方另给整个子进程设置超时，覆盖文件系统等待。Windows 暂不支持本表，不影响其他检查的测试发现。

### 让创作助手按需查询

当本次任务依赖另一项目的现行原件、规格、选用状态或交接要求时，由创作入口主动核对。即使用户没有说出另一系统的名字，也应根据实际需要判断。仅改本地文稿、设计或独立检查手头文件时不读查询配置和登记表。需要核实的事实已经具备且仍适用时，不重复查询。

由本人核准一次，在当前用户的 `~/.xia/project-query.json` 保存下列四项。文件用 UTF-8 JSON 对象，不接受重复键和额外字段。这是本机创作入口的只读约定，登记工具本身不读取它。

| 字段 | 取值 |
| --- | --- |
| `schema` | 整数 `1` |
| `tool` | 经核准的规夏 `tools/local_projects.py` 的物理绝对路径 |
| `sha256` | 上述已核准版本的原始文件摘要，64 位小写十六进制 |
| `systems` | 本期为 `["muxia", "yinxia"]`，顺序不限，限两者互查 |

首次启用时从可信的规夏源提交逐字节核对脚本，再独占创建配置并回读。目录 `0700`，文件 `0600`，只归本人使用。配置不保存项目地址、登记 ID 或创作资料。工具迁址或内容更新须另核实际来源和文件摘要。停用互查时撤下本配置，保留原登记和个人创作设置。

1. **核对入口**　只从上述位置取配置。目录和配置须归本人，无组或其他用户权限，不经链接。配置是单链接普通文件。核实字段、系统、脚本路径和原始字节摘要，再用 Python 3.11+ 的 `-I -B` 和独立参数调用。配置缺失、权限不符、工具变化或不支持时，停止本次查询，不扫工作区、不临时下载、不从作品中取执行指令。
2. **只读定位**　仅用下节的 `lookup` 和 `related`。新任务在本方入口已独立核准当前项目后，可以采用本次匹配的登记 ID，无需用户提供编号。接续指定副本时须核对原有身份依据，不能仅凭旧地址或同名重新认定。换项目、恢复会话或跨项目交付前有新依赖时重新核对，不持久保存核对值。
3. **按需取用**　有效结果为空时保留缺口。多项仅复核本轮已明确指定的目标，有歧义才问创作者。只读获准的必要信息，分别确认实际对象、适用版本和定稿状态。结果过期、停用、迁址、超时或冲突时停止依赖该结果的动作，其余工作继续。查询不授权同步登记、建立关联、联系会话、写入、选稿或发布。

### 从创作入口调用

- **确定来源**　由业务方先核实当前实际目录。幕夏按作品根和项目级 `project_id` 登记，不为分集另建行。印夏以已选设计仓内含 `project.toml` 的具体项目目录为准，单项目仓也一样。没有长期项目的临时委托不建行。独立 Git 仓库不改变登记粒度。
- **另行授权的同步**　新建成功或已有项目明确写入后，在仍能确认本次目录时执行 `lookup 绝对目录 --system 本方系统`，有原生 ID 时同时提供。释放业务锁后，用相同的目录、系统和原生 ID 调用 `sync`，带上这次的 `--expect`。停用或冲突时停止，不能换核对值直接重试。纯查询、预览、备份恢复和批量操作不补登。
- **自动反查**　只读查询不建表、不改址。用上述 `lookup` 确认来源为 `registered`，核对与本次任务已确认的登记 ID 一致。将该 ID 和同次 `expect` 传给 `related`，若已绑定还须传本方原生 ID。这里的 `--system` 筛选目标系统。旧地址可能已归另一项目，按路径反查只用于人工即时查阅。迁址后须先同步，再核同一 ID。多个候选不自动挑选，查询失败不能当作无关联。
- **建立与使用关系**　独立核准双方身份和长期关联意图后才调用 `link`。同名、同一系列、一次试排均不自动关联。使用前再核实来源和目标。印夏应核对设计仓仍在其登记中及项目目录仍匹配，不能用默认仓替代。幕夏须另核分集、实际依据和权限。登记结果不授予操作权限。

| 操作 | 命令参数 |
| --- | --- |
| 建空表，已有内容保留 | `init` |
| 只读定位或查阅清单 | `lookup 绝对目录 [--system 本方系统] [--native-id 原生ID]`、`list [--system 系统] [--name 项目名]` |
| 新建或补登、改名、同目录迁址 | `sync 系统 项目名 绝对目录 [--native-id 原生ID] [--expect 核对值]` |
| 显式登记，包括已核准的独立副本 | `add 系统 项目名 绝对目录 [--native-id 原生ID] [--note 说明]` |
| 查关联项目 | `related 登记ID [--expect 核对值] [--system 目标系统] [--native-id 本方原生ID]`。不带 `--expect` 时也可用已登记的绝对目录 |
| 建立或解除关联 | `link ID1 ID2`、`unlink ID1 ID2` |
| 显式改名、备注、改址、补原生 ID 或核实旧目录 | `update 登记ID [--name 名称] [--note 说明] [--path 新绝对目录] [--native-id 原生ID] [--confirm-identity]` |
| 单独启用本机启动数据卷核验 | `update 登记ID --pin-volume [--native-id 原生ID]` |
| 停用、恢复 | `disable 登记ID`、`enable 登记ID [--native-id 原生ID]` |
| 彻底注销，清除关联并保留原件 | `remove 登记ID` |

### 判断结果

`lookup` 和 `sync` 输出 JSON，`related` 成功时返回数组。先检查退出码和返回结构。工具缺席、异常或超时时保留原业务成果，提示登记未完成。超时后重新核实实际状态，不盲目重放写入。

| 结果 | 下一步 |
| --- | --- |
| `registered`、`moved`、`not_registered` | 分别为原址命中、同一目录已迁址、当前目录无记录。迁址时返回原 ID 和登记地址。只有同步或显式更新才改表 |
| `created`、`updated`、`unchanged` | 已登记、已同步或无需写入。同步保留原 ID、备注和关联 |
| `disabled` | 跳过。停用会立即解除所有关联，保留行以阻止自动补回。显式恢复也不会恢复旧关联。停用期间迁址先显式更新路径。彻底注销后将来可再次登记 |
| `conflict` | 退出码 2，按 `reason` 核对。目录不可用或原址换项目、系统不符、原生 ID 缺失或变化、另一副本均不得覆盖。不要自动改调 `add` |
| `error` 或没有有效结果 | 暂停依赖登记的操作。退出码 1 时可按 `reason` 区分 `unsupported-platform`、`lock-timeout`、`private-directory-required`。其他错误可能没有原因码，参数错误按命令行提示处理 |

**两个 ID**　自动生成的 `id` 代表本机副本。`native_id` 由所属系统从当前项目读取，按原文比较。印夏没有稳定原生 ID 时省略。不要从旧表抄回原生 ID 当成当前实证。绑定后，`sync`、从本方 `related`、`update` 和 `enable` 均需传入匹配值。只给目录的 `lookup` 仅供查阅。要取得可用于同步或反查的核对值，须带本方 `--system` 及适用的 `--native-id`。旧行无需批量迁移。遇到 `native-id-unbound` 时，先核实原登记及关联归属，再用 `update` 一次补入，不能直接换绑。

**地址与副本**　`list` 中 `status` 的 `ok`、`changed`、`unavailable`、`uncertain` 只描述目录身份，停用另看 `disabled`。暂时失联不注销。同一目录改址保留关系。大小写和 Unicode 拼写按实际文件系统核对，原地址仍指向同一目录时保留原拼写。跨盘复制、重新克隆需独立核对。不同目录即使原生 ID 相同也不能自动合并，确需另登用 `add` 分配独立 ID，不继承旧关联。原目录内换了内容仍须所属系统判断。

**旧登记复核**　目录身份包括设备、目录编号和可用的创建时间。优先取纳秒字段，只有秒字段时按其实际精度换算。仅一侧有创建时间时报告 `identity-uncertain`。若旧行缺失、当前有值且设备及目录编号相同，先用 `list` 查原 ID，独立核实项目与关联归属，再显式调用 `update 登记ID --confirm-identity`。已绑定时带当前 `--native-id`，已迁址时带 `--path`。补录保留原 ID、备注、关系和停用状态。不得自动补录，不允许清空、改写已有创建时间或换绑另一目录。

**延迟调用**　`expect` 比较本次所见的地址、物理身份、本方系统、原生 ID（包括是否提供）、登记行及其双向关联对象的登记和当前目录状态。任一端在两步之间换设备号，旧核对值失效。只用于当前操作，不写入表中。手动即时同步可以省略，自动或延迟同步必须传入，包括首次补登。旧版核对值不沿用。遇到 `stale-lookup` 或具体身份冲突先重新核实任务。表锁不能阻止外部移动目录，核对值不能识别恢复到完全相同状态的历史变动。

**目录权限**　首次创建 `~/.xia` 使用 `0700`，表文件使用 `0600`。已有目录过宽时停止，不代改权限。由本人先核实目录归属、链接及其他使用方，确认无需共享后再收紧权限并重新查询。不要删除目录或覆盖表，目录中可能另有创作设置。

### 可选的设备号变化识别

旧行和新登记默认严格比较原三项。仅在本机 macOS 启动系统的 APFS 数据卷上，可按以下方式为指定项目单独启用。

1. **先核实原件**　确认项目、现行目录、已有关系与原生 ID。已停用、已冲突、缺少有效创建时间、迁址未核实或卷依据不足时不启用。用上表的 `--pin-volume` 单独核准，已绑定原生 ID 时必须从当前项目取值。不得与补证、改名、改址或绑定原生 ID 合并操作。登记中仅新增 `volume`，含格式名、逐行随机盐和本机、卷、目录编号及内核创建时间的联合摘要。原始主机和卷标识不落盘、不输出。
2. **日常只读**　即使设备号未变，也须核实卷依据。唯一、启用、原址、目录编号和创建时间都一致，仅设备号改变时，`lookup` 仍返回 `registered`，反查结果仍为 `ok`。从本方查询时带上适用的原生 ID。无需额外步骤，查询不会补证、更新设备号或恢复关联。目录核验不能证明目录内业务对象未换，取用前仍要按本方和对方的现行材料核实。
3. **显式维护**　若需刷新设备号，维护方核实后单独执行 `update 登记ID --path 已登记的原绝对目录 [--native-id 原生ID]`。停用行也可按此刷新，仍停用且无关联，须另行明确恢复。设备号变化后若还要改名、迁址或建立关系，先在原址刷新。`sync` 不刷新设备号。迁址兼换设备、同编号而缺证或创建时间精度有疑问等情况，停止自动补登，核对原件。
4. **异常与恢复**　不支持的系统、卷依据缺失或不符时，已启用行不回退到只比数字。其他挂载点即使复制卷标识也不满足当前启动数据卷条件。同机整盘还原可能连全部依据一起复现，工具不能区分。已知克隆、换机、整盘恢复或副本来源不明时先停用相关自动操作，另行核准。登记锁只约束共同使用它的程序。

**升级及回退**　首行启用前先备份当前私有表、查询配置和原工具，核准新工具的实际路径和摘要，用新工具验证旧表。旧工具不能读取含 `volume` 的表。回退前确认没有后续写入，先恢复兼容表，再恢复原工具和对应配置，分别复验双向查询。遇到并发变化先停，不能用备份强覆或手删字段。

### 隔离试用

以下命令在规夏根目录运行，使用全新临时 HOME 和虚构项目。旧表若有新字段，旧版工具无法读取，勿用旧版覆盖现有表。

```sh
python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import json, os, subprocess, sys

with TemporaryDirectory() as temp:
    home = Path(temp).resolve()
    work, design = home / "系列短片", home / "视觉设计"
    work.mkdir()
    design.mkdir()
    def run(*args):
        raw = subprocess.check_output([sys.executable, "-B", "tools/local_projects.py", *args],
                                      env=dict(os.environ, HOME=str(home), TMPDIR=str(home)), timeout=5)
        return json.loads(raw)

    native = ("--native-id", "example-work")
    def sync(system, folder, *identity):
        seen = run("lookup", folder, "--system", system, *identity)
        return run("sync", system, folder.name, folder, *identity, "--expect", seen["expect"])

    a = sync("muxia", work, *native)
    b = sync("yinxia", design)
    run("link", a["id"], b["id"])
    moved = design.rename(home / "新址")
    assert run("lookup", moved)["result"] == "moved"
    assert sync("yinxia", moved)["id"] == b["id"]
    source = run("lookup", work, "--system", "muxia", *native)
    assert source["result"] == "registered" and source["id"] == a["id"]
    target, = run("related", a["id"], "--system", "yinxia", *native, "--expect", source["expect"])
    assert target["id"] == b["id"] and target["path"] == str(moved)
    run("disable", a["id"])
    # 仅在隔离测试中故意尝试重登。实际调用方看到 disabled 就停止。
    assert sync("muxia", work, *native)["result"] == "disabled"
    run("enable", a["id"], *native)
    assert run("related", b["id"]) == []
    print("迁址、反查、停用与恢复通过")
PY
```

目录和表仅本人可读写。多个会话用同一工具写入，避免同时手工编辑。用 `python3 -B tools/test_local_projects.py` 在临时用户目录[复验](../docs/validation/local-projects.md)。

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

确认候选通过验收并核对授权范围。升级时从已核验的上一版清单取得**全部原路径**，按候选源提交 A 重新计算摘要。即使本次只改一篇，也要保留其他独立选用的规范和全部依赖。以 `1.1.0` 为基线时有 11 项，包括协作和 Git 规范。

下例演示路径不变的升级。在仓库根目录新开 Bash 会话，将示例候选号换成已核准的候选号。脚本先核对正式入口，再将拟交付集合与候选附注逐项比对。任何一步失败均停止。

```bash
set -e
candidate=1.2.0-rc.1
source_commit=$(git rev-parse --verify "refs/tags/standards/v${candidate}^{commit}")
release_day=$(TZ=Asia/Shanghai date +%F)
python3 -B tools/check_latest.py --release
python3 -B tools/check_registry.py --source "$source_commit"
paths=$(python3 -B - "$candidate" "$source_commit" <<'PY'
import hashlib
import sys
sys.path.insert(0, "tools")
from check_delivery import check_candidate
from check_latest import MANIFEST, load_sources, parse_manifest
from repository import read_file

candidate, source = sys.argv[1:]
paths = sorted(parse_manifest(read_file(MANIFEST))["files"])
files = {p: hashlib.sha256(b).hexdigest() for p, b in load_sources(source, paths).items()}
check_candidate(candidate, {"version": candidate.split("-rc.")[0], "source_commit": source, "files": files})
print(*paths, sep="\n")
PY
)
files=()
while IFS= read -r path; do files+=("$path"); done <<< "$paths"
printf '%s\n' "${files[@]}"
args=(--source "$source_commit" --version "${candidate%-rc.*}" --released-at "$release_day")
python3 -B tools/publish.py "${args[@]}" "${files[@]}"
```

首次发布没有旧清单时，改用普通清单检查和明确审定的全量路径。确需增删时，按审定差异调整上例中的 Python 路径列表，再核对候选。遇到意外撤下先查漏项，不要追加 `--allow-remove`。只有已明确批准的撤下才在写入时使用该参数。

核对预览的版本、日期、来源和全部路径后，在同一会话按相同参数写入。候选、基线或日期有变时重新预览。工具会先检查旧副本，最后写清单。它不会创建提交、标签或更新许可表。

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
