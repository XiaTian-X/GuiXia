# 最新发布规范

查看[发布清单](manifest.json)确定本次可用的正式版本。清单的 `version` 是规范版本号，`released_at` 是北京时间发布日期。三项元数据均为 `null` 且 `files` 为空时，尚无正式发布。

跟随发布版的项目在任务触发时查一次清单，按约定核对版本范围。从 `source_commit` 指定的源提交读取所需原路径，用 `files` 中的 SHA-256 核验。仓内副本保留相同路径和字节，例如 `latest/docs/project-readme.md`。

候选版仅按确认的候选标签和固定源提交试读。候选期间本目录继续指向此前的正式版，首次发布前保持空清单。

[接入指南](../docs/adoption.md) · [生成与校验](../tools/README.md#准备规范发布)
