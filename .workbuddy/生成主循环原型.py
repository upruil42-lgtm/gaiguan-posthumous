import json
import re
from collections import Counter
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
TPL = BASE / ".workbuddy" / "主循环原型模板.html"
OUT = BASE / "盖棺-主循环原型.html"

cards = json.loads((BASE / "盖棺-事件卡库.json").read_text(encoding="utf-8"))
lib = json.loads((BASE / "盖棺-谥号字库.json").read_text(encoding="utf-8"))
scr = json.loads((BASE / "盖棺-史官书写分支树.json").read_text(encoding="utf-8"))
end = json.loads((BASE / "盖棺-结局表.json").read_text(encoding="utf-8"))
dyn = json.loads((BASE / "盖棺-朝代模板.json").read_text(encoding="utf-8"))
codex = json.loads((BASE / "盖棺-帝王图鉴.json").read_text(encoding="utf-8"))

errors = []
if len(cards["cards"]) < 42:
    errors.append(f"事件卡数异常: {len(cards['cards'])}")
if len(lib["chars"]) != 16:
    errors.append(f"谥号字数异常: {len(lib['chars'])}")
for c in lib["chars"]:
    if c["char"] not in end["legacy_effects"]:
        errors.append(f"结局表缺少 {c['char']} 的遗产效果")
if "faction_rules" not in cards:
    errors.append("事件卡库缺少派系结算规则")
if len(end.get("fate_verdicts", [])) != 5:
    errors.append("结局表缺少天命判定配置")
if "chronicle_rules" not in scr:
    errors.append("史官分支树缺少动态年表规则")
if "special_death_rules" not in end:
    errors.append("结局表缺少危局判定规则")
registered_flags = set(cards["draw_rules"]["flags"])
stat_keys = set(cards["stats"])
for e in end["special_deaths"]:
    if e["id"] != "S6" and not e.get("conds"):
        errors.append(f"{e['name']} 缺少可执行条件 conds")
    for branch in e.get("conds", []):
        for c in branch:
            if c["type"] == "flag" and c["key"] not in registered_flags:
                errors.append(f"{e['name']} 引用了未登记标记 {c['key']}")
            if c["type"] == "flag_any":
                for k in c.get("keys", []):
                    if k not in registered_flags:
                        errors.append(f"{e['name']} 引用了未登记标记 {k}")
            if c["type"] == "stat" and c["key"] not in stat_keys:
                errors.append(f"{e['name']} 引用了未知数值 {c['key']}")
    if not e.get("path"):
        errors.append(f"{e['name']} 缺少达成路径")
produced_flags = {f for c in cards["cards"] for o in c["options"] for f in (o.get("flags") or [])}
for flag, death_id in {"北伐败": "S3", "宫变": "S5", "丹毒": "S1", "藩镇坐大": "S2", "诸王争立": "S4"}.items():
    if flag not in registered_flags:
        errors.append(f"败局标记 {flag} 未登记")
    if flag not in produced_flags:
        errors.append(f"败局标记 {flag} 没有任何事件卡能产出")
    if not any(e["id"] == death_id for e in end["special_deaths"]):
        errors.append(f"败局标记 {flag} 指向不存在的结局 {death_id}")
ids = {c["id"] for c in cards["cards"]}
unlocked = {u for c in cards["cards"] for o in c["options"] for u in (o.get("unlock") or [])}
for c in cards["cards"]:
    req = c.get("require") or ""
    if req.startswith("flag:"):
        m = re.match(r"flag:(.+?)\s*(>=|<=|>|<)\s*(-?\d+)\s*$", req)
        fname = m.group(1) if m else req[5:]
        if fname not in registered_flags:
            errors.append(f"{c['id']} 前置引用了未登记标记 {fname}")
    if c.get("chain") and c["id"] not in unlocked:
        errors.append(f"连锁事件 {c['id']} 无任何选项可解锁")
    for o in c["options"]:
        for u in (o.get("unlock") or []):
            if u not in ids:
                errors.append(f"{c['id']} 解锁了不存在的卡号 {u}")

time_rules = dyn.get("time_rules", {})
for key in ["initial_life", "year_cost", "max_year", "era_span"]:
    if key not in time_rules:
        errors.append(f"朝代模板缺少时间规则 {key}")
if time_rules.get("initial_life", 0) >= time_rules.get("max_year", 0):
    errors.append("初始寿数不得大于等于回合上限，否则回合上限会架空寿数")
dyn_stat_keys = set(cards["stats"]) - {"life"}
dyn_faction_keys = set(cards["factions"])
categories = {c["category"] for c in cards["cards"]}
for d in dyn.get("dynasties", []):
    for key in ["id", "name", "label", "intro", "eras", "stats", "factions", "weights", "feature"]:
        if key not in d:
            errors.append(f"朝代 {d.get('name', '?')} 缺少字段 {key}")
    if not d.get("eras"):
        errors.append(f"朝代 {d.get('name', '?')} 年号池为空")
    for k in d.get("stats", {}):
        if k not in dyn_stat_keys:
            errors.append(f"朝代 {d.get('name', '?')} 六维偏移含未知项 {k}")
    for k in d.get("factions", {}):
        if k not in dyn_faction_keys:
            errors.append(f"朝代 {d.get('name', '?')} 派系偏移含未知项 {k}")
    for k in d.get("weights", {}):
        if k not in categories:
            errors.append(f"朝代 {d.get('name', '?')} 抽卡权重含未知类别 {k}")
char_set = {c["char"] for c in lib["chars"]}
for emp in codex.get("emperors", []):
    if emp.get("char") not in char_set:
        errors.append(f"帝王对照 {emp.get('name', '?')} 的谥字不在字库")
    for key in ["char", "name", "dynasty", "habit", "posthumous", "comment", "strict", "source"]:
        if key not in emp:
            errors.append(f"帝王对照 {emp.get('name', '?')} 缺少字段 {key}")
# ---------------- v2.0 加强校验：版本、数值范围、文案、新增引用 ----------------
versions = {
    "事件卡库": cards["version"], "谥号字库": lib["version"], "结局表": end["version"],
    "史官分支树": scr["version"], "朝代模板": dyn["version"], "帝王图鉴": codex["version"],
}
if set(versions.values()) != {"2.0"}:
    errors.append("六份数据源版本未统一到 2.0：" + str(versions))
if len(cards.get("seasonal", [])) < 16:
    errors.append("四季季事卡不足 16 张")
for c in cards.get("seasonal", []):
    if c.get("season") not in cards.get("season_rules", {}).get("季节顺序", ["春","夏","秋","冬"]):
        errors.append(f"季事卡 {c['id']} 季节非法")
    if c.get("posthumous") or c.get("flags") or c.get("faction"):
        errors.append(f"季事卡 {c['id']} 不应写谥分、标记或派系")
    if len(c.get("options", [])) != 2:
        errors.append(f"季事卡 {c['id']} 选项数异常")
for d in dyn.get("dynasties", []):
    if not isinstance(d.get("offices"), dict):
        errors.append(f"朝代 {d.get('name', '?')} 缺少官署称谓映射")
first_pool = end["target_rules"]["inherit"].get("首朝池", [])
if not first_pool or "孝武" not in first_pool:
    errors.append("首朝天命池须存在且保留「孝武」")
for txt, cnt in Counter(c["text"] for c in cards["cards"]).items():
    if cnt > 1:
        errors.append(f"事件文案重复 {cnt} 次：{txt[:18]}")
for txt, cnt in Counter(c["context"] for c in cards["cards"] if c.get("context")).items():
    if cnt > 1:
        errors.append(f"史笔按语重复 {cnt} 次：{txt[:18]}")
for c in cards["cards"]:
    for i, o in enumerate(c["options"]):
        label = f"{c['id']} 第 {i+1} 选项"
        for k, v in o["stats"].items():
            if abs(v) > 15:
                errors.append(f"{label} 六维变化越界：{k} {v}")
        for k, v in o["posthumous"].items():
            if abs(v) > 3:
                errors.append(f"{label} 谥分越界：{k} {v}")
        for k, v in (o.get("faction") or {}).items():
            if abs(v) > 3:
                errors.append(f"{label} 派系变化越界：{k} {v}")
        if not any((o["stats"], o["posthumous"], o.get("faction"), o.get("flags"), o.get("unlock"))):
            errors.append(f"{label} 没有任何效果")
for r in cards.get("echoes", []):
    if r["flag"] not in registered_flags:
        errors.append(f"政策回响 {r['id']} 引用未登记标记 {r['flag']}")
    if r["delay"] <= 0 or r["max_per_reign"] <= 0:
        errors.append(f"政策回响 {r['id']} 延迟或次数上限无效")
    for k in r["stats"]:
        if k not in stat_keys:
            errors.append(f"政策回响 {r['id']} 引用未知数值 {k}")
    for k in r["posthumous"]:
        if k not in char_set:
            errors.append(f"政策回响 {r['id']} 引用未知谥字 {k}")
    for f in r.get("flags", []):
        if f not in registered_flags:
            errors.append(f"政策回响 {r['id']} 产出未登记标记 {f}")
for e in scr["chronicle_rules"].get("flag_entries", []):
    if e["flag"] not in registered_flags:
        errors.append(f"大事专条引用未登记标记 {e['flag']}")
    for k in e["truth_score"]:
        if k not in char_set:
            errors.append(f"大事专条 {e['title']} 引用未知谥字 {k}")
tr = end.get("target_rules", {})
for pool_name, pool in tr.get("pools", {}).items():
    for word in pool:
        for ch in word:
            if ch not in char_set:
                errors.append(f"天命池 {pool_name} 含未知谥字 {ch}")
for key in ["美谥沿用概率", "恶谥沿用概率", "恶谥改入惩戒池概率"]:
    v = tr.get("inherit", {}).get(key)
    if not isinstance(v, (int, float)) or not 0 <= v <= 1:
        errors.append(f"天命继承参数 {key} 不是 0–1 的概率")
if tr.get("inherit", {}).get("恶谥沿用概率", 0) + tr.get("inherit", {}).get("恶谥改入惩戒池概率", 0) > 1:
    errors.append("天命继承的两个恶谥概率之和超过 1")
rule_types = {"first_dynasty", "score", "score_sum", "flag", "stat", "year"}
for r in lib.get("temple_rules", []):
    for cond in r.get("test", {}).get("all", []):
        if cond["type"] not in rule_types:
            errors.append(f"庙号 {r['name']} 的判定类型未知：{cond['type']}")
    stat_conds = [c["key"] for c in r.get("test", {}).get("all", []) if c["type"] == "stat" and c.get("key")]
    for k in stat_conds:
        if k not in stat_keys:
            errors.append(f"庙号 {r['name']} 引用未知数值 {k}")
if len(end.get("fate_verdicts", [])) != 5:
    errors.append("天命判定应为五类（含半谶）")
if len(cards["cards"]) < 70:
    errors.append(f"事件卡数量异常：{len(cards['cards'])}")
# ---------------------------------------------------------------------------

kind_ok = {"dynasty", "fate", "scribe", "crisis", "chars"}
for a in codex.get("achievements", []):
    if a.get("kind") not in kind_ok:
        errors.append(f"成就 {a.get('name', '?')} 的判定类型未知")

tpl = TPL.read_text(encoding="utf-8")
ENGINE = BASE / ".workbuddy" / "史官引擎.js"
for token in ["/*__CARDS__*/", "/*__LIB__*/", "/*__SCRIBE__*/", "/*__END__*/", "/*__DYN__*/", "/*__CODEX__*/", "/*__SCRIBE_ENGINE__*/"]:
    if token not in tpl:
        errors.append(f"模板缺少占位符 {token}")
if not ENGINE.exists():
    errors.append("缺少共享引擎 史官引擎.js")

html = tpl.replace("/*__SCRIBE_ENGINE__*/", ENGINE.read_text(encoding="utf-8") if ENGINE.exists() else "")
for token, data in [
    ("/*__CARDS__*/", cards),
    ("/*__LIB__*/", lib),
    ("/*__SCRIBE__*/", scr),
    ("/*__END__*/", end),
    ("/*__DYN__*/", dyn),
    ("/*__CODEX__*/", codex),
]:
    html = html.replace(token, json.dumps(data, ensure_ascii=False))

OUT.write_text(html, encoding="utf-8")
print(f"校验: {'通过' if not errors else '发现 ' + str(len(errors)) + ' 个问题'}")
for e in errors:
    print("  -", e)
print(f"事件卡 {len(cards['cards'])} 张 · 谥号字 {len(lib['chars'])} 个 · 结局 {len(end['reign_endings'])+len(end['special_deaths'])+len(end['posthumous_endings'])+len(end['scribe_endings'])} 条")
print(f"已生成: {OUT}")
