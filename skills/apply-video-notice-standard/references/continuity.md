# 自动选回执和跨会话恢复

按[材料和版本](materials.md)先收集证据，按[选读方法](reading.md)确定查哪些条款。在授权范围内，有脚本且能定位作品时，用 [read_notice.py](../scripts/read_notice.py) 处理本次核查。没有脚本时，按[随包正文](standard/standard.md)核实当前版次、实际采用的材料及上次待办。不能访问历史时，说明可见范围，继续核对本轮材料。一般规则咨询可直接查号。没有可靠定位时先作有条件的分析，不能虚构标识并串用历史结论。

## 一次输入

- `--stage` 取本轮实际任务。需要查交接规则时可加 `--task resume`。每轮重报当前已知 `--facts`，系列填 `series=true`。用 `--work` 传项目 `project`、版本 `version`、观看入口 `entry` 和本轮材料摘要，系列加 `episode`。镜头另带 `target`，整集不带。稳定区分横版、竖版、切片及发布入口。同一版中有平行方案时分别给明确的版本标识。
- 使用 `--context -` 从标准输入传一个 JSON 对象，或直接给 JSON 参数。可含本次 `materials`、`versions`、候选 `receipts`、作品 `records`、明确前版 `previous_version` 和未结标识 `open`。均由 AI 按可用证据整理。手选 `--since` 不和这条路径混用。保留的所有标识均应简短且非敏感。
- 需要会话内续读时从第一次就带 `--session`，标识只在当前有效上下文使用。没有既有记录时先取 `snapshot`。只想预览时用 `--level index`，不得把预览结果当回执或作品记录。

例如，已核实正文批准，片尾增补只见于样片。实际调用要用本轮真实依据替换下面的假设值。

```sh
python3 -B scripts/read_notice.py --stage edit --task materials --level core --facts '{"series":true,"entry":true}' --work '{"project":"example","episode":"01","version":"b","entry":"wide"}' --session demo --context -
```

将下列对象作为该例的标准输入。不要从文件校验成功自动填满四项检查。

```json
{
  "materials": [
    {"id":"body-ok","object":"body","version":"B","ref":"decision-2","need":"required","present":true,"checks":{"file":true,"link":true,"content":true,"evidence":true}},
    {"id":"trial","object":"ending","version":"cut-b","ref":"timeline-8","need":"required","present":true,"checks":{"file":true,"link":true,"content":true,"evidence":true}},
    {"id":"narration","need":"later","planned":true,"present":false}
  ],
  "versions": [
    {"object":"body","role":"approved","version":"B","kind":"approval","proof":"body-ok"},
    {"object":"ending","role":"used","version":"cut-b","kind":"timeline","proof":"trial"},
    {"object":"ending","role":"approved","version":"cut-b","kind":"registration","proof":"trial"}
  ],
  "open": ["check-audio-after-recording"]
}
```

核对结果应为正文获批有据，增补已用于试排，增补是否批准待核。录音在后续阶段再查。

## 先排除定位冲突与缺失

本轮定位同时有 `series=false` 和 `episode` 时，读取器会在使用历史前拒绝查询。保留原记录，查清作品归属和集号。确认属于系列时按实际集号续查。确认是独立作品时不带集号，用它自己的记录或新快照，不沿用分集回执局部更新。候选中同时有独立作品和分集记录时，只恢复已核实的对象。

提供 `--context` 时，作品、版本和观看入口必填。已知为系列的作品须报集号。必填项缺失、局部更新找不到唯一有效回执或不具备收回复核范围的条件时，保留已有记录，补齐依据后重查。

同一作品、版本和入口的候选含集号，本轮漏报集号且系列属性未知时，检查 `handoff.selection` 和 `handoff.recovery` 是否为 `missing_identity`，以及 `recheck.missing_identity` 是否列出 `episode`。同会话的有效阶段回执和跨会话的作品记录都要核对。此时保留候选待办线索和最高复核范围供查证，不认定已恢复到某集，不省略应读条款，也不签发替代的 `record` 或 `receipt`。

先从获准的稿件、时间线、已有记录中找出实际集号。确认后重报定位和系列条件，用原候选重新核查。多集同名或同版时不猜最近一集。只有核实为独立作品才填 `series=false`，不能为了消除提示强行排除系列。若仍无法确定，说明缺少什么，只继续处理与集号无关的部分。镜头、整集、横竖版和独立切片分别定位。

## 同一会话如何选择

1. 先查实际作品记录和仍有效的各分支。按作品依据确定每个分支正在用的候选。不能确定时保留所有冲突候选，不替创作者裁决。把同一上下文中已读完且仍持有正文的同版阶段回执或完整响应放进 `receipts` 数组。先前的编号查询、旧版回执、已截断或来源不明的结果不能充数。程序只能核对所给集合，不能搜索聊天记录。
2. 查 `handoff` 内的 `selection`、`excluded` 和 `recovery`，另看顶层 `recheck`。`current` 表示精确匹配当前分支。明确前版关系时才给 `previous_version`。当前版已匹配时，前版不会参与本轮对照，即使 `excluded` 为空也要另查原记录。仅匹配 `prior` 时用快照比对，检查脚本带回的问题是否仍适用，不继承通过结论。新入口另开快照并核实是否要报 `new_entry`。同版只更新一处时带匹配的当前回执及 `--update partial`，原有定位和事实条件重报。
3. `cold` 时重取正文，检查是否有可用的作品记录。局部更新无法匹配时改用快照，保留原分支，先查旧问题。不同候选冲突或 `ambiguous` 时，不按数组顺序或日期挑选。看 `conflicts`、`reverify`、`retained_scope` 与 `open`，保留全部待核点和最高范围。发现依据已经改变时重新核实。无新回执或记录时不得覆盖原件。
4. **换版。** 核对前版未结事项及影响，对照新版本实际采用的素材、时间和入口。把仍适用的标识并入 `open`，用 `--impact` 重报仍在扩散的影响。涉及旧版专属的事项保留原记录并标明范围。没有可比材料就先补查，不能把前版问题当作已解决。
5. **返回整集。** 去掉镜头的 `target`，由 AI 按项目提供的关联查同集相关局部记录，**只把仍适用的未结标识和影响带回**。把局部待核项并入 `open`，相应影响以 `--impact` 报入，补上整集本身的依据与材料。即使提供了全部镜头记录，脚本也会隔离其他对象。分画幅确认，横版和竖版不能互相销项。需要撤回扩围时见[复核方法](review.md)。

## 下一会话

- 若查询签发了 `receipt`（协议 3），只供本会话内续读和对照。独立的 `record`（`notice-review/1`）只保存核查线索。未签发时保留原记录。另保留可回查的原始对象标识，摘要无法反推集数、入口、文件名或决定人。仅在获准更新作品记录时，按项目已有方式保留原对象、实际依据、决定范围、未结事项、复核要求及该记录。不要持久保存阅读回执、正文或临时推断。只讨论时不写文件。
- 新会话主动找回可用的项目记录，核对对象和证据，恢复时将独立的 `record` 放入 `records` 数组。重报完整事实、当前快照和证据，用新的会话标识。不要传旧 `receipts` 或用局部输入代替整版快照。检查 `reused` 为空，按 `to_read` 重新读齐，查 `handoff.recovery` 是否匹配。
- 检查 `handoff.open` 和原有记录。旧版规范、旧依据或 `different_rules` 只作历史线索，按当前规则查证。没有可恢复的机器记录时，从原件、实际决定和待办重新建快照。找不到可比依据先补查，已有版本仍无法定位影响时扩大至四级。
- `handoff.open` 保留历史线索，须另查当前处理状态。新证据到位、单项 `unresolved=false` 或已报 `resolved` 都不会自动销项。汇报前逐项核对项目中实际处理和复验依据，已解决的注明依据，不当作新缺口重复追问。没有恢复到记录且 `open` 为空时，明确说明历史范围未知。以获授权的同对象、同范围实际复核结果为准，保留旧记录和新结论，不直接改写回执或摘要。交付时只汇报与创作者决定有关的变化、已核实项和缺口。
