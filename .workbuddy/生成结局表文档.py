import json
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
data = json.loads((BASE / "盖棺-结局表.json").read_text(encoding="utf-8"))
out = BASE / "盖棺-结局表.md"

legacy_names = {"treasury":"国库", "people":"民望", "army":"军备", "court":"朝堂", "rite":"礼法", "life":"寿数", "draw_count":"抽卡数", "all_score":"全谥号分"}
def cn_legacy(k):
    if k in legacy_names:
        return legacy_names[k]
    if k.startswith("faction_"):
        return k[8:] + "好感"
    if k.startswith("score_"):
        return k[6:] + "字分值"
    return k

lines = [f"# 《盖棺：一字千年》结局总表 v{data['version']}", "", "> 数据源：`盖棺-结局表.json`。本文件自动生成。", ""]
lines.append("结局分五层，层层递进：")
lines.append("")
for l in data["layers"]:
    lines.append(f"- {l}")
lines.append("")

sections = [
    ("一、在位中止（5 种）", data["reign_endings"], ["id", "name", "trigger", "desc"], ["编号", "结局", "触发", "文本"]),
    ("二、特殊驾崩（6 种）", data["special_deaths"], ["id", "name", "trigger", "desc"], ["编号", "结局", "触发", "文本"]),
]
for title, rows, keys, heads in sections:
    lines.append(f"## {title}")
    lines.append("")
    lines.append("| " + " | ".join(heads) + " |")
    lines.append("|---|---|---|---|")
    for r in rows:
        lines.append("| " + " | ".join(r[k] for k in keys) + " |")
    lines.append("")

lines.append("### 危局判定细则与达成路径")
lines.append("")
lines.append("| 结局 | 优先级 | 可走路径 | 条件分支（任一支全部满足即成立） |")
lines.append("|---|---|---|---|")
for r in data["special_deaths"]:
    if not r.get("conds"):
        continue
    branches = "；".join("＋".join(c["label"] for c in b) for b in r["conds"])
    lines.append(f"| {r['name']} | {r.get('priority', '—')} | {r['path']} | {branches} |")
lines.append("")
for k, v in data.get("special_death_rules", {}).items():
    lines.append(f"- **{k}**：{v}")
lines.append("")
lines.append("### 危局可达性校准")
lines.append("")
cal = data.get("special_calibration", {})
if cal:
    lines.append("| 项目 | 结果 |")
    lines.append("|---|---|")
    for k, v in cal.items():
        lines.append(f"| {k} | {v} |")
    lines.append("")

lines.append("## 三、定谥结局（16 字 × 庙号组合）")
lines.append("")
lines.append("正常驾崩时，按谥号字分值取前 1–3 字，叠加庙号。以下是每个字的代表性组合：")
lines.append("")
lines.append("| 字 | 典型组合 | 含义 |")
lines.append("|---|---|---|")
for r in data["posthumous_endings"]:
    lines.append(f"| {r['char']} | {r['typical']} | {r['meaning']} |")
lines.append("")

lines.append("## 四、史官余波（7 种）")
lines.append("")
lines.append("| 编号 | 结局 | 条件 | 文本 |")
lines.append("|---|---|---|---|")
for r in data["scribe_endings"]:
    lines.append(f"| {r['id']} | {r['name']} | {r['condition']} | {r['desc']} |")
lines.append("")

lines.append("## 五、天命判定（4 类）")
lines.append("")
lines.append("把开局抽到的天命谥号按字拆开，分别与礼部议谥、后世定论比对。天命含炀、厉、灵、哀、悼任一字即为恶谥。")
lines.append("")
lines.append("| 判定 | 情形 | 判词 | 下一朝额外遗产 |")
lines.append("|---|---|---|---|")
for r in data["fate_verdicts"]:
    eff = "、".join(f"{cn_legacy(a)} {b:+d}" for a, b in r["legacy"].items()) or "无"
    lines.append(f"| {r['type']} | {r['grade']} | {r['desc']} | {eff} |")
lines.append("")
lines.append("判定细则：" + "；".join(f"{k}——{v.rstrip('。；')}" for k, v in data["fate_rules"].items()) + "。")
lines.append("")
lines.append("## 六、下一朝遗产")
lines.append("")
lines.append("| 谥号字 | 数值继承 |")
lines.append("|---|---|")
for k, v in data["legacy_effects"].items():
    lines.append(f"| {k} | " + "、".join(f"{cn_legacy(a)} {b:+d}" if isinstance(b, int) else f"{cn_legacy(a)} +{b}" for a, b in v.items()) + " |")
lines.append("")
tr = data.get("target_rules", {})
lines.append("## 七、天命继承规则（v2.0）")
lines.append("")
lines.append(tr.get("说明", ""))
lines.append("")
lines.append("| 池 | 用途 | 备选天命 |")
lines.append("|---|---|---|")
for name, pool in tr.get("pools", {}).items():
    lines.append(f"| {name} | " + {"承平":"前朝得美谥，后世追慕","矫弊":"前朝得恶谥或在位中止，新朝洗弊","惩戒":"少数保留的恶谥天命"}.get(name,"") + " | " + "、".join(pool) + " |")
lines.append("")
lines.append("| 参数 | 取值 |")
lines.append("|---|---|")
for k, v in tr.get("inherit", {}).items():
    shown = "、".join(v) if isinstance(v, list) else v
    lines.append(f"| {k} | {shown} |")
lines.append("")
for n in tr.get("notes", []):
    lines.append(f"- {n}")
lines.append("")
lines.append("天命判定共五类：成谶、应谶、半谶、改命、未竟；半谶为美谥天命只应一字，给下一朝礼法 +1。")
lines.append("")
for n in data["notes"]:
    lines.append(f"- {n}")
lines.append("")

out.write_text("\n".join(lines), encoding="utf-8")
print(f"已生成: {out}")
