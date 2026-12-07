import json
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
LIB = json.loads((BASE / "盖棺-谥号字库.json").read_text(encoding="utf-8"))
CARDS = json.loads((BASE / "盖棺-事件卡库.json").read_text(encoding="utf-8"))
OUT = BASE / "盖棺-谥号字库对照表.md"

chars = {c["char"]: c for c in LIB["chars"]}
card_chars = set()
for c in CARDS["cards"]:
    for o in c["options"]:
        card_chars.update(o["posthumous"].keys())

errors = []
for ch in card_chars:
    if ch not in chars:
        errors.append(f"事件卡库使用了未登记的字：{ch}")
for ch, c in chars.items():
    if ch not in card_chars and ch not in LIB["settlement_chars"]:
        errors.append(f"字库中的字未在事件卡出现：{ch}")
    for s in c["game"]["stat_gate"]:
        if s not in CARDS["stats"]:
            errors.append(f"{ch} 未知数值: {s}")
for c in LIB["chars"]:
    for s in c["suppresses"]:
        if s not in chars:
            errors.append(f"{c['char']} 压制了未登记的字: {s}")

def fmt_gate(g):
    op = g.get("gate_op", "≥")
    if op == "范围":
        return "、".join(f"{CARDS['stats'][k]} {v}" for k, v in g["stat_gate"].items())
    return "、".join(f"{CARDS['stats'][k]}{op}{v}" for k, v in g["stat_gate"].items()) or "无"

lines = []
lines.append(f"# 《盖棺：一字千年》谥号字库对照表 v{LIB['version']}")
lines.append("")
lines.append("> 数据源：`盖棺-谥号字库.json`。本文件自动生成，修改请改数据源后重跑生成脚本。")
lines.append("")
lines.append("## 一、考据说明")
lines.append("")
for s in LIB["sources"]:
    lines.append(f"- {s}")
lines.append("")
for n in LIB["notes"]:
    lines.append(f"- **注意**：{n}")
lines.append(f"- **结算衍生字**：{'、'.join(LIB['settlement_chars'])} 不由事件卡直接加分，而是在驾崩结算时按寿数与标记计算。")
lines.append("")
lines.append("谥者，行之迹也；号者，功之表也。行出于己，名生于人。——《逸周书·谥法解》")
lines.append("")
lines.append("## 二、速查表")
lines.append("")
lines.append("| 字 | 类别 | 阈值 | 数值门槛 | 遗产 | 压制 |")
lines.append("|---|---|---|---|---|---|")
for c in LIB["chars"]:
    g = c["game"]
    lines.append(f"| {c['char']} | {c['grade']} | {g['threshold']} | {fmt_gate(g)} | {c['legacy']['name']} | {'、'.join(c['suppresses']) or '—'} |")
lines.append("")
lines.append("## 三、逐字明细")
lines.append("")

related = {}
for c in CARDS["cards"]:
    for o in c["options"]:
        for ch in o["posthumous"]:
            related.setdefault(ch, []).append((c["id"], c["name"], o["label"]))

for c in LIB["chars"]:
    g = c["game"]
    lines.append(f"### {c['char']}（{c['grade']}）")
    lines.append("")
    lines.append(f"- **谥法原文**：{c['quote']}　——{c['source']}")
    lines.append(f"- **释义**：{c['meaning']}")
    lines.append(f"- **范例**：{c['example']}")
    lines.append(f"- **分值阈值**：{g['threshold']}　**数值门槛**：{fmt_gate(g)}")
    lines.append(f"- **加分条件**：{g['formula']}")
    lines.append(f"- **事件标签**：{'、'.join(g['tags']) or '—'}　**阻断标记**：{'、'.join(g['forbid_flags']) or '—'}")
    lines.append(f"- **遗产效果（游戏原创）**：{c['legacy']['name']} — {c['legacy']['bonus']}；代价：{c['legacy']['cost']}")
    lines.append(f"- **压制**：{('、'.join(c['suppresses']) + ' 的分值') if c['suppresses'] else '无'}")
    lines.append(f"- **史官书写钩子**：{c['scribe_hook']}")
    items = related.get(c["char"], [])
    lines.append(f"- **关联事件卡（{len(items)} 条）**：" + "；".join(f"{i} {n}·{o}" for i, n, o in items))
    lines.append("")

lines.append("## 四、庙号判定")
lines.append("")
lines.append("| 庙号 | 历史原则 / 游戏判定 |")
lines.append("|---|---|")
for t in LIB["temple_names"]:
    lines.append(f"| {t['name']} | {t['rule']} |")
lines.append("")
lines.append("原型中庙号由字库里的庙号判定表驱动，按数组顺序取第一个满足者：")
lines.append("")
lines.append("| 庙号 | 判定条件 | 说明 |")
lines.append("|---|---|---|")
TYPE_CN = {"first_dynasty":"首朝", "score":"谥分", "score_sum":"谥分合计", "flag":"标记", "stat":"数值", "year":"在位年"}
KEY_CN = dict(CARDS["stats"])
for t in LIB.get("temple_rules", []):
    parts = []
    for c in t["test"].get("all", []):
        key = KEY_CN.get(c.get("key"), c.get("key") or "、".join(c.get("keys", [])) or "")
        seg = TYPE_CN.get(c["type"], c["type"]) + ((" " + key) if key else "")
        if c.get("min") is not None:
            seg += f" ≥ {c['min']}"
        parts.append(seg)
    cond = "、".join(parts) or "兜底默认"
    lines.append(f"| {t['name']} | {cond} | {t['note']} |")
lines.append("")
lines.append("## 五、结算流程（可直接写代码）")
lines.append("")
for s in LIB["scoring_pipeline"]:
    lines.append(f"{s}")
lines.append("")
cr = LIB.get("compound_rules", {})
lines.append("## 六、双字谥组合规则（v2.0）")
lines.append("")
lines.append(cr.get("说明", ""))
lines.append("")
lines.append("| 规则 | 例 | 说明 |")
lines.append("|---|---|---|")
for p in cr.get("pairs", []):
    lines.append(f"| {p['rule']} | {p['example']} | {p['note']} |")
lines.append("")
for n in cr.get("notes", []):
    lines.append(f"- {n}")
lines.append("")
lines.append("**治理裁定**：字库里每字的「数值门槛」与「阻断标记」已真正参与结算——六维达标的美谥 +1、未达标 -1；"
             "民望、朝堂、礼法健康时，对应的下谥字被压到阈值以下，不再因随机抉择累积而盖过一生治理；"
             "「求仙」等阻断标记命中时，该谥字额外 -2。")
lines.append("")
if errors:
    lines.append("## 校验错误")
    lines.append("")
    for e in errors:
        lines.append(f"- {e}")

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"校验: {'通过' if not errors else '发现 ' + str(len(errors)) + ' 个问题'}")
for e in errors:
    print("  -", e)
print(f"谥号字: {len(chars)}")
print(f"已生成: {OUT}")
