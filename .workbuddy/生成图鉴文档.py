import json
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
dyn = json.loads((BASE / "盖棺-朝代模板.json").read_text(encoding="utf-8"))
codex = json.loads((BASE / "盖棺-帝王图鉴.json").read_text(encoding="utf-8"))
lib = json.loads((BASE / "盖棺-谥号字库.json").read_text(encoding="utf-8"))
cards = json.loads((BASE / "盖棺-事件卡库.json").read_text(encoding="utf-8"))

errors = []
if not dyn.get("dynasties"):
    errors.append("朝代模板为空")
if not codex.get("emperors"):
    errors.append("帝王对照为空")
char_set = {c["char"] for c in lib["chars"]}
covered = {e["char"] for e in codex["emperors"]}
if char_set - covered:
    errors.append("谥字未有帝王条目：" + "、".join(sorted(char_set - covered)))
for e in codex["emperors"]:
    if e["char"] not in char_set:
        errors.append("帝王条目引用未登记谥字：" + e["char"])

# 一、朝代模板文档
t = dyn["time_rules"]
lines = ["# 《盖棺：一字千年》朝代模板与时间规则 v" + dyn["version"], "",
         "> 数据源：`盖棺-朝代模板.json`。本文件自动生成，修改请改数据源后重新生成。", "",
         "## 一、时间规则", "",
         "| 项目 | 取值 | 说明 |", "|---|---|---|",
         f"| 初始余寿 | {t['initial_life']} 年 | 寿数即预计在位年数 |",
         f"| 每年递减 | {t['year_cost']} | 岁末结算时扣除，归零即驾崩定谥 |",
         f"| 回合上限 | {t['max_year']} 年 | 仅作兜底，正常由寿数决定本朝长度 |",
         f"| 改元间隔 | 每 {t['era_span']} 年 | 从本朝年号池依次取下一个年号 |", "",
         t["note"], "",
         "## 二、朝代轮换", ""]
lines += dyn["rules"] + [""]
stat_cn = cards["stats"]
lines += ["## 三、五个朝代模板", "",
          "| 朝代 | 特征 | 年号池 | 六维起手偏移 | 派系起手偏移 | 抽卡权重倾斜 |",
          "|---|---|---|---|---|---|"]
for d in dyn["dynasties"]:
    st = "、".join(f"{stat_cn[k]}{v:+d}" for k, v in d["stats"].items()) or "无"
    fa = "、".join(f"{k}{v:+d}" for k, v in d["factions"].items()) or "无"
    wt = "、".join(f"{k}×{v}" for k, v in sorted(d["weights"].items(), key=lambda x: -x[1]) if v > 1.2) or "无"
    lines.append(f"| {d['label']} | {d['feature']} | {'、'.join(d['eras'])} | {st} | {fa} | {wt} |")
lines += ["", "### 各朝开场", ""]
for d in dyn["dynasties"]:
    lines += [f"**{d['label']}**：{d['intro']}", ""]
lines += ["## 四、官署称谓按朝校正", "",
          "卡片文本中的官署名按当前朝代映射显示，只改文字，不改卡牌效果。"
          "西汉不出现太常寺、起居郎、户部、工部、御史台、中书省、枢密院、市舶司等后世机构。", ""]
for d in dyn["dynasties"]:
    lines += [f"### {d['name']}", ""]
    if not d.get("offices"):
        lines += ["- 本朝机构名与通用文本一致，无需替换。", ""]
    else:
        lines += ["| 通用文本中的称谓 | 本朝显示 |", "|---|---|"]
        for k, v in d["offices"].items():
            lines.append(f"| {k} | {v} |")
        lines.append("")
lines += ["## 五、说明", ""] + [f"- {n}" for n in dyn["notes"]] + [""]
(BASE / "盖棺-朝代模板.md").write_text("\n".join(lines), encoding="utf-8")

# 二、帝王图鉴文档
g = ["# 《盖棺：一字千年》历代帝王对照与图鉴 v" + codex["version"], "",
     "> 数据源：`盖棺-帝王图鉴.json`。本文件自动生成，修改请改数据源后重新生成。", "",
     "## 一、前提", "", codex["premise"], "", codex["match_rule"], "",
     "## 二、考据提示", ""]
g += [f"- {c}" for c in codex["caveats"]] + ["", "## 三、帝王对照表", "",
      "| 谥字 | 帝王 | 朝代 | 习惯称谓 | 庙号 | 谥号 | 在位 | 对照 | 出处 |",
      "|---|---|---|---|---|---|---|---|---|"]
for e in codex["emperors"]:
    g.append(f"| {e['char']} | {e['name']} | {e['dynasty']} | {e['habit']} | {e['temple']} | "
             f"{e['posthumous']} | {e['reign']} | {'谥字相合' if e['strict'] else '谥法旁证'} | {e['source']} |")
g += ["", "### 评语", ""]
for e in codex["emperors"]:
    g.append(f"- **{e['habit']}（{e['char']}）**：{e['comment']}")
g += ["", "## 四、成就", "", "| 编号 | 名称 | 条件 |", "|---|---|---|"]
for a in codex["achievements"]:
    g.append(f"| {a['id']} | {a['name']} | {a['desc']} |")
g += ["", "## 五、图鉴规则", ""] + [f"- {n}" for n in codex["notes"]] + [""]
(BASE / "盖棺-帝王图鉴.md").write_text("\n".join(g), encoding="utf-8")

print("校验：" + ("通过" if not errors else "发现 " + str(len(errors)) + " 个问题"))
for e in errors:
    print("  -", e)
print(f"朝代 {len(dyn['dynasties'])} 个 · 帝王 {len(codex['emperors'])} 位 · 成就 {len(codex['achievements'])} 项")
print("已生成：盖棺-朝代模板.md、盖棺-帝王图鉴.md")
