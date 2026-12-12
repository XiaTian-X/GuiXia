# 项目登记

夏系列展示名按[项目命名规范](../docs/project-naming.md#夏系列正式展示名)登记。项目实际采用的规范、版本和例外以各自的开发入口为准。

| 项目 ID | 展示名 | 名称依据 | 系列 | 主仓库 |
| --- | --- | --- | --- | --- |
| `guixia` | 规夏 GuīXià | 维护者确认 | xia | [GuiXia](https://github.com/XiaTian-X/GuiXia) |
| `muxia` | 幕夏 MùXià | 维护者确认 | xia | [MuXia](https://github.com/XiaTian-X/MuXia) |
| `yangxia` | 养夏 YǎngXià | 维护者确认 | xia | [YangXia](https://github.com/XiaTian-X/YangXia) |
| `yinxia` | 印夏 YìnXià | 维护者确认 | xia | [YinXia](https://github.com/XiaTian-X/YinXia) |
| `tongxia` | 同夏 TóngXià | 维护者确认 | xia | [TongXia](https://github.com/XiaTian-X/TongXia) |
| `mengxia` | 梦夏 MèngXià | 维护者确认 | xia | [MengXia](https://github.com/XiaTian-X/MengXia) |
| `yunxia` | 允夏 YǔnXià | 维护者确认 | xia | [YunXia](https://github.com/XiaTian-X/YunXia) |

## 登记与核对

在 [projects.toml](projects.toml) 增改记录。项目 ID 和可选的 `series` 使用小写字母、数字和连字符。`display_name` 填完整展示名，`repository` 填公开主仓库的 HTTPS 地址。

`name_source` 取 `confirmed`（维护者已确认）、`readme`（依据项目一级标题）或 `pending`（候选名，待确认）。只有图标等间接依据时用 `pending`。已确认的展示名是核对基准，旧文档的写法差异在对应项目中记录。

在规夏仓库根目录使用 Python 3.11 或更高版本。修改登记后用 `python3 tools/check_registry.py --write` 重新生成本页，运行 `python3 tools/check_registry.py` 检查登记与索引是否一致。

运行 `python3 tools/check_registry.py --readme guixia README.md` 可核对指定项目的一级标题和可识别的品牌图替代文本。替换项目 ID 与文件路径即可检查其他项目。脚本按图像地址或 Logo 标注识别品牌图，复杂排版需人工复核。
