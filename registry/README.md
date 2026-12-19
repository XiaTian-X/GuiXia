# 项目登记

按本仓 ID 查找名称和入口，再按关联关系定位主项目。各仓实际采用的规范、版本和例外以各自的开发入口为准。

## 主项目

「—」表示未登记命名系列。标志所体现的品牌归属另见[命名系列与品牌系列](../docs/project-index.md#命名系列与品牌系列)。

| 项目 ID | 展示名 | 名称依据 | 命名系列 | 主仓库 |
| --- | --- | --- | --- | --- |
| `guixia` | 规夏 GuīXià | 维护者确认 | xia | [GuiXia](https://github.com/XiaTian-X/GuiXia) |
| `muxia` | 幕夏 MùXià | 维护者确认 | xia | [MuXia](https://github.com/XiaTian-X/MuXia) |
| `yangxia` | 养夏 YǎngXià | 维护者确认 | xia | [YangXia](https://github.com/XiaTian-X/YangXia) |
| `yinxia` | 印夏 YìnXià | 维护者确认 | xia | [YinXia](https://github.com/XiaTian-X/YinXia) |
| `tongxia` | 同夏 TóngXià | 维护者确认 | xia | [TongXia](https://github.com/XiaTian-X/TongXia) |
| `mengxia` | 梦夏 MèngXià | 维护者确认 | xia | [MengXia](https://github.com/XiaTian-X/MengXia) |
| `yunxia` | 允夏 YǔnXià | 维护者确认 | xia | [YunXia](https://github.com/XiaTian-X/YunXia) |
| `dayforge` | 习以成常 DayForge | 维护者确认 | — | [DayForge](https://github.com/XiaTian-X/DayForge) |

## 配套与关联项目

| 项目 ID | 本仓展示名 | 名称依据 | 角色 | 关系与目标 | 本仓入口 |
| --- | --- | --- | --- | --- | --- |
| `yangxia-templates` | 养夏计划模板 | README 一级标题 | 模板 | 配套于 [养夏 YǎngXià](https://github.com/XiaTian-X/YangXia) | [YangXia-templates](https://github.com/XiaTian-X/YangXia-templates) |
| `xia-logo` | 夏 Xià · Logo 设计仓库 | README 一级标题 | 实际项目 | 管理工具为 [印夏 YìnXià](https://github.com/XiaTian-X/YinXia) | [xia-logo](https://github.com/XiaTian-X/xia-logo) |
| `yunxia-agreements` | 允夏系列协议 YǔnXià Agreements | README 一级标题 | 内容 | 配套于 [允夏 YǔnXià](https://github.com/XiaTian-X/YunXia) | [YunXia-Agreements](https://github.com/XiaTian-X/YunXia-Agreements) |

## 登记与核对

按[项目命名规范](../docs/project-naming.md)和[登记规则](../docs/project-index.md)修改 [projects.toml](projects.toml)。主项目名称或地址变化时，按项目 ID 引用它的配套项可统一查到新值。本仓名称、发布版本和许可各自核对。

本页由工具整页生成。使用 Python 3.11 或更高版本，在规夏仓库根目录运行 `python3 tools/check_registry.py` 检查一致性。更新前按[维护步骤](../tools/README.md#更新登记索引)核对现有改动，确认后再运行 `python3 tools/check_registry.py --write`。

运行 `python3 tools/check_registry.py --readme guixia README.md` 核对一级标题和可识别的品牌图替代文本。配套仓请使用自己的 ID。多图对应关系、章节适用性和跨仓说明按 [README 规范](../docs/project-readme.md#主项目与配套项目)复核。
