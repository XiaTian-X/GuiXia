# 专项应用规范发布清单

[正式清单](manifest.json) · [包的构建与验件](../special-release.md) · [视频提示规范](video-notice/README.md) · [联验记录](../validation/special-index.md)

同一份清单登记多份规范，每份可关联零个或多个独立编号的 Skill。使用方只需在现有项目入口写明需要的规范、可选 Skill、触发条件和采用版本。这里不登记项目地址、作品资料或脚本执行权限。通用开发规范沿用其[原入口](../../latest/manifest.json)。

## 视频提示规范与 Skill 首次发布

2026-12-28（北京时间）发布[《通用内容提示标识显示规范》0.1.0](https://github.com/XiaTian-X/GuiXia/releases/tag/special/video-notice/v0.1.0) 和[配套 Skill 0.1.0](https://github.com/XiaTian-X/GuiXia/releases/tag/skills/apply-video-notice-standard/v0.1.0)。两者分别编号，均为开发期版本。每个发布页提供对应的 ZIP 和包外清单 `release.json`。请分别保存到不同目录，按下方摘要[验件](../special-release.md#接收引用与回退)。

只看规则或自行设计图标时可直接[阅读规范](video-notice/standard.md)。需要由 AI 按创作阶段核查时可用[完整 Skill](../../skills/apply-video-notice-standard/SKILL.md)，它已包含所需规范文件。

## 取用

固定发现地址为 `https://raw.githubusercontent.com/XiaTian-X/GuiXia/main/docs/special/manifest.json`。只有清单使用 `main`。每次获取只读一次清单，后续所有包外清单和原件都按其中的完整 Git 提交核对。规范和 Skill 可以来自不同提交。

从已核准的规夏工具目录用 Python 3.11 及以上版本运行[清单工具](../../tools/special_index.py)。以下命令在仓库根目录执行，`WORK` 是使用方指定的已存在的物理目录。每次写入新目标，原版不受影响。

| 需要什么 | 参数 | 结果 |
| --- | --- | --- |
| 只确定版本 | `resolve` | 仅返回清单中的选择和来源，尚未取件 |
| 看规范正文 | `fetch --part text` | 仅 Markdown。结构化文件和脚本链接需另取才能在本地打开 |
| 自行解析规则 | `fetch --part rules` | 仅规则 JSON |
| 按条款读取 | `fetch --part reader` | 正文、规则和版本读取器三件。视频提示规范从 `video-notice/reader.py` 读取，`read.py` 只随完整规范 ZIP 交付 |
| 按工作步骤复核 | `fetch --part skill --skill 标识` | 完整 Skill，内含固定版规范三件，不再请求独立规范正文和脚本 |

```sh
# 0.1.0 的两个包外清单摘要，分别对应规范和 Skill。
STD_PIN=9050c9d350cc392958fe5474933fcd4aafdfee9678dbd2bb81ab24dd957604b9
SKILL_PIN=df9afb8b14f68fbc43fc8351ac07dbcf525670aa0adc6ef3d02fc50c840612c8

# 独立创作只取规范的正文、结构化规则和读取器。
python3 -B tools/special_index.py fetch --github --standard video-notice --standard-version 0.1.0 --standard-sha256 "$STD_PIN" --part reader --to "$WORK/design"

# 制作时若要使用配套 Skill，同时固定规范与 Skill 的确切版本。
python3 -B tools/special_index.py fetch --github --standard video-notice --skill apply-video-notice-standard --standard-version 0.1.0 --skill-version 0.1.0 --standard-sha256 "$STD_PIN" --skill-sha256 "$SKILL_PIN" --part skill --to "$WORK/production"
```

已知固定版本时用 `--standard-version`、`--skill-version`，配合 `--standard-sha256`、`--skill-sha256` 固定对应包外清单。开发期版本建议固定。按主版本跟随仅接受大于零的稳定主版本。工具只选择并核验，不会自动安装或执行。接收方核对返回的提交、摘要、实际加载位置和允许的操作，确认采用后再调用。未经审查的包不得自动放入会被宿主加载的目录。

- **自己设计**　可取推荐规范，或按作品指定版本取。制作含文字的动态提示可查 `channels`、`sensory`、`recovery`。制作方式涉及 AI 时，按实际贡献补查 `packaging` 及相应的来源条款。题材、动效和实际入口决定是否继续补读。
- **同一作品**　先核实作品身份和已有采用记录。制作方交给设计方规范 ID、确切版本及包外清单摘要。设计方按该版本取用，交回素材来源、适用条件和未验证事项。制作方核对最终叠加画面、音轨、观看入口与平台呈现。项目登记不授予文件读取或执行权限。
- **版本选择**　只取规范时选规范推荐版。需要 Skill 时先选指定或推荐的 Skill，再取它精确绑定的规范。只指定规范版本且当前 Skill 不匹配时，仅有一个可用历史匹配才可自动选中。无推荐、无匹配或多解时停止，已有双版本记录时须同时匹配。旧作品不能用推荐版覆盖。提交、清单、摘要或采用范围不符时不自动改用其他版本。

已有作品将规范及 Skill 的版本和包外清单摘要对照当前可信索引。撤回状态优先，不能靠旧摘要继续取用。先 `resolve` 后 `fetch` 时可将返回的 `index_sha256` 传给 `--index-sha256`，发现清单变化就重新评估。使用方若保留最近核实的清单，传入 `--previous 本地文件` 可拒绝遗漏历史或将已撤回版本恢复有效的旧索引。工具不会自行保存历史，无法从孤立旧清单判断后续撤回。

同一任务中需要反复查阅时复用已核准的固定原件。仅有本地快照时用 `--index 清单文件 --repo 仓库根` 替换 `--github`。断网时只能按项目已确认的固定依据继续，不能把本机历史视为当前远端状态。

## 数据与信任边界

格式为 `special-manifest-1`。正式范围 `release` 和内部预览 `internal-preview` 分开。预览清单须逐次明确传 `--preview`，不可与 `--github` 混用。下表中的路径均从仓库根开始。

| 位置 | 内容 |
| --- | --- |
| `standards[规范 ID]` | 展示名 `name`、推荐版本 `current`、历史 `releases` 和可选配套集合 `skills`（可为空对象） |
| `skills[Skill ID]` | 独立的 `current` 与 `releases`。一个 Skill ID 仅属于一个规范 |
| `releases[版本]` | 北京日期 `released_at`、`source_commit`、`manifest_sha256`、`status`。Skill 另有从依赖自动提取的 `standard_version` |
| `docs/special/releases/<kind>/<id>/<version>/release.json` | 固定提交中的包外清单。种类为 `standard` 或 `skill`。清单摘要指该文件原始字节，区别于 ZIP、规则 JSON 和包内 `manifest.json` 的摘要 |
| `docs/special/<规范 ID>/` | 规范的三件原件，文件名按包外清单确定。独立 ZIP 另含自动生成的导航、`read.py` 和包内清单 |
| `skills/<Skill ID>/` | 与核准交付包一致的完整目录，保留三件固定规范依赖 |

以使用方已信任的规夏仓库或独立核准的清单摘要为起点。清单不接受任意下载地址。获取 Skill 时，再核对所指规范的包外清单、ID、版本、协议、三件依赖摘要及 Skill 整树。完整性核对不能证明脚本行为安全。只要新增访问需求或版本超出授权范围，就应由使用方重新判断。

## 维护者操作

1. 分别按[构建指南](../special-release.md)取得核准的交付目录和独立记录的包外清单摘要。正式格式用 `special_release.py ... --release`，配套双方均需为正式格式。先发布规范，再按需要发布绑定该规范的 Skill。
2. 将本次包外 `release.json` 按上表路径与对应原件一起固定在源提交。此时无需写入包含自身提交号的文件。确认该提交可从计划交付的仓库取得。归档可单独交付，无需再建正文副本。
3. 用 `add` 从交付目录及固定 Git 源生成下一份清单。首次登记规范给出 `--name`。登记 Skill 时由工具推导父规范，省略 `--name`。按需要加 `--current`，只改变本次对象的推荐指向。相同版本不可复用。
4. 用 `check` 对照上次核准记录和固定原件。核对候选内容、许可、实际发布日和授权后，才可将审定的新文件置于正式入口并按仓库流程交付。清单工具不提交、打标签或推送。实际发布后应从使用方路径读回验证。

以下是正式格式的本地演练示例。预先准备无远端的临时仓库 `REPO`，其源提交已包含相应三件、完整 Skill 和各自的包外清单。工作目录中的 `standard`、`skill` 为已核准交付目录。`STD_PIN`、`SKILL_PIN` 取自独立记录。

```sh
tool=tools/special_index.py
python3 -B "$tool" init --out "$WORK/empty.json"
python3 -B "$tool" add --index "$WORK/empty.json" --repo "$REPO" --source-commit "$STD_COMMIT" --package "$WORK/standard" --sha256 "$STD_PIN" --date "$DAY" --name 通用内容提示标识显示规范 --current --out "$WORK/one.json"
python3 -B "$tool" add --index "$WORK/one.json" --repo "$REPO" --source-commit "$SKILL_COMMIT" --package "$WORK/skill" --sha256 "$SKILL_PIN" --date "$DAY" --current --out "$WORK/both.json"
python3 -B "$tool" check --index "$WORK/both.json" --previous "$WORK/one.json" --nonempty --repo "$REPO"
python3 -B "$tool" fetch --index "$WORK/both.json" --repo "$REPO" --standard video-notice --standard-version 0.1.0 --part reader --to "$WORK/design"
python3 -B "$tool" fetch --index "$WORK/both.json" --repo "$REPO" --standard video-notice --standard-version 0.1.0 --skill apply-video-notice-standard --skill-version 0.1.0 --part skill --to "$WORK/production"
```

`init` 仅用于首次建表和独立演练。正式更新以现有已核准清单为起点。所有变更均写到新的 `--out` 文件，未指定 `--repo` 的 `check` 只检查结构和可选历史约束。返回非零时不使用候选结果。

### 回退和撤回

- **回退**　用 `recommend --index 现清单 --repo 仓库 --standard 规范ID --version 目标版本 --out 新清单`。要切换 Skill 时额外指定 `--skill SkillID`，版本号指该 Skill。先从对应提交重验原件。两种回退互不替换，原有作品记录不变。
- **撤回**　用 `withdraw --index 现清单 --standard 规范ID --version 目标版本 --reason 公开原因 --out 新清单`，撤回单个 Skill 时额外给出 `--skill`。撤回项保留历史并拒绝新取用，相关的推荐置空，不自动退到其他版本。撤回规范同时阻止使用绑定该版的所有 Skill。对已下载副本需由使用方在下次核对时处理。
- 两种操作完成后仍用 `check --previous` 核对历史。纠正已撤回版本时另发新号，不重新启用已撤回记录。预览操作始终附加 `--preview`。

[复测记录与限制](../validation/special-index.md)
