"""按阶段、事实或规则标识读取预录视频内容提示规范。仅使用 Python 标准库。"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys

SOURCE = Path(__file__).with_name("standard.json")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("存在重复的 JSON 键")
    return result


def expand(rules, roots):
    selected, visiting = set(), set()

    def add(key):
        if key in selected:
            return
        if key in visiting:
            raise ValueError(f"依赖循环 {key}")
        visiting.add(key)
        for dep in rules[key]["requires"]:
            add(dep)
        visiting.remove(key)
        selected.add(key)

    for key in roots:
        add(key)
    return [key for key in rules if key in selected]


def validate(data):
    notice = data.get("license", {})
    if (not isinstance(notice, dict) or notice.get("id") != "yunxia-license"
            or notice.get("policy") != "follow"
            or not all(isinstance(notice.get(k), str) and notice[k].strip()
                       for k in ("version", "licensor", "attribution", "notice", "url", "sha256"))
            or not re.fullmatch(r"https://raw\.githubusercontent\.com/XiaTian-X/GuiXia/[0-9a-f]{40}/LICENSE\.md", notice["url"])
            or not re.fullmatch("[0-9a-f]{64}", notice["sha256"])
            or any(notice[k] not in notice["notice"] for k in ("version", "licensor", "attribution"))):
        raise ValueError("请核对本版规范的许可范围、选版声明和固定全文入口")
    rules = data["rules"]
    if not rules or data["id"] != "video-notice" or not re.fullmatch(
            r"v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:-[a-z]+\.[0-9]+)?", data["edition"]):
        raise ValueError("版本不符或缺规则")
    for key, group in rules.items():
        if not group["items"] or group["kind"] not in data["kinds"]:
            raise ValueError(f"内容或类型有误 {key}")
        for field, choices in [("stages", data["stages"]), ("when_any", data["facts"]),
                               ("requires", rules)]:
            values = group[field]
            if (not isinstance(values, list) or len(set(values)) != len(values)
                    or not set(values) <= choices.keys()):
                raise ValueError(f"不明或重复的取值 {key}.{field}")
        for item in group["items"]:
            if item["type"] == "table":
                fields = set(item["fields"])
                if not fields or not item["rows"] or any(
                        set(row) - {"code"} != fields for row in item["rows"]):
                    raise ValueError(f"表格字段有误 {item['name']}")
    expand(rules, rules)
    # 按需读取时，来源和系列规则不能被意外移出某个阶段或更换触发条件。
    for fact, key in (("ai", "ai-role"), ("series", "series"), ("cn", "external")):
        if (rules[key]["when_any"] != [fact] or set(rules[key]["stages"]) != set(data["stages"])):
            raise ValueError(f"请核对 {key} 的触发条件与阶段")
    for stage in ("final", "publish"):
        baseline = select(data, stage, dict.fromkeys(data["facts"], False), [])
        if not {"minimum", "checklist", "flash", "sensory", "platform", "release"} <= set(baseline["included"]):
            raise ValueError("最低检查遗漏")
    if any(not data["reading"][k] or not data["reading"][k].keys() <= data["facts"].keys()
           for k in ("targeted", "consider")):
        raise ValueError("专项核查信号无效")
    # 本规范 C.1 边界算例的回归检查。参数变化时需一并复核文字及算例。
    flash = rules["flash"]
    params = flash["parameters"]
    if any(type(params[k]) is not int for k in ("window", "transitions_per_flash", "threshold")):
        raise ValueError("本规范的窗口、交替变化次数和次数线须为整数")
    if not (params["time_source"] == "presentation_timestamp"
            and params["time_unit"] == "second" and params["window"] == 1
            and params["start_inclusive"] is True and params["end_inclusive"] is False
            and params["step"] == "sliding" and params["operator"] == ">"
            and params["transitions_per_flash"] == 2 and params["threshold"] == 3
            and params["hit"] == "reduce_or_assess" and params["unknown"] == "pending"):
        raise ValueError("闪烁参数与本规范 C.1 算例不符")
    prose = "".join(item.get("text", "") for item in flash["items"])
    if not all(token in prose for token in ("任意连续一秒内超过三次闪烁", "[t, t + 1 秒)",
                                             "含起点、不含终点", "七次计 3.5 次")):
        raise ValueError("请核对本规范 C.1 与初筛参数")


def select(data, stage, facts, ids):
    rules = data["rules"]
    if not isinstance(facts, dict) or not facts.keys() <= data["facts"].keys():
        raise ValueError("未知事实或输入不是 JSON 对象，见 --list")
    if any(v is not None and type(v) is not bool for v in facts.values()):
        raise ValueError("事实只接受 true、false、null")
    roots, pending, considered = list(dict.fromkeys(ids)), {}, set()
    for key, group in rules.items():
        if stage not in group["stages"]:
            continue
        flags = group["when_any"]
        considered.update(flags)
        if not flags or any(facts.get(f) is True for f in flags):
            roots.append(key)
        elif any(facts.get(f) is None for f in flags):
            pending[key] = [f for f in flags if facts.get(f) is None]
    selected = expand(rules, roots)
    return {
        "edition": data["edition"], "stage": stage, "facts": facts,
        "direct": roots, "included": selected,
        "pending_facts": [f for f in data["facts"] if f in considered and facts.get(f) is None]
                         if stage else None,
        "pending": {k: v for k, v in pending.items() if k not in selected},
        "limits": data["usage"]["limits"],
        "rules": {k: rules[k] for k in selected},
    }


def check_plan(data, args, facts, work):
    """只列本阶段的检查建议，不推断证据或通过状态。"""
    signals = data["reading"]["targeted"]
    reasons = {k: text for k, text in signals.items() if facts.get(k) is True}
    conditional = {k: text for k, text in data["reading"]["consider"].items() if facts.get(k) is True}
    local = args.task or args.update == "partial" or "target" in work
    whole = args.stage in ("final", "publish") and not local
    checks = ["daily"] if whole else []
    if reasons:
        checks.append("targeted")
    if facts.get("formal") is True:
        checks.append("full")
    return dict(scope="local" if local else "edition" if whole else "planning",
                checks=checks, reasons=reasons, consider=conditional,
                pending=[k for k in signals if facts.get(k) is None],
                note="按所给条件建议。遗漏的疑点仍须另查。未执行检测或验收。")


def render(data):
    blocks = []
    for key, group in data["rules"].items():
        blocks.append(f'<a id="rule-{key}"></a>')
        last, count = None, 0
        for item in group["items"]:
            kind = item["type"]
            if kind == "metadata":
                blocks.extend(["# " + data["title"], "**" + data["scope"] + "**"])
                code = chr(96)
                text = (f"{code}{data['edition']}{code}　{data['date']}（北京时间）　"
                        f"{data['status']}\n\n"
                        f"[结构化规则源]({SOURCE.name}) · [查询脚本]({Path(__file__).name})"
                        " · 阅读稿由规则源生成")
            elif kind == "anchor":
                text = '<a id="' + item["id"] + '"></a>'
            elif kind == "heading":
                text = "#" * item["depth"] + " " + item["title"]
            elif kind == "table":
                fields = item["fields"]
                rows = [fields.values(), ["---"] * len(fields)]
                rows += [[row[f] for f in fields] for row in item["rows"]]
                text = "\n".join("| " + " | ".join(row) + " |" for row in rows)
            elif kind == "index":
                lines = ["| 筛选条件 | 涉及的规则组 |", "| --- | --- |"]
                for fact, meaning in data["facts"].items():
                    links = [f"[{g['title']}](#rule-{k})" for k, g in data["rules"].items()
                             if fact in g["when_any"]]
                    lines.append(f"| {meaning} | {' · '.join(links)} |")
                text = "\n".join(lines)
            else:
                count = count + 1 if last == kind else 1
                prefix = {"paragraph": "", "example": "> ", "step": f"{count}. ",
                          "bullet": "- "}[kind]
                text = prefix + item["text"]
                if kind == last and kind != "paragraph":
                    text = blocks.pop() + ("\n>\n" if kind == "example" else "\n") + text
            blocks.append(text)
            last = kind
    license_info = data["license"]
    blocks.extend(['<a id="license"></a>', '## 许可与署名',
                   license_info["notice"] + f' [许可全文]({license_info["url"]})'])
    return "\n\n".join(blocks) + "\n"


# Build independently readable units from the same material used by render().
# The original group API remains available without the new query options.
def body(items):
    result = []
    for item in items:
        kind = item["type"]
        if kind == "table":
            result.append({field: item[field] for field in ("name", "fields", "rows")})
        elif "text" in item:
            result.append(item["text"])
        elif kind == "heading":
            result.append(item["title"])
    return result


def units_for(data):
    units, aliases = {}, {}
    for key, group in data["rules"].items():
        parts = group.get("parts")
        if not parts:
            units[key] = dict(title=group["title"], kind=group["kind"],
                              requires=group["requires"], clauses=body(group["items"]))
            if "parameters" in group:
                units[key]["parameters"] = group["parameters"]
            continue
        fragments = {name: [] for name in parts}
        for item in group["items"]:
            if "split_by" not in item:
                fragments[item["part"]].append(item)
                continue
            rows = {r["code"]: r for r in item["rows"]}
            used = []
            for name, ids in item["split_by"].items():
                fragments[name].append(dict(item, rows=[rows[k] for k in ids]))
                used.extend(ids)
            if len(used) != len(item["rows"]) or sorted(used) != sorted(rows):
                raise ValueError(f"{key} 子条款漏行或重复")
        aliases[key] = [f"{key}.{name}" for name in parts]
        for name, part in parts.items():
            rules = body(fragments[name])
            if not rules:
                raise ValueError(f"空子条款 {name}")
            units[f"{key}.{name}"] = dict(title=part["title"], kind=group["kind"],
                requires=list(dict.fromkeys(group["requires"] + part["requires"])), clauses=rules)
    return units, aliases


def check_routing(data, units, aliases):
    index = data["reading"]
    if index["levels"] != ["index", "core", "technical", "examples"]:
        raise ValueError("读取深度定义不匹配")
    if set(units).intersection(aliases) or not index["impact"].keys() <= index["work_fields"].keys():
        raise ValueError("编号冲突或未知作品字段")
    for key, unit in units.items():
        if not set(unit["requires"]) <= units.keys() or not unit["clauses"]:
            raise ValueError(f"读取单元不完整 {key}")
    expand(units, units)
    for name, task in index["tasks"].items():
        if (not task["focus"] or not set(task["focus"]) <= units.keys() | aliases.keys()
                or not set(task["related"]) <= units.keys() | aliases.keys()):
            raise ValueError(f"任务路由有误 {name}")
    for fact, followup in index["followups"].items():
        targets = followup["rules"]
        if (fact not in data["facts"] or not isinstance(targets, list) or not targets
                or len(set(targets)) != len(targets) or not set(targets) <= units.keys()
                or not isinstance(followup["reason"], str) or not followup["reason"].strip()):
            raise ValueError(f"补读条件或条款有误 {fact}")
    for depth, options in index["supplements"].items():
        if depth not in ("technical", "examples"):
            raise ValueError(f"未知补充层 {depth}")
        for option in options:
            for field in ("for_any", "add"):
                if not set(option[field]) <= data["rules"].keys():
                    raise ValueError("补充资料引用有误")


def resolve(data, units, aliases, stage_scope, tasks, ids, level, review=False, handoff=False):
    cfg = data["reading"]
    roots = list(ids)
    if tasks:
        for name in tasks:
            task = cfg["tasks"][name]
            roots.extend(task["focus"])
            roots.extend(k for k in task["related"] if k.split(".")[0] in stage_scope)
    elif not ids:
        roots = list(stage_scope)
    def expanded(keys):
        return expand(units, (x for k in keys for x in aliases.get(k, [k])))
    if review:
        roots.append("recheck")
    if handoff:
        roots.extend(["versions","restore"])
    core = expanded(roots)
    groups = {k.split(".")[0] for k in core}
    added = []
    for depth in cfg["levels"][2:cfg["levels"].index(level)+1]:
        for option in cfg["supplements"][depth]:
            if groups.intersection(option["for_any"]):
                added.extend(option["add"])
    return list(dict.fromkeys(roots)), expanded(core + added)


def required_followups(data, units, facts, deferred, known):
    """只给出查阅线索，不把建议补读的单元登记为已读。"""
    missing = set(deferred) - known
    result = []
    for fact, route in data["reading"]["followups"].items():
        if facts.get(fact) is not True:
            continue
        roots = [key for key in route["rules"] if key in deferred]
        rules = [key for key in roots if key in missing]
        # 已持有主条款时，--forget 仍可能使它的依赖需要重读。
        covered = set(expand(units, rules))
        rules.extend(key for key in expand(units, roots) if key in missing and key not in covered)
        if rules:
            result.append(dict(fact=fact, reason=route["reason"], rules=rules))
            missing.difference_update(rules)
    return result


def checksum(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# Receipts are caller-held hints, never evidence of compliance or authentication.
def conflicting_episode(facts, work):
    return facts.get("series") is False and "episode" in work


def previous(raw, session, source, edition, units, data):
    if raw is None:
        return {}, "initial"
    if not isinstance(raw, dict):
        raise ValueError("上次回执应为 JSON 对象")
    state = raw.get("receipt", raw)
    if not isinstance(state, dict) or "digest" not in state:
        raise ValueError("缺少回执。索引或摘要不代表已读，移除 --since 后重新读取")
    payload = {k: v for k, v in state.items() if k != "digest"}
    if (checksum(payload) != state["digest"] or "stage" not in payload
            or type(payload.get("protocol")) is not int):
        return {}, "invalid_receipt"
    for field, expected in (("protocol", 3), ("session", session),
                            ("edition", edition), ("source", source)):
        if payload.get(field) != expected:
            return {}, field + "_changed"
    if not all(isinstance(payload.get(k), dict) for k in ("scope", "facts", "work")):
        return {}, "invalid_receipt"
    if not all(isinstance(payload.get(k), list) and all(isinstance(u, str) for u in payload[k])
               for k in ("active", "loaded")):
        return {}, "invalid_receipt"
    if not set(payload["active"]) <= set(payload["loaded"]) <= units.keys():
        return {}, "invalid_units"
    if payload["scope"].get("mode") not in ("stage", "task", "id"):
        return {}, "invalid_receipt"
    fields = data["reading"]["work_fields"]
    if (not payload["work"].keys() <= fields.keys()
            or not payload["facts"].keys() <= data["facts"].keys()
            or conflicting_episode(payload["facts"], payload["work"])
            or any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v)
                   for v in payload["work"].values())
            or any(v is not None and type(v) is not bool for v in payload["facts"].values())):
        return {}, "invalid_receipt"
    for k in ("gaps", "retired"):
        value = payload.get(k)
        if not isinstance(value, list) or not all(isinstance(v, str) and v in fields for v in value):
            return {}, "invalid_receipt"
    scope = payload["scope"]
    for key, allowed in (("tasks", data["reading"]["tasks"].keys()),
                         ("ids", units.keys() | data["rules"].keys())):
        values = scope.get(key)
        if (not isinstance(values, list) or not all(isinstance(k, str) and k in allowed for k in values)
                or len(values) != len(set(values))):
            return {}, "invalid_receipt"
    if ((scope["mode"] == "task") != bool(scope["tasks"])
            or (scope["mode"] == "id") != bool(scope["ids"]) or not payload["active"]
            or any(len(payload[k]) != len(set(payload[k])) for k in ("active","loaded","gaps","retired"))):
        return {}, "invalid_receipt"
    immutable = set(data["reading"]["review"]["identity"]) | {"version","evidence"}
    if not set(payload["retired"]) <= payload["work"].keys() - immutable:
        return {}, "invalid_receipt"
    extent = payload.get("extent")
    if not isinstance(extent, dict):
        return {}, "invalid_receipt"
    if payload["scope"]["mode"] != "id":
        if not isinstance(extent.get("origin"), str) or not re.fullmatch("[0-9a-f]{64}", extent["origin"]):
            return {}, "invalid_receipt"
        if (payload["stage"] not in data["stages"] or type(extent.get("level")) is not int
                or not 1 <= extent["level"] <= 4 or not isinstance(extent.get("dimensions"), list)
                or any(k not in data["reading"]["review"]["dimensions"] for k in extent["dimensions"])):
            return {}, "invalid_receipt"
    if (not isinstance(payload.get("open",[]),list)
            or not all(isinstance(k,str) and k for k in payload.get("open",[]))
            or not isinstance(payload.get("refs",{}),dict)
            or not all(isinstance(v,str) and re.fullmatch("[0-9a-f]{64}",v)
                       for v in payload.get("refs",{}).values())):
        return {}, "invalid_receipt"
    return payload, "continued"


def rows_by_code(data, group, name):
    table = next(t for t in data["rules"][group]["items"] if t.get("name") == name)
    rows = {row["code"]: row for row in table["rows"]}
    if len(rows) != len(table["rows"]):
        raise ValueError(f"重复标识 {name}")
    return rows


def review_catalog(data):
    cfg = data["reading"]["review"]
    changes = rows_by_code(data, "changes", "change-states")
    levels = rows_by_code(data, "reach", "review-levels")
    dimensions = rows_by_code(data, "reach", "impact-dimensions")
    if (list(levels) != cfg["levels"] or cfg["levels"] != ["local", "linked", "special", "full"]
            or set(changes) != {"initial", "supplement", "missing", "changed", "removed", "unchanged"}
            or dimensions.keys() != cfg["dimensions"].keys() or len(dimensions) != 6
            or set(cfg["updates"]) != {"partial", "snapshot"}
            or cfg["identity"] != ["project", "episode", "entry", "target"]):
        raise ValueError("第 12 章与复核元数据不一致")
    signals = cfg["signals"]
    if not {"bounded", "resolved", "lost", "requested", "new_entry", "first_release",
            "recut", "unbounded"} <= signals.keys():
        raise ValueError("缺少复核条件")
    for code, item in signals.items():
        level = item["level"]
        if (type(level) is not int or not 1 <= level <= 4 or
                not set(item["dimensions"]) <= dimensions.keys() or
                (code in ("lost", "requested", "new_entry", "first_release", "recut", "unbounded")
                 and level != 4)):
            raise ValueError(f"复核条件有误 {code}")
    return dict(updates=cfg["updates"], states={k: r["label"] for k, r in changes.items()},
                levels={i: row["label"] for i, row in enumerate(levels.values(), 1)},
                dimensions={k: r["label"] for k, r in dimensions.items()},
                signals={k: v["label"] for k, v in signals.items()})


def markers(raw, choices, name, nullable=False):
    if not isinstance(raw, dict) or not raw.keys() <= set(choices):
        raise ValueError(f"{name} 需要已知字段组成的 JSON 对象，请查 --catalog")
    for key, value in raw.items():
        if nullable and value is None:
            continue
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name}.{key} 应为非空短标识或依据摘要")
    return {k: checksum(v) if v is not None else None for k, v in raw.items()}


def compare_work(cfg, before, raw, removed, update):
    fields = cfg["work_fields"]
    identity = cfg["review"]["identity"]
    locators = set(identity) | {"version"}
    work = markers(raw, fields, "work", nullable=True)
    gone = markers(removed, fields.keys() - locators - {"evidence"}, "removed")
    if work.keys() & gone.keys():
        raise ValueError("同一项不能既提交又确认移除。局部替换请提供新摘要")
    if any(k in work and work[k] is None for k in locators):
        raise ValueError("对象标识不能是 null")
    old = before.get("work", {})
    gaps = set(before.get("gaps", []))
    retired = set(before.get("retired", []))
    previous_keys = old.keys() | gaps
    # A missing locator cannot identify a new object. A shot change does not
    # retire a wider review of the same episode, version and viewing entry.
    switch = any(k in old and k in work and work[k] != old[k]
                 for k in ("project", "episode"))
    incomplete = [] if switch else [
        k for k in ("project", "episode", "version", "entry") if k in old and k not in work]
    different = [k for k in identity if previous_keys and old.get(k) != work.get(k)
                 and (not switch or k in work)]
    comparable = bool(previous_keys) and not different and not incomplete
    version_changed = (not switch and "version" in old and "version" in work
                       and old["version"] != work["version"])
    same_version = (comparable and "version" in work and old.get("version") == work["version"]
                    and ("episode" in work or "project" in work))
    if update == "partial" and not same_version:
        raise ValueError("局部更新须有同一有效阶段回执，重报项目或集、版本及原入口和对象。换版或失去基线请先用 snapshot")
    current, absent, tombstones, status, outside = {}, [], [], {}, []
    # Keep a comparison value only in the same version. A missing observation
    # stays marked as a gap even when we retain its last comparable value.
    for key in fields:
        existed = key in previous_keys and comparable
        if key in gone:
            current[key] = gone[key]
            tombstones.append(key)
            if existed and key in retired:
                status[key] = ("unchanged" if key not in gaps and old[key] == gone[key]
                               else "supplement")
            else:
                status[key] = "removed"
        elif work.get(key) is not None:
            current[key] = work[key]
            if not comparable:
                status[key] = "initial"
            elif key not in old:
                status[key] = "supplement"
            elif key in retired or work[key] != old[key]:
                status[key] = "changed"
            else:
                status[key] = "supplement" if key in gaps else "unchanged"
        elif existed or key in work or key in incomplete:
            skipped = update == "partial" and key not in work
            if skipped:
                outside.append(key)
            else:
                status[key] = "missing"
            if not skipped or key in gaps:
                absent.append(key)
            if comparable and old.get("version") == work.get("version") and key in old:
                current[key] = old[key]
                if key in retired:
                    tombstones.append(key)
    return (dict(work=current, gaps=absent, retired=tombstones),
            dict(update=update, field_status=status, outside=outside, missing=absent,
                 changed_fields=[k for k, v in status.items() if v == "changed"],
                 removed_fields=[k for k, v in status.items() if v == "removed"],
                 identity_changes=different, missing_identity=incomplete, comparable=comparable,
                 new_branch=switch, version_changed=version_changed, same_version=same_version,
                 keep_extent=not switch and (bool(incomplete) or (not version_changed and "entry" not in different))))


def assess(data, before, comparison, signals, stage, facts, mode, snapshot, retained=None):
    cfg = data["reading"]
    spec = cfg["review"]
    catalog = review_catalog(data)
    impacts = markers(signals, spec["signals"], "impact")
    notes = []
    reasons = []
    def add(level, why):
        reasons.append({"level": level, "reason": why})

    old_facts = before.get("facts", {})
    compare_facts = "facts" in before and not comparison["identity_changes"] and not comparison["missing_identity"]
    fact_delta = [k for k in data["facts"] if compare_facts and old_facts.get(k) != facts.get(k)]
    status = comparison["field_status"]
    updated = comparison["changed_fields"] + comparison["removed_fields"]
    supplied = [k for k, v in status.items() if v == "supplement"]
    missing = comparison["missing"]
    different = comparison["identity_changes"]
    same = comparison["same_version"]
    if not comparison["comparable"]:
        notes.append("先建立当前对象依据。若已有版本经追查仍无法定位修改，按 lost 扩大到四级。")
    if comparison["missing_identity"]:
        notes.append("本轮定位不完整。先从原件和作品记录补齐定位再查，不签发替代回执或记录。")
    elif different:
        notes.append("对象或入口不同，分开核查。历史证据只按适用范围引用。")
    if missing:
        notes.append("补查本轮缺项。旧摘要仅供比较，缺失不能证明移除或继续有效。")
    if supplied:
        notes.append("核实补充信息是补录还是新采用，重看原结论和排除理由。")
    if comparison["removed_fields"]:
        notes.append("按移除依据查其他轨道、画面、字幕、独立版本及声明残留。")
    if fact_delta:
        notes.append("事实输入有差异，含转为未知或新获确认。重查条件、排除理由及原声明。")
    # Recommendations describe what to inspect, never automatic approval.
    related = set(updated + supplied + ([] if comparison["new_branch"] else different))
    if missing or ((related - {"version", "evidence"} or fact_delta) and "bounded" not in impacts):
        add(2, "先核对直接关联项，查明影响是否止于本处。")
    if ("entry" in different and not comparison["new_branch"]
            and before["work"].get("entry") and status.get("entry") == "initial"):
        add(4, "切换了已登记的观看入口，按独立入口核对。")
    if comparison["version_changed"]:
        notes.append("换版不继承通过结论，重核差异及相邻位置。")
        if not (set(impacts) - {"resolved"}):
            add(4, "版本已变而未说明影响边界，先按整版安排，定位后可凭依据收回。")
    if stage in ("final", "publish") and mode == "stage":
        add(4, "对成片或发布版本逐项完成最低核查。")
    for signal in impacts:
        if signal != "resolved":
            item = spec["signals"][signal]
            add(item["level"], item["label"])

    # Preserve the previous extent on the same branch until a reason to
    # narrow it is explicitly supplied. Keep the actual evidence in the work log.
    previous = before.get("extent", {}) if comparison.pop("keep_extent") else {}
    # A sequence of local queries cannot take ownership of a whole-episode
    # review. Its origin remains stable while the wider requirement is open.
    origin = checksum({k: snapshot["work"].get(k) for k in [*spec["identity"], "version"]})
    if "resolved" in impacts:
        if not (previous and same and previous["origin"] == origin):
            raise ValueError("须回到发起复核的同一项目或集、版本、入口和对象。必要时用原回执重查")
        if previous["level"] == 4 and comparison["update"] == "partial":
            raise ValueError("局部更新不能收回四级范围。请用原对象完整快照及核查依据")
        notes.append("按新依据复核此前分支，确认已排除或完成，重列所有仍有效的影响。")
    elif previous and previous["level"] > 1:
        # A stronger, newly established requirement owns its own wider scope.
        stronger = any(item["level"] > previous["level"] for item in reasons)
        if previous["origin"] != origin and not stronger:
            notes.append("保留原对象的复核。收回时回到原对象及其对照记录，不以当前局部依据替代。")
        if not stronger:
            origin = previous["origin"]
        add(previous["level"], "保留上轮尚未交代收回依据的范围。")
    if retained:
        add(retained["level"], "依据尚未厘清，保留这些记录中最广的复核范围。")
    if not reasons:
        add(1, "先核当前对象及不外溢的前提，发现关联立即扩围。")
    level = max(r["level"] for r in reasons)
    dimensions = set(retained["dimensions"]) if retained else set()
    if previous and "resolved" not in impacts:
        dimensions.update(previous["dimensions"])
    for key, row in spec["dimensions"].items():
        if (related.intersection(row["fields"]) or set(fact_delta).intersection(row["facts"])
                or set(missing).intersection(row["fields"])):
            dimensions.add(key)
    for code in impacts:
        dimensions.update(spec["signals"][code]["dimensions"])
    if level == 4:
        dimensions.update(spec["dimensions"])
    axes = [k for k in spec["dimensions"] if k in dimensions]
    consult = list(dict.fromkeys(k for axis in axes for k in spec["dimensions"][axis]["rules"]))
    notes.extend(v for k, v in cfg["impact"].items() if k in updated or (k in different and not comparison["new_branch"]))
    if "evidence" in supplied:
        notes.append(cfg["impact"]["evidence"])
    if level == 4:
        notes.append("对受影响版本用完整资料核对八项及阶段要求。早期只排计划，成片或发布时去掉局部任务限制。")
        consult.extend(["minimum", "checklist", "result"])
    if mode == "task" or comparison["update"] == "partial":
        notes.append("局部输入或专题查询不能交付整集结论。")
    if before and not comparison["new_branch"] and before.get("stage",stage) != stage:
        notes.append("阶段改变，补查新交付物和旧计划的衔接。")
    extent = dict(level=level, dimensions=axes)
    comparison.update(extent, needs_full_query=level == 4 and (
                          mode != "stage" or stage not in ("final", "publish")
                          or comparison["update"] != "snapshot"),
                      label=catalog["levels"][level], reasons=reasons,
                      changed_facts=fact_delta, checks=notes, consult=consult,
                      limits=spec["record"])
    return dict(extent, origin=origin)


def handoff_catalog(data):
    spec = data["reading"]["handoff"]
    stages = rows_by_code(data, "materials", "material-stages")
    checks = rows_by_code(data, "materials", "material-checks")
    states = rows_by_code(data, "materials", "material-states")
    roles = rows_by_code(data, "versions", "version-roles")
    if (stages.keys() != data["stages"].keys()
            or set(checks) != {"file", "link", "content", "evidence"}
            or set(states) != {"ready","planned","unneeded","missing","pending","stale"}
            or set(roles) != {"working","approved","used","delivered","published","authorized"}
            or roles.keys() != spec["proofs"].keys()
            or spec["locator"] != ["project","episode","version","entry","target"]
            or any(not kinds or set(kinds).intersection(spec["hints"])
                   for kinds in spec["proofs"].values())):
        raise ValueError("材料、版本或定位规则不完整")
    return dict(spec, checks={k:v["label"] for k,v in checks.items()},
                states={k:v["label"] for k,v in states.items()},
                roles={k:v["label"] for k,v in roles.items()})


def token(value, field):
    if not isinstance(value, str) or not value.strip() or value.strip() != value or len(value) > 160:
        raise ValueError(f"{field} 需非空短标识，前后不留空格")
    return value


def check_dict(obj, allowed, field):
    if not isinstance(obj, dict) or not obj.keys() <= set(allowed):
        raise ValueError(f"{field} 须为已知字段组成的对象，见 --catalog")


def material_state(spec, row):
    check_dict(row, spec["material_fields"], "materials")
    name = token(row["id"], "id")
    need = row["need"]
    if need not in spec["need"] or ("when" in row and need != "conditional"):
        raise ValueError("need 未知或 when 未配合 conditional")
    checks, skip = row.get("checks", {}), row.get("skip", {})
    for obj in (checks, skip):
        check_dict(obj, spec["checks"], "checks/skip")
    if checks.keys() & skip.keys():
        raise ValueError("同一检查不能既提交又排除")
    for reason in skip.values():
        token(reason,"skip")
    for key in ("ref","object","version"):
        if key in row:
            token(row[key],key)
    if "evidence" in skip:
        raise ValueError("须核实依据，不可排除 evidence")
    for value in [row.get("present"), row.get("when"), *checks.values()]:
        if value is not None and type(value) is not bool:
            raise ValueError("材料条件和检查只接受布尔或 null")
    for field in ("planned","stale"):
        if field in row and type(row[field]) is not bool:
            raise ValueError("planned 和 stale 须为布尔值")
    present = row.get("present")
    if present is True and row.get("planned"):
        raise ValueError("区分已有原件与尚未制作的产物")
    condition = row.get("when") if need == "conditional" else need == "required"
    gaps = [key for key in spec["checks"] if key not in skip and checks.get(key) is not True]
    if condition is False:
        state = "planned" if row.get("planned") else "unneeded"
    elif row.get("stale"):
        state = "stale"
    elif row.get("planned"):
        state = "planned"
    elif condition is None:
        state = "pending"
    elif present is False:
        state = "missing"
    elif present is not True or not row.get("ref") or gaps or checks.get("evidence") is not True:
        state = "pending"
    else:
        state = "ready"
    return name, dict(state=state, needed=condition, unchecked=gaps,
                      unresolved=condition is not False and state != "ready")


def inspect_materials(spec, ctx):
    items, refs, questions, issues, bindings = {}, {}, {}, set(), {}
    for row in ctx.get("materials", []):
        key, item = material_state(spec, row)
        if key in items:
            raise ValueError("同一材料标识重复，请按要回答的问题拆项")
        items[key] = item
        if item["unresolved"]:
            issues.add("material/" + key)
        if item["state"] == "ready":
            bindings[key] = (row.get("object"),row.get("version"))
            refs[key] = checksum([row["ref"], *bindings[key]])
    accepted = {kind for options in spec["proofs"].values() for kind in options}
    for row in ctx.get("versions", []):
        check_dict(row, spec["version_fields"], "versions")
        for field in spec["version_fields"]:
            token(row[field], field)
        role, kind, proof = row["role"], row["kind"], row["proof"]
        if role not in spec["proofs"] or kind not in accepted.union(spec["hints"]):
            raise ValueError("请使用目录内的版本用途和证据类型")
        group = questions.setdefault((row["object"],role), {"supported":set(),"unverified":set()})
        supported = (bindings.get(proof) == (row["object"],row["version"])
                     and kind in spec["proofs"][role])
        group["supported" if supported else "unverified"].add(row["version"])
    decisions = []
    for (obj,role), group in questions.items():
        eligible = group["supported"]
        unresolved = group["unverified"] - eligible
        status = "conflict" if len(eligible) > 1 else (
            "supported" if len(eligible) == 1 and not unresolved else "pending")
        decisions.append(dict(object=obj,role=role,status=status,supported=sorted(eligible),
                              unverified=sorted(unresolved)))
        if status != "supported":
            issues.add(f"version/{obj}/{role}")
    differences = []
    for obj in sorted({row["object"] for row in decisions}):
        answers = {q["role"]:q["supported"][0] for q in decisions
                   if q["object"] == obj and q["status"] == "supported"}
        for left,right in (("approved","used"),("approved","delivered"),("approved","published"),
                           ("used","delivered"),("used","published"),("delivered","published"),
                           ("authorized","used"),("authorized","delivered"),("authorized","published")):
            if left in answers and right in answers and answers[left] != answers[right]:
                differences.append({"object":obj, left:answers[left],right:answers[right]})
                issues.add(f"difference/{obj}/{left}/{right}")
    return items, refs, decisions, issues, differences


def validated_record(row, data):
    # Only a work snapshot. Never restore a session, a list of read units,
    # a factual flag or an approval from a previous context.
    keys = {"schema","edition","source","work","gaps","retired","extent","open","refs","digest"}
    if not isinstance(row, dict) or set(row) != keys:
        raise ValueError("records 只能传独立的 record 对象")
    if (row["schema"] != data["reading"]["handoff"]["record_schema"]
            or checksum({k:v for k,v in row.items() if k != "digest"}) != row["digest"]):
        raise ValueError("作品记录的结构版本或摘要不符，保留原记录并查证")
    fields = set(data["reading"]["work_fields"])
    check_dict(row["work"], fields, "record.work")
    if not isinstance(row["refs"],dict) or not isinstance(row["open"],list) or not isinstance(row["edition"],str):
        raise ValueError("记录中的依据或待核项有误")
    if not all(isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x)
               for x in [row["source"],*row["work"].values(),*row["refs"].values()]):
        raise ValueError("作品记录的依据摘要有误")
    if any(not isinstance(x,str) or not x for x in row["open"]):
        raise ValueError("未结项须为标识")
    for k in ("gaps","retired"):
        if not isinstance(row[k],list) or not set(row[k]) <= fields:
            raise ValueError("记录中的缺项或移除项有误")
    if not set(row["retired"]) <= row["work"].keys():
        raise ValueError("移除依据不全")
    extent = row["extent"]
    if (not isinstance(extent,dict) or set(extent) != {"level","dimensions","origin"}
            or type(extent["level"]) is not int or not 1 <= extent["level"] <= 4
            or not isinstance(extent["dimensions"],list)
            or not set(extent["dimensions"]) <= data["reading"]["review"]["dimensions"].keys()
            or not re.fullmatch("[0-9a-f]{64}",extent["origin"])):
        raise ValueError("作品记录范围有误")
    return row


def locator(spec, work):
    return {key:work.get(key) for key in spec["locator"]}


def prepare_handoff(data, args, raw, work, facts, units, source, session):
    spec = handoff_catalog(data)
    check_dict(raw, spec["fields"], "--context")
    for key in ("materials","versions","receipts","records","open"):
        if not isinstance(raw.get(key,[]),list):
            raise ValueError(f"{key} 应为数组")
    for key in ("project","version","entry"):
        token(work.get(key), "work." + key)
    if facts.get("series") is True:
        token(work.get("episode"), "work.episode")
    for key in ("episode","target"):
        if key in work:
            token(work[key], "work." + key)
    here = locator(spec,markers(work,data["reading"]["work_fields"],"work",True))
    parent = None
    if "previous_version" in raw:
        version = token(raw["previous_version"], "previous_version")
        if version == work["version"]:
            raise ValueError("前版号不能是当前版号")
        parent = dict(here,version=checksum(version))
    if raw.get("receipts") and session is None:
        raise ValueError("提供会话回执时必须指定 --session")
    candidates = {"current":{}, "prior":{}}
    records = {"current":{}, "prior":{}}
    uncertain = []
    excluded = {}
    def exclude(reason):
        excluded[reason] = excluded.get(reason,0)+1

    def branch(row, excluded_reason):
        key = locator(spec,row["work"])
        # A series candidate cannot silently become an unrelated film when
        # the caller lost its episode. Retain clues only, never its baseline.
        if (key["episode"] and not here["episode"] and facts.get("series") is None
                and key["project"] == here["project"] and key["entry"] == here["entry"]
                and (key["version"] == here["version"] or parent and key["version"] == parent["version"])
                and (not key["target"] or not here["target"] or key["target"] == here["target"])):
            uncertain.append(row)
            exclude("missing_identity")
            return None
        if key == here:
            return "current"
        if key == parent:
            return "prior"
        exclude(excluded_reason)
        return None

    for candidate in raw.get("receipts",[]):
        try:
            state, why = previous(candidate,session,source,data["edition"],units,data)
        except (ValueError,TypeError,KeyError):
            exclude("invalid")
            continue
        if not state or state["scope"]["mode"] == "id":
            exclude(why if not state else "id")
            continue
        choice = branch(state, "other_object")
        if not choice:
            continue
        candidates[choice][checksum(state)] = state
    for item in raw.get("records",[]):
        record = validated_record(item,data)
        choice = branch(record, "other_record")
        if not choice:
            continue
        records[choice][record["digest"]] = record
    key = "current" if candidates["current"] or records["current"] or parent is None else "prior"
    pool, history = candidates[key], records[key]
    # Do not let one candidate overwrite another candidate's evidence. Even
    # when no record is safe to resume, its outstanding scope still matters.
    saved_rows = [*pool.values(), *history.values(), *uncertain]
    evidence = {}
    # 无法定位时只汇总未结线索及范围，不把各集的证据视为同一集的材料。
    evidence_rows = [] if uncertain else saved_rows
    for row in evidence_rows:
        for name, digest in row.get("refs",{}).items():
            evidence.setdefault(name,set()).add(digest)
    conflicts = sorted(k for k,values in evidence.items() if len(values) > 1)
    ambiguous = len(pool) > 1 or len(history) > 1 or bool(conflicts)
    chosen = next(iter(pool.values())) if len(pool) == 1 and not ambiguous and not uncertain else {}
    record = next(iter(history.values())) if len(history) == 1 and not ambiguous and not uncertain else {}
    if chosen and record and any(chosen[k] != record[k] for k in ("work","gaps","retired","extent")):
        ambiguous, chosen, record = True, {}, {}
    origin = "ambiguous" if ambiguous else (key if chosen else "cold")
    same_source = record and record["source"] == source and record["edition"] == data["edition"]
    baseline = chosen or (record if same_source else {})
    if args.update == "partial" and (not chosen or key != "current" or (record and not same_source)):
        raise ValueError("局部更新需要唯一、同会话、同对象同版本的回执。请改用快照重新对照")
    if "resolved" in parse_json(args.impact) and not chosen:
        raise ValueError("请先重建当前快照并核实原范围，再处理收回")
    materials, refs, decisions, issues, differences = inspect_materials(spec,raw)
    history_refs = {k:next(iter(values)) for k,values in evidence.items() if len(values)==1}
    for saved in saved_rows:
        issues.update(saved.get("open",[]))
    issues.update(token(x,"open") for x in raw.get("open",[]))
    examined = {row["id"] for row in raw.get("materials",[])}
    reverify = sorted(set(conflicts) | {k for k,v in history_refs.items()
                      if (args.update != "partial" or k in examined) and refs.get(k) != v})
    if record and not same_source:
        reverify = sorted(set(reverify) | set(history_refs))
        issues.add("review/rules-changed")
    issues.update("reverify/" + k for k in reverify)
    floor = {}
    if uncertain or ambiguous or (record and not same_source):
        previous_extents = [row["extent"] for row in saved_rows]
        axes = set().union(*(item["dimensions"] for item in previous_extents))
        floor = dict(level=max(item["level"] for item in previous_extents),
                     dimensions=sorted(axes))
    if ambiguous:
        issues.add("review/ambiguous")
    result = dict(selection=origin, excluded=excluded,
                  recovery=("ambiguous" if ambiguous else
                            key if same_source else "different_rules" if record else "none"),
                  seek=rows_by_code(data,"materials","material-stages")[args.stage]["seek"],
                  materials=materials, versions=decisions, differences=differences,
                  reverify=reverify, conflicts=conflicts, retained_scope=floor,
                  open=sorted(issues), note="只检查已提供的材料与依据，不证明齐全、批准或通过。未结项由作品记录逐项核销。换会话传 records，不用旧回执恢复。")
    if uncertain:
        result.update(selection="missing_identity", recovery="missing_identity",
                      note="候选按集记录。本轮未确认集号或独立作品身份。待办和范围仅供核实，不继承材料或结论。")
    return chosen, baseline, result, dict(history_refs,**refs)


def request(data, units, aliases, source, args, facts, work, prior):
    ids, tasks = args.id or [], args.task or []
    base = select(data, args.stage, facts, [k.split(".")[0] for k in ids])
    stage_scope = base["included"] if args.stage else []
    use_context = args.context is not None
    mode = "id" if ids else ("task" if tasks else "stage")
    index_only = args.brief or args.level == "index"
    level = "core" if args.level in (None, "index") else args.level
    roots, active = resolve(data, units, aliases, stage_scope, tasks, ids, level,
                            bool(work or args.update or args.removed or args.impact or "review" in tasks), use_context)
    scope = {"mode": mode, "tasks": list(dict.fromkeys(tasks)), "ids": list(dict.fromkeys(ids))}
    session = checksum(args.session) if args.session else None
    if use_context:
        if not isinstance(work, dict):
            raise ValueError("work 须为对象")
        before, baseline, handoff, refs = prepare_handoff(
            data, args, prior, work, facts, units, source, session)
        reason = "continued" if before else "initial"
    else:
        candidate = prior.get("receipt",prior) if isinstance(prior,dict) else None
        if isinstance(candidate,dict) and ("refs" in candidate or "open" in candidate):
            raise ValueError("含作品记录的回执须用 --context。当前会话传 receipts，换会话传 records 并重读")
        before, reason = previous(prior, session, source, data["edition"], units, data)
        baseline = before
    if before and (before["scope"]["mode"] == "id") != bool(ids):
        raise ValueError("查号和阶段须分别续读，换用同类回执或重读")
    known = set(before.get("loaded", []))
    for key in args.forget or []:
        known.difference_update(aliases.get(key, [key]))
    stage_units = [u for k in stage_scope for u in aliases.get(k, [k])]
    pending = {}
    for group, flags in base["pending"].items():
        members = aliases.get(group, [group])
        unselected = [key for key in members if key not in active]
        if members == unselected:
            pending[group] = flags
        else:
            pending.update({key: flags for key in unselected})
    todo = [k for k in active if k not in known]
    if ids:
        snapshot = dict(work={}, gaps=[], retired=[])
        extent, comparison = {}, {"limits": "仅查条文，不对照作品，不判断范围。"}
    else:
        snapshot, comparison = compare_work(data["reading"], baseline, work,
                                            parse_json(args.removed), args.update or "snapshot")
        if use_context and handoff["selection"] == "missing_identity":
            comparison["missing_identity"] = ["episode"]
            comparison["field_status"]["episode"] = "missing"
            comparison["missing"].append("episode")
        extent = assess(data, baseline, comparison, parse_json(args.impact), args.stage,
                        facts, mode, snapshot, handoff["retained_scope"] if use_context else None)
        if use_context:
            handoff["open"] = sorted(set(handoff["open"]) |
                                     {"field/" + k for k in comparison["missing"]})
            if baseline and not before:
                comparison["checks"].append("已找回可比作品记录，须重核证据和未结事项。本轮重取规则。")
        if before and not comparison["new_branch"] and (before["scope"] != scope or before["active"] != active):
            comparison["checks"].append("查阅范围有变，复核本次任务与此前未结事项的衔接。")
    result = {
        "edition": data["edition"], "source": source, "stage": args.stage, "scope": scope,
        "level": "index" if index_only else level, "depth_planned": level,
        "direct": roots, "included": active,
        "deferred": [k for k in stage_units if k not in active],
        "pending_facts": base["pending_facts"], "pending": pending,
        "context": reason, "to_read": todo,
        "reused": [k for k in active if k in known],
        "left_scope": [k for k in before.get("active", []) if k not in active],
        "recheck": comparison,
        "limits": data["usage"]["limits"],
    }
    if use_context:
        result["handoff"] = handoff
    result["required_followups"] = required_followups(data, units, facts, result["deferred"], known)
    withheld = use_context and (handoff["selection"] in ("ambiguous", "missing_identity") or
                                handoff["recovery"] == "different_rules")
    if comparison.get("level") == 4 and (
            index_only or comparison["missing_identity"] or withheld or "target" in work):
        comparison["needs_full_query"] = True
    if index_only:
        if not args.brief:
            result["titles"] = {k: units[k]["title"] for k in active}
        return result
    result["rules"] = {k: units[k] for k in todo}
    if withheld:
        return result
    extra = {}
    if use_context:
        extra = dict(open=handoff["open"],refs=refs)
        record = dict(schema=data["reading"]["handoff"]["record_schema"],
                      edition=data["edition"],source=source,extent=extent,**snapshot,**extra)
        result["record"] = dict(record,digest=checksum(record))
    if session and not comparison.get("missing_identity"):
        # A compact index into immutable source units. A different source
        # invalidates all entries, so fingerprints need not be repeated per ID.
        state = dict(protocol=3, session=session, edition=data["edition"], source=source,
                     loaded=sorted(known.union(active)), active=active, stage=args.stage,
                     scope=scope, facts=facts, extent=extent, **snapshot, **extra)
        result["receipt"] = dict(state, digest=checksum(state))
    return result


def parse_json(raw):
    if raw is None:
        return {}
    return json.loads(raw, object_pairs_hook=unique)


class Once(argparse.Action):
    """Do not silently replace a scope, facts, version or session argument."""
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error(f"{option_string} 只能提供一次")
        setattr(namespace, self.dest, values)


def main():
    contents = SOURCE.read_bytes()
    source = hashlib.sha256(contents).hexdigest()
    data = json.loads(contents.decode("utf-8"), object_pairs_hook=unique)
    validate(data)
    cfg = data["reading"]
    units, aliases = units_for(data)
    check_routing(data, units, aliases)
    review_catalog(data)
    handoff_catalog(data)
    for dimension, row in cfg["review"]["dimensions"].items():
        if (not set(row["fields"]) <= cfg["work_fields"].keys() or
                not set(row["facts"]) <= data["facts"].keys() or
                not set(row["rules"]) <= units.keys()):
            raise ValueError(f"复核维度引用有误 {dimension}")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stage", action=Once, choices=data["stages"])
    mode.add_argument("--id", action="append", choices=list(data["rules"]) +
                      [k for k in units if "." in k], help="组或子条款，可重复")
    mode.add_argument("--list", action="store_true", help="完整元数据")
    mode.add_argument("--catalog", action="store_true", help="轻量目录，无正文")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--render", action="store_true")
    parser.add_argument("--facts", action=Once, help="本次完整事实，JSON 对象，不继承缺失值")
    parser.add_argument("--task", action="append", choices=cfg["tasks"], help="局部任务，可重复")
    parser.add_argument("--level", action=Once, choices=cfg["levels"], help="读取深度，index 不签发回执")
    parser.add_argument("--brief", action="store_true", help="仅预览，不表示已读")
    parser.add_argument("--work", action=Once, help="当前作品标识和版本摘要组成的 JSON 对象")
    parser.add_argument("--update", choices=cfg["review"]["updates"], action=Once,
                        help="作品资料按快照对照（默认）或只更新同一版本的局部。事实仍完整重报")
    parser.add_argument("--removed", action=Once, help="已移除的作品字段及依据标识，JSON 对象")
    parser.add_argument("--impact", action=Once, help="影响信号及其依据标识，JSON 对象。见 --catalog")
    parser.add_argument("--context", action=Once, help="可选材料、版本、回执候选与作品记录的 JSON 对象，- 从标准输入读取")
    parser.add_argument("--session", action=Once, help="当前有效上下文的临时标识，传入后返回回执")
    parser.add_argument("--forget", action="append", choices=list(dict.fromkeys([*data["rules"], *units])),
                        help="确认不再持有的组或子条款，可重复")
    parser.add_argument("--since", action=Once, help="确认仍持有正文时传上次回执或完整响应，- 表示标准输入")
    args = parser.parse_args()
    if args.context is not None:
        if not args.stage or not args.work or args.since is not None:
            parser.error("--context 仅配合 --stage 和 --work，不与 --since 同用")
    if not args.stage and any(v is not None for v in (args.update, args.work, args.removed, args.impact)):
        parser.error("作品更新和影响判断仅用于阶段查询，按编号时只取条文")
    if (args.facts is not None or args.task) and not args.stage:
        parser.error("--facts 和 --task 仅搭配 --stage")
    if args.session is not None and not args.session.strip():
        parser.error("会话标识不能为空")
    if args.forget and args.since is None and args.context is None:
        parser.error("--forget 需要上次回执")
    if args.since is not None and not args.session:
        parser.error("--since 需要 --session。不能确认正文仍在时移除 --since")
    enhanced = (args.task or args.level or args.session or args.work is not None
                or args.update or args.removed is not None or args.impact is not None
                or any("." in k for k in (args.id or [])))
    if (args.brief or enhanced) and not (args.stage or args.id):
        parser.error("请先指定 --stage 或 --id")
    if args.check or args.render:
        page = render(data)
        if args.render:
            sys.stdout.write(page)
        elif SOURCE.with_suffix(".md").read_bytes() != page.encode("utf-8"):
            raise ValueError("阅读稿与规则源不一致")
        else:
            print(f"结构及生成稿一致，共 {len(data['rules'])} 组，{len(units)} 个读取单元")
        return
    if args.catalog:
        result = {k: data[k] for k in ("edition", "stages", "facts")}
        result.update(source=source, levels=cfg["levels"], work_fields=cfg["work_fields"],
                      followups=cfg["followups"],
                      targeted=cfg["targeted"], consider=cfg["consider"],
                      review=review_catalog(data), handoff=handoff_catalog(data),
                      tasks={k: t["title"] for k, t in cfg["tasks"].items()},
                      rules={k: g["title"] for k, g in {**data["rules"], **units}.items()})
    elif args.list:
        result = {k: data[k] for k in ("edition", "usage", "stages", "facts", "kinds", "reading")}
        result["rules"] = {k: {field: row[field] for field in
                              ("title", "kind", "stages", "when_any", "requires", "parts")
                              if field in row} for k, row in data["rules"].items()}
    else:
        facts = parse_json(args.facts)
        work = parse_json(args.work)
        if not isinstance(work, dict):
            parser.error("作品资料须为 JSON 对象")
        if isinstance(facts, dict) and conflicting_episode(facts, work):
            parser.error("定位冲突，series=false 与 episode 不能并存。请先核实作品归属，独立作品不填集号，系列作品重报实际集号")
        if isinstance(facts, dict) and facts.get("formal") is True:
            if "target" in work:
                parser.error("局部对象不能用于整版正式验收。请取整版快照，独立切片按入口定位")
            if args.task or args.update == "partial" or args.stage not in ("final", "publish"):
                parser.error("正式验收须用 final 或 publish 阶段的完整查询和快照")
        if args.update == "partial" and args.since is None and args.context is None:
            parser.error("局部更新需可比较的阶段回执。先用 snapshot 建立基线")
        if enhanced:
            opt = args.context if args.context is not None else args.since
            raw = sys.stdin.read() if opt == "-" else opt
            prior = parse_json(raw) if raw is not None else None
            if args.since is not None and prior is None:
                parser.error("上次回执不能是 null")
            result = request(data, units, aliases, source, args, facts, work, prior)
        else:
            # Preserve the original complete-group query format.
            result = select(data, args.stage, facts, args.id or [])
            result["required_followups"] = []
            if args.brief:
                del result["rules"]
        if args.stage:
            result["check_plan"] = check_plan(data, args, facts, work)
    print(json.dumps(result, ensure_ascii=False, indent=None if enhanced or args.catalog else 2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, StopIteration, RecursionError) as exc:
        sys.exit(f"读取失败 {exc}")
