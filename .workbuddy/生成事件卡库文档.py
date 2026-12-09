import json
import re
from collections import Counter
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
SRC = BASE / "盖棺-事件卡库.json"
OUT = BASE / "盖棺-事件卡库.md"

data = json.loads(SRC.read_text(encoding="utf-8"))
stats = data["stats"]
posthumous = data["posthumous"]
factions = set(data["factions"])
stages = data["stages"]

errors = []
cards = data["cards"]
ids = [c["id"] for c in cards]
dup = [k for k, v in Counter(ids).items() if v > 1]
if dup:
    errors.append(f"重复卡号: {dup}")
for c in cards:
    if c["stage"] not in stages:
        errors.append(f"{c['id']} 阶段无效: {c['stage']}")
    if len(c["options"]) != 3:
        errors.append(f"{c['id']} 选项数不是 3")
    for o in c["options"]:
        for k in o["stats"]:
            if k not in stats:
                errors.append(f"{c['id']} 未知数值: {k}")
        for k in o["posthumous"]:
            if k not in posthumous:
                errors.append(f"{c['id']} 未知谥号字: {k}")
        for k in o.get("faction") or {}:
            if k not in factions:
                errors.append(f"{c['id']} 未知派系: {k}")
        for f in o["flags"]:
            if f not in data["draw_rules"]["flags"]:
                errors.append(f"{c['id']} 未登记标记: {f}")
        for u in o.get("unlock") or []:
            if u not in ids:
                errors.append(f"{c['id']} 解锁了不存在的卡号: {u}")
    if c.get("chain"):
        if not c["require"]:
            errors.append(f"{c['id']} 连锁事件缺少前置条件")
for c in cards:
    if c.get("chain") and not any(c["id"] in (o.get("unlock") or []) for x in cards for o in x["options"] if x["id"] != c["id"]):
        errors.append(f"{c['id']} 是连锁事件但没有任何选项能解锁它")

lines = []
lines.append(f"# 《盖棺：一字千年》事件卡库 v{data['version']}")
lines.append("")
lines.append("> 数据源：`盖棺-事件卡库.json`。本文件由数据源自动生成，修改请改数据源后重新生成。")
lines.append("")
lines.append("## 一、使用说明")
lines.append("")
lines.append(f"每回合基础抽 **{data['draw_rules']['per_turn']} 张**事件卡（「献」字遗产与「改命」判定可再加 1 张）：{data['draw_rules']['composition']}。")
lines.append("")
lines.append("**阶段划分**：" + "；".join(stages.values()) + "。")
lines.append("")
lines.append("**数值范围**：六维 0–100；谥号字分值 0–24（v2.0 放宽上限，避免随机打法下各字一起触顶）；派系好感 -5 至 +5；余寿归零即驾崩。")
lines.append("")
lines.append("**坏结局触发**：" + "；".join(f"{stats[k]}见底→{v}" for k, v in data["draw_rules"]["bad_endings"].items() if k != "life") + "。")
lines.append("")
lines.append("**标记**：" + "、".join(data["draw_rules"]["flags"]) + "。标记用于连锁事件与结局判定。")
lines.append("")
lines.append("### 六维数值")
lines.append("")
lines.append("| 数值 |")
lines.append("|---|")
for v in stats.values():
    lines.append(f"| {v} |")
lines.append("")
lines.append("### 谥号字对照（取自谥法，直接作评分维度）")
lines.append("")
lines.append("| 字 | 加分行为 |")
lines.append("|---|---|")
for k, v in posthumous.items():
    lines.append(f"| {k} | {v} |")
lines.append("")
lines.append("### 派系")
lines.append("")
lines.append("、".join(data["factions"]))
lines.append("")
lines.append("### 派系结算（每年岁末）")
lines.append("")
fr = data["faction_rules"]
lines.append(fr["说明"])
lines.append("")
lines.append("| 情形 | 判定条件 | 效果 |")
lines.append("|---|---|---|")
def stat_cn(d):
    return "、".join(f"{stats[k]}{v:+d}" for k, v in d.items()) or "无"
lines.append(f"| {fr['balance']['text']} | {fr['balance']['condition']} | {stat_cn(fr['balance']['stat'])} |")
lines.append(f"| {fr['polarize']['text']} | {fr['polarize']['condition']} | {stat_cn(fr['polarize']['stat'])} |")
for e in fr["extremes"]:
    lines.append(f"| {e['text']} | {e['faction']}好感 ≥ {e['level']} | {stat_cn(e['stat'])} |")
for e in fr["hostiles"]:
    lines.append(f"| {e['text']} | {e['faction']}好感 ≤ {e['level']} | {stat_cn(e['stat'])} |")
lines.append("")
lines.append("**抽卡权重**：" + data["draw_rules"]["faction_weight"] + "。")
lines.append("")
lines.append("**连锁事件**：" + data["draw_rules"]["chain"] + "。")
lines.append("")
lines.append("**派系相传**：" + fr["inherit"] + "。")
lines.append("")
lines.append("## 二、卡片总览")
lines.append("")
lines.append("| 类别 | 数量 |")
lines.append("|---|---|")
for k, v in Counter(c["category"] for c in cards).most_common():
    lines.append(f"| {k} | {v} |")
lines.append(f"| **合计** | **{len(cards)}** |")
lines.append("")
lines.append("## 三、卡片明细")
lines.append("")

by_cat = {}
for c in cards:
    by_cat.setdefault(c["category"], []).append(c)

for cat, group in by_cat.items():
    lines.append(f"### {cat}（{len(group)} 张）")
    lines.append("")
    for c in group:
        lines.append(f"#### {c['id']} {c['name']}")
        lines.append("")
        req = c["require"] or "无"
        req = re.sub(r"\b(treasury|people|army|court|rite|life)\b", lambda m: stats[m.group(0)], req)
        req = re.sub(r"faction:(\S+?)\s*(>=|<=|>|<)\s*(-?\d+)", lambda m: f"{m.group(1)}好感 {m.group(2)} {m.group(3)}", req)
        req = req.replace("flag:", "标记：")
        chain = "　**连锁**：是（须被解锁）" if c.get("chain") else ""
        lines.append(f"- **阶段**：{stages[c['stage']]}　**前置**：{req}{chain}")
        lines.append(f"- **事件**：{c['text']}")
        if c.get("context"):
            lines.append(f"- **史笔按语**：{c['context']}")
        lines.append("")
        lines.append("| 选项 | 六维变化 | 谥号字 | 派系 | 标记 | 解锁后续 |")
        lines.append("|---|---|---|---|---|---|")
        for o in c["options"]:
            s = "、".join(f"{stats[k]}{v:+d}" for k, v in o["stats"].items()) or "—"
            p = "、".join(f"{k}+{v}" if v > 0 else f"{k}{v}" for k, v in o["posthumous"].items()) or "—"
            f = "、".join(f"{k}{v:+d}" for k, v in (o.get("faction") or {}).items()) or "—"
            g = "、".join(o["flags"]) or "—"
            u = "、".join(o.get("unlock") or []) or "—"
            lines.append(f"| {o['label']} | {s} | {p} | {f} | {g} | {u} |")
        lines.append("")

chain_cards = [c for c in cards if c.get("chain")]
lines.append("## 四、连锁事件一览")
lines.append("")
if chain_cards:
    lines.append("| 卡号 | 事件 | 前置 | 由谁解锁 |")
    lines.append("|---|---|---|---|")
    for c in chain_cards:
        src = "、".join(sorted({x["id"] for x in cards for o in x["options"] if c["id"] in (o.get("unlock") or []) and x["id"] != c["id"]})) or "无"
        rq = c["require"].replace("flag:", "标记：")
        rq = re.sub(r"\b(treasury|people|army|court|rite|life)\b", lambda m: stats[m.group(0)], rq)
        rq = re.sub(r"faction:(\S+?)\s*(>=|<=|>|<)\s*(-?\d+)", lambda m: f"{m.group(1)}好感 {m.group(2)} {m.group(3)}", rq)
        lines.append(f"| {c['id']} | {c['name']} | {rq} | {src} |")
else:
    lines.append("暂无连锁事件。")
lines.append("")

lines.append("## 五、危局连锁（通向特殊驾崩）")
lines.append("")
lines.append("以下连锁卡由特定抉择解锁，并产出五个败局标记（北伐败、宫变、丹毒、藩镇坐大、诸王争立）；一经获得即锁定对应危局，先到者优先。详见结局总表。")
lines.append("")
lines.append("| 卡号 | 事件 | 前置 | 关键抉择 | 通向 |")
lines.append("|---|---|---|---|---|")
crisis = [
    ("E061", "北伐败报", "标记：北伐 ≥ 3", "倾国再举 → 北伐败", "北伐惨败"),
    ("E062", "行宫忧愤", "标记：北伐败", "仍促再战／命史馆讳败", "北伐惨败"),
    ("E063", "宫役哗变", "标记：大工程 ≥ 4", "调京兵镇压 → 宫变", "宫室之祸"),
    ("E064", "宫墙之内", "标记：宫变", "促其速成", "宫室之祸"),
    ("E065", "藩镇割地", "标记：藩镇 ≥ 3", "姑息不问 → 藩镇坐大", "藩镇割据"),
    ("E066", "丹成之夕", "标记：丹药 ≥ 3", "连服三粒 → 丹毒", "丹药暴崩"),
    ("E067", "诸王入京", "标记：继承危机 ≥ 3", "闭门不纳 → 诸王争立", "继承危机"),
]
for cid, name, req, choice, dest in crisis:
    if any(c["id"] == cid for c in cards):
        lines.append(f"| {cid} | {name} | {req} | {choice} | {dest} |")
lines.append("")

echoes = data.get("echoes", [])
lines.append("## 六、政策回响（这道诏令三年后回来找你）")
lines.append("")
lines.append(data.get("echo_rules", {}).get("说明", ""))
lines.append("")
lines.append("| 编号 | 触发标记 | 延迟 | 回响 | 三年后的六维 | 谥分 |")
lines.append("|---|---|---|---|---|---|")
for r in echoes:
    st = "、".join(f"{stats[k]}{v:+d}" for k, v in r["stats"].items()) or "无"
    ph = "、".join(f"{k}{v:+d}" for k, v in r["posthumous"].items()) or "无"
    lines.append(f"| {r['id']} | {r['flag']} | {r['delay']} 年 | {r['title']} | {st} | {ph} |")
lines.append("")
for r in echoes:
    lines.append(f"- **{r['title']}**：{r['text']}")
lines.append("")
seasonal = data.get("seasonal", [])
lines.append("## 七、四季季事（一年四事，只有两件大事计谥分）")
lines.append("")
lines.append(data.get("season_rules", {}).get("说明", ""))
lines.append("")
lines.append("| 季节 | 编号 | 事项 | 选项（各有得失） |")
lines.append("|---|---|---|---|")
for r in seasonal:
    opts = "；".join(o["label"] + "（" + "、".join(f"{stats[k]}{v:+d}" for k, v in o["stats"].items()) + "）" for o in r["options"])
    lines.append(f"| {r['season']} | {r['id']} | {r['name']} | {opts} |")
lines.append("")
lines.append("## 八、待办与平衡提示")
lines.append("")
lines.append("- v2.0 已过代理试玩校准：初寿 20、在位中止率约 7%、平均在位 22 年、寿终正寝近四成；仍待真人试玩复核手感。")
lines.append("- 初政卡由 4 张扩到 12 张，连锁事件与政策回响已补齐；500 局模拟核对过出现频率。")
lines.append("- 「封禅」「求仙」「大工程」「藩镇」等标记已成为史官书写阶段的大事专条，详见史官分支树文档。")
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
print(f"卡片总数: {len(cards)}")
print(f"已生成: {OUT}")
