# 专项应用规范与配套 Skill 的独立交付

[专项工具](../tools/special_release.py)默认构建内部预览，采用 Python 3.11 及以上版本。专项规则、配方和交付物可留在私有目录。通用开发规范仍按[原发布流程](../tools/README.md#准备规范发布)维护，专项包不进入 `latest/`。本工具不会安装、联网、更新项目引用或批准对外发布。另见[统一专项清单与按需获取](special/README.md)。

## 选择入口

| 使用场景 | 取得的包 | 实际入口 |
| --- | --- | --- |
| 只需要设计依据或具体条款 | 规范包 | `<规范 ID>/README.md` 导航，`read.py` 按需读取 |
| 需要由 Agent 执行专项核查、交接和恢复 | Skill 包 | `<Skill ID>/SKILL.md` 和配方指定的脚本，使用随包固定副本 |
| 同一作品由多个项目协作 | 双方各取所需包 | 先比对规范 ID、版本、协议和规范交付清单摘要，保留各自实际采用的入口 |

规夏维护一份结构化规则和对应的读取器。正文由读取器生成。Skill 只维护工作步骤、自有资源及其对规范的依赖，构建时从已验规范包取得正文、规则和读取器。规范可先行发布，原 Skill 继续引用原版。只有规范绑定或 Skill 自身有变化时才需要重新装配相应版本。

## 准备配方

两个配方均为本地 JSON 对象。先复核原件及可执行入口，再独立固定每项输入的原始字节 SHA-256。配方需要和批准使用的原件一起保存。工具不会自动接受目录里的新增文件。参考[完整虚构用例](../tools/test_special_release.py)中的 `setUp` 和 `bind`。

| 配方 | 字段与要求 |
| --- | --- |
| 共用 | `id` 为小写英文起始的短标识，`version` 为本包版本，`files` 为相对文件名到 64 位小写 SHA-256 的映射，`probe` 为可读条款 ID |
| 规范 | `protocol` 为正整数回执协议号。`rules` 和 `reader` 分别为顶层 JSON 和 Python 文件名，也是 `files` 的全部输入。规则中的 `id` 和 `edition` 对应规范 ID 和版本 |
| Skill | `entry` 为 `scripts/` 下的查询脚本，列入自有 `files`。不得列入 `references/standard/` 下的旧副本。`standard` 对象精确指定规范的 `id`、`version`、`protocol` 和 `manifest_sha256` |
| 可选约束 | `tree_sha256` 固定完整 Skill 目录摘要。若设置 `binding`，须为自有 Python 脚本。只在构建副本中替换连续的四个顶层赋值 `READER`、`RULES`、`PAGE`、`PINNED`，其余逻辑由 Skill 负责 |

此实现针对能生成同名 Markdown 的结构化规范，JSON 的 `rules` 按条款 ID 索引。规范读取器应支持 `--render`、`--check`、`--catalog` 及按 ID 查询。两个入口均应接受 `--id 条款 --level core --session probe`，返回 JSON 的 `edition`、`source`（规则原始字节摘要）、`direct`（直接请求的 ID 列表）、`level`、`rules`、`receipt.protocol` 和 `receipt.session`。

构建用两个会话查询指定条款和首个不同条款，只有一条时重复查询该条。装配时还会比对完整的查询结果。临时目录和 Python 隔离参数不能代替执行权限审查，只能使用已批准的本地配方、脚本和规范依赖。

## 顺序和命令

在规夏根目录运行。路径使用无链接的物理目录，文件使用普通原件。示例中的 `WORK` 是已创建的私有空目录，`STD_PLAN`、`STD_SRC`、`SKILL_PLAN`、`SKILL_SRC` 由维护者指定。两步可分开执行。

**下例用于内部预览。** 使用正式配方（例如视频提示规范和 Skill 的 `0.1.0` 候选）时，两个构建命令都要加 `--release`，验件也要使用相同选项。

```sh
python3 -B tools/special_release.py standard --plan "$STD_PLAN" --source "$STD_SRC" --out "$WORK/standard"
# 验收规范，独立保存输出的 manifest_sha256，再把它固定到 Skill 配方的 standard 中。
python3 -B tools/special_release.py skill --plan "$SKILL_PLAN" --source "$SKILL_SRC" --standard "$WORK/standard" --out "$WORK/skill"
```

每次交付只带一份 `<id>-<version>.zip` 和同目录的 `release.json`。包外清单记录 `special-release-1` 格式、渠道（`internal-preview` 或 `release`）、类型、身份、协议、配方摘要、逐文件摘要、目录摘要和 ZIP 摘要。Skill 清单另列 `standard`。目录摘要按相对路径排序，将每个文件的十六进制摘要、两个空格、路径和换行拼接后按 UTF-8 计算 SHA-256。规范包内的 `manifest.json` 只描述三件规范原件。不要把包外清单塞进 Skill 目录。

**正式格式**　在 `standard`、`skill` 和 `verify` 命令分别加 `--release`，此时范围为 `release`，使用三段正式号，Skill 也只能绑定正式格式的规范。内部预览和正式格式的清单摘要不同。先按目标渠道构建并核准规范，再固定 Skill 依赖。制作正式格式不代表获准发布，不得把预览改名后当作正式版使用。

## 接收、引用与回退

视频提示规范的正文末尾和结构化规则的 `license` 字段提供适用声明与固定全文链接。Skill 的 `SKILL.md` 另列自有范围，内置副本保留对应规范声明。网络交付时检查各入口能否在获取时免费查看和保存全文。通过实体介质交付时须随附完整可读的声明材料。内容摘要及版本绑定不证明已取得分发许可。

1. 从已批准的记录取得对应包的 `manifest_sha256`，它指包外 `release.json` 的 SHA-256。不要用刚收到的同一目录自行计算信任依据。核对类型、预期 ID 和版本。单独验件可省略 `--to`。工具不会执行归档中的脚本。
2. 只运行项目允许的入口。下例为两种独立用法，二选一即可。接收端的 `STD_PIN` 与 `SKILL_PIN` 来自各自记录。解包目标必须尚不存在。

以下验件命令对应内部预览。核对正式格式时，将两处 `verify` 改成 `verify --release`。

```sh
python3 -B tools/special_release.py verify "$WORK/standard" --sha256 "$STD_PIN" --to "$WORK/design" &&
  python3 -I -B "$WORK/design/$STD_ID/read.py" --id "$RULE_ID" --level core

python3 -B tools/special_release.py verify "$WORK/skill" --sha256 "$SKILL_PIN" --to "$WORK/production" &&
  python3 -I -B "$WORK/production/$SKILL_ID/$ENTRY" --id "$RULE_ID" --level core
```

3. 使用方在现有依赖记录或项目入口保留采用版本、来源、清单及归档摘要、实际加载目录和条款。交接时传递规范身份和设计依据，作品判断及长期核查记录仍由使用方维护。回执中的规则摘要既不能代替整包验件，也不能证明作品核查已完成。
4. 升级时在新目录核验新包，按实际入口试读后再切换。已交付同版不覆盖，用新版本承载变化。发生不匹配时停止混用，保留未结事项，重新验件并选回原批准版本。回执协议变化时重新读取所需条款。工具不管理全局版本占用或项目选择。

## 复验

执行 `python3 -B tools/test_special_release.py -v`，覆盖独立构建、固定依赖、入口失效、错包、损坏、路径、升级和回退。专项维护者再用本地原件，在互不可见的目录复测两种引用及已有流程。详见[验收记录](validation/special-release.md)。对外提供前另行核对原件来源、发布权限、许可和实际渠道。
