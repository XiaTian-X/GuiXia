# 维护规夏

在规夏仓库根目录使用 Git 和 Python 3.11 或更高版本。工具只使用标准库。校验发布需要本地 Git 历史包含源提交。

## 日常检查

```sh
python3 tools/check_registry.py
python3 tools/check_registry.py --readme guixia README.md
python3 tools/check_links.py
python3 tools/check_latest.py
```

- 登记工具默认核对工作区的[项目数据和生成索引](../registry/README.md)，检查角色、关系和目标 ID。修改登记数据后运行 `python3 tools/check_registry.py --write`。回查历史时加 `--source` 和完整提交哈希，按该提交的登记核对表格内容，允许不同版本的索引说明文字有差异。
- 核对外部 README 时传入本仓 ID 和文件路径。配套仓的一级标题按本仓名称检查，显式登记共用标识时另查关联项目的名称。工具只读目标文件，用 NFC 比较页首标题和可识别的品牌图名称，保留空白差异。正文中的多品牌清单、生成来源、信息顺序和许可范围仍按 [README 规范](../docs/project-readme.md)复核。修改名称比较逻辑后可运行 `python3 -B tools/test_registry.py`。
- 链接工具检查公开目录中的相对链接和标题锚点，覆盖仓库使用的行内链接、引用定义和常见 HTML 链接。另核对各 Skill 主入口的名称、包内链接、图标及文档中写明的 Python 和 MJS 脚本路径。外部网址和具体业务事实由维护者核实。
- 发布工具默认检查工作区。初始的空清单表示尚无发布，命令会明确报告这一状态。正式发布校验加 `--release`，空清单会失败。

## 准备规范发布

一份清单对应一个已审定的源提交。先确认该提交中的整组规范，包括本次沿用的旧条目。若同一提交还包含某份已发布规范的未确认草稿，先选取或整理出合适的源提交，再生成副本。

1. 从目标分支的历史中选取源提交，核对变更、外部引用、项目登记和完整发布范围。源提交需先包含将被采用的规范正文。核对项目名称的试点还需能从同一提交取得 `registry/projects.toml`。
2. 预览新增、修改和撤下项。以下示例假设已确认当前提交，仅发布命名和 README 两份规范。列出的路径是全部发布范围。重复预览时沿用同一个提交。

   ```sh
   source_commit=$(git rev-parse HEAD)
   python3 tools/publish.py --source "$source_commit" docs/project-naming.md docs/project-readme.md
   ```

3. 确认预览后，用相同参数加 `--write` 准备本地副本。确需撤下旧文件时另加 `--allow-remove`。实际写入前会核对旧副本和清单，遇到冲突先保留现场、查明差异。

   ```sh
   python3 tools/publish.py --source "$source_commit" docs/project-naming.md docs/project-readme.md --write
   python3 tools/check_latest.py --release
   ```

4. 核对生成内容，完整暂存本次的清单与副本变动。用 `python3 tools/check_latest.py --staged --release` 检查暂存区的发布内容，再用 `python3 tools/check_links.py --staged` 检查包括发布入口在内的仓库链接。提交前核对整个暂存区。
5. 按[开发流程](../docs/development-workflow.md#高风险执行前停线)完成独立复审并取得发布授权。对外发布后从项目实际入口读回清单和固定提交的正文，核对 SHA-256。回退时以此前已确认的源提交和完整文件集合重新预览、校验并发布。

## 发布范围

可选正文位于 `docs/`，模板位于 `docs/templates/`。从选定提交逐字节生成 `latest/docs/`。链接到的相对文件也必须列入同一次发布。例如发布开发流程时需要同时列出 `docs/development-workflow.md` 和 `docs/templates/change-brief.md`。命令遇到缺失文件或锚点时会报告引用位置。

文档总索引、项目索引、试跑记录、维护工具、登记表和 Skill 分别从各自的入口维护。规范清单只列正文和模板。使用方按[接入指南](../docs/adoption.md)决定何时取用规范、核对登记或采用固定版本。
