# 选读与续读方法

从 [Skill 入口](../SKILL.md)确定本次要交付什么。没有脚本时使用[随包正文](standard/standard.md)的目录及条款关联。具备脚本能力时，从包目录运行 [read_notice.py](../scripts/read_notice.py)。只读、本地、无持久缓存。用独立参数传入经过核实的数据。不要把作品正文、个人身份、绝对路径或授权文件放进参数。

## 先选范围，再选深度

按[检查深度](standard/standard.md#check-depth)判断本次需要做什么。阶段结果中的 `check_plan` 提示日常自检、专项深入核查及完整验证需求。核实原因和待查条件，主动补查未被信号捕捉的疑点。局部建议不能代替整版检查，读取范围和四级复核另行判断。

问题明确时可直接取正文。例如，创作者说 AI 整理了本人口述的故事，先用 `python3 -B scripts/read_notice.py --stage script --task narration --facts '{"ai":true}' --level core` 查撰稿关系。别从文字来源推断声轨来源。

**跨入口查询统一显式加 `--level core`。** 独立的 `reader.py` 仅按阶段或整组编号查询、未带深度等增强参数时，保留原有完整组格式。Skill 的 `scripts/read_notice.py` 默认按核心单元返回。对照两边结果时，使用同一版、同一深度、同一组条件和同一上下文，不依赖默认值。

1. 用 `--catalog` 查阶段、任务、事实、作品字段和编号。输入区分大小写。事实为 JSON 布尔值或 `null`。同次只用一个阶段，局部任务可重复 `--task` 合并查询。已知编号时改用一个或多个 `--id`，按编号只取条文，不传阶段、任务、事实或作品更新参数。
2. 局部问题先看任务是否覆盖全部判断。口播**撰稿**查 `narration`，配音、配乐查 `audio`，角色重绘查 `character`，代码动画查 `animation-code`，事实、观点与推测查 `attribution`。查材料及采用依据用 `materials`，查分支和恢复用 `resume`，复核影响查 `review`，其余任务为 `reading`、`ar`、`timing`、`sensory`、`series`、`entry`。例如配音替换影响来源与接续时，同时查 `audio` 和 `timing`，还要全面梳理系列资产时加 `series`。只核某条共用约定可另查 `--id series`，不用为单条换轨展开所有创作方式。
3. `--level index` 只看目录和缺口，默认 `core` 才读核心正文。需要测量方法时用 `--level technical`，需要对照案例再用 `--level examples`，特定争议可直接查编号。用 `--level technical --brief` 可预览技术层。预览和索引不返回已读回执。查询清楚且可完整接收时直接读正文。
4. 核对 `direct`（直接选中）、`included`（含关联项）、`deferred`（阶段内暂未展开）、`pending_facts` 和 `pending`（未知条件与相关条款）。局部任务不会自动展开所有已知事实。若影响决定，补读具体条文或取消局部限制。编号查询不排查阶段事实，不能凭空的待核实清单排除风险。

## 主动补读

局部阶段查询后，检查顶层 `required_followups` 数组。每项的 `fact` 是已确认的触发条件，`reason` 说明原因，`rules` 列出需补读的编号。由 AI 合并编号、去重，用一次或分批 `--id ... --id ... --level core` 补齐正文，核对 `included` 中的依赖。用当前上下文仍持有的同版完整条款处理重合部分。查号回执单独保留，不能替代阶段回执或扩大已核查的作品范围。

未核实的条件仍看 `pending_facts`、`pending`。补读列表为空也要看实际材料和 `deferred`。缺条文就补读，缺作品证据就补查或注明待核实。需要整版结论时，按[复核方法](review.md)去掉局部限制，重新按阶段查询。

例如分镜里用道具标识生成景物。下列第一行预览范围，第二行读本轮正文，第三行补查 AI 来源和披露。实际运行时按返回的编号补齐。需要比较作品时，按[续查方法](continuity.md)在第二行加入定位和材料上下文。

```sh
python3 -B scripts/read_notice.py --stage board --task ar --task attribution --facts '{"ai":true,"reality":true,"notice":true,"story":true,"ar":true}' --level index
python3 -B scripts/read_notice.py --stage board --task ar --task attribution --facts '{"ai":true,"reality":true,"notice":true,"story":true,"ar":true}' --level core
python3 -B scripts/read_notice.py --id packaging --id ai-role.disclosure --level core
```

## 选择输入方式

有材料时按[材料核对](materials.md)取证。作品可定位且需要版本比较、材料核对或续查时，按[续查方法](continuity.md)整理输入。每轮 `--stage` 都要重新给出当前已知的 `--facts`，未交代的事实按未知处理。系列带上 `series=true`。确需核对中国大陆发布要求时给 `cn=true`，确认不适用才填 `false`，地区不明时保留未知。不能按文稿语言推断适用地区。按实际地区、渠道、主体和时点另核适用要求。局部更新只缩小作品摘要的提交范围。不要借此丢掉已知的 AI 素材、入口、承诺等条件。工作摘要用非空短标识或内容摘要，依据用可回查的非敏感记录编号。

- **定位。** `project episode version entry target` 对应作品、集数、版本、实际入口和局部对象。使用 `--context` 时必须有作品、版本和入口，系列还要有集数。独立作品不填 `episode`，不得把内部编号当作集号。只在要单独追踪镜头时设置 `target`，不要为描述改动部位而反复改它。多个入口或分支分别保留对照记录。
- **材料。** `text timing picture sound sources promise evidence` 对应文字、时间、画面、声音、来源、承诺和验证依据。确保同一字段的对象和比较口径一致。例如前次用整集字幕摘要，本轮也用整集字幕摘要，具体哪句变化另行定位。
- **快照。** 初次、换版、换入口或需要完整核查时用默认的 `--update snapshot`。同一对象换版可带上次回执比对，并重交新版资料。只有版本号改变且影响未定位时先按完整范围安排，查清后凭依据收回。换作品、集或独立入口另建快照。新入口首次查询不用其他入口的 `--since`，另查原未结事项。
- **局部更新。** `--update partial` 仅用于本轮确实持有正文、提供了唯一匹配阶段回执、相同项目或集、明确同版本、相同入口与对象。重报原定位，只更新涉及字段。省略的其他材料列在 `outside`，之前未解决的缺口仍要查。当前确实未知的材料可用 `null` 标明，定位项不能传 `null`。
- **确认移除。** 有据确认整项移除才用 `--removed '{"sound":"silent-export-check"}'`。仅支持 `text timing picture sound sources promise`。证据失效时更新 `evidence`，如待查则传 `null`。同一字段不能又传又移除。只替换片头配乐或一句语音时更新 `sound` 和相关来源，分别查还在用什么。缺件、静音播放或尚未制作均不能直接认定移除。

## 取文和分批

1. 对照 `edition`、`source` 和 `to_read`，把 `rules` 中各单元的 `clauses` 按原顺序读全，包括文字、表头与各行。索引、摘要、预览、截断输出都不能算作完整已读。无法一次接收时，先留阶段索引中的未知项和完整范围，再按编号分批读齐 `included`，另据作品记录核对差异。
2. `reused` 仅能引用同一有效上下文里仍然可以取得的完整条款。只确认部分条文丢失时加 `--forget reading` 等对应编号。检查 `left_scope`，退出本轮不代表问题已解决。换会话或上下文压缩后不能确认持有正文时重取。
3. 单纯查号或不含作品上下文的旧查询可用 `--session` 配 `--since -`，将同类回执或上轮完整响应作为标准输入。查号回执不用于作品对照。带 `--context` 的作品查询只用候选池续查，不把它的响应交给 `--since`。脚本无持久缓存。

## 发生变化后

每次都看 `recheck` 和作品记录。换版后可能完全不需补读条文，但仍要逐段核实时序、素材、声明与承诺。无论采用何种读取深度，正式判断须回到完整发布版本及对应材料，按[复核方法](review.md)处理。
