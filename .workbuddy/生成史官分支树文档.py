import json
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
SRC = BASE / "盖棺-史官书写分支树.json"
TPL = BASE / ".workbuddy" / "史官书写原型模板.html"
OUT_MD = BASE / "盖棺-史官书写分支树.md"
OUT_HTML = BASE / "史官书写-可玩原型.html"

data = json.loads(SRC.read_text(encoding="utf-8"))
errors = []
opts = set(data["record_options"])
for e in data["entries"]:
    if set(e["options"]) != opts:
        errors.append(f"{e['id']} 选项不齐：{set(e['options'])}")
    if e["expect_action"] not in opts:
        errors.append(f"{e['id']} 期望动作无效")
    if not e.get("truth_score"):
        errors.append(f"{e['id']} 缺 truth_score")
for cp in data["checkpoints"]:
    if not (0 < cp["after_entry"] <= len(data["entries"])):
        errors.append(f"{cp['id']} after_entry 越界")
tpl = TPL.read_text(encoding="utf-8")
if "/*__DATA__*/" not in tpl:
    errors.append("HTML 模板缺数据占位符")
if "/*__SCRIBE_ENGINE__*/" not in tpl:
    errors.append("HTML 模板缺共享引擎占位符")
ENGINE = BASE / ".workbuddy" / "史官引擎.js"
if not ENGINE.exists():
    errors.append("缺少共享引擎 史官引擎.js")
engine = ENGINE.read_text(encoding="utf-8") if ENGINE.exists() else ""

lines = []
lines.append(f"# 《盖棺：一字千年》史官书写分支树 v{data['version']}")
lines.append("")
lines.append("> 数据源：`盖棺-史官书写分支树.json`。本文件自动生成；同目录的 `史官书写-可玩原型.html` 是内嵌该数据的独立可玩版本。")
lines.append("")
lines.append("## 一、设计前提")
lines.append("")
lines.append(data["premise"])
lines.append("")
lines.append("这个阶段把主游戏的结局单独抽出来做成小游戏：玩家从「皇帝」变成「写皇帝的人」。你无法改变已经发生的事，只能决定后世看到什么。")
lines.append("")
lines.append("## 二、资源与规则")
lines.append("")
lines.append("| 资源 | 初值 | 作用 |")
lines.append("|---|---|---|")
for k, v in data["initial_resources"].items():
    lines.append(f"| {data['resource_meta'][k]} | {v} | — |")
lines.append("")
lines.append("总篇幅 **10** 格；直书/曲笔/移祸各耗 2，隐去不耗，因此六条中**至少一条必须隐去**。")
lines.append("")
lines.append("### 四种笔法")
lines.append("")
lines.append("| 笔法 | 篇幅 | 可信度 | 家族 | 压力 | 真相 | 说明 |")
lines.append("|---|---|---|---|---|---|---|")
for k, o in data["record_options"].items():
    lines.append(f"| {k} | +{o['cost']} | {o['credibility']:+d} | {o['family']:+d} | {o['pressure']:+d} | +{o['truth']} | {o['desc']} |")
lines.append("")
er = data["expect_rules"]
lines.append(f"**新君期望**：所记合意则压力 {er['match']['pressure']:+d}、家族 {er['match']['family']:+d}；正面相违（直书↔隐去）则压力 {er['conflict']['pressure']:+d}、家族 {er['conflict']['family']:+d}；其余压力 {er['neutral']['pressure']:+d}。")
lines.append("")
lines.append("## 三、主干分支树")
lines.append("")
lines.append("```")
lines.append("受命修史")
lines.append("  │")
for i, e in enumerate(data["entries"], 1):
    lines.append(f"  ├─ 起居注 {i} · {e['title']}  [期望：{e['expect_action']}]")
    for cp in data["checkpoints"]:
        if cp["after_entry"] == i:
            lines.append(f"  │    └─ 检查点 {cp['id']} · {cp['title']}（{len(cp['options'])} 路）")
lines.append("  │")
lines.append("  └─ 进呈《实录》（3 路）→ 三版本结算 → 7 种结局")
lines.append("```")
lines.append("")
lines.append("## 四、六条起居注")
lines.append("")
lines.append("| 条目 | 底本真相 | 真分值 | 新君期望 | 直书→官谥 | 曲笔→官谥 | 隐去 | 移祸→官谥 |")
lines.append("|---|---|---|---|---|---|---|---|")
for e in data["entries"]:
    ts = "、".join(f"{k}+{v}" for k, v in e["truth_score"].items())
    vals = []
    for k in ["直书", "曲笔", "隐去", "移祸"]:
        sc = e["options"][k]["official"]
        vals.append("、".join(f"{a}+{b}" for a, b in sc.items()) or "—")
    lines.append(f"| {e['id']} {e['title']} | {e['truth_text']} | {ts} | {e['expect_action']} | {vals[0]} | {vals[1]} | {vals[2]} | {vals[3]} |")
lines.append("")
lines.append("### 检查点")
lines.append("")
for cp in data["checkpoints"]:
    lines.append(f"**{cp['id']} · {cp['title']}**（第 {cp['after_entry']} 条后）")
    lines.append("")
    lines.append(f"> {cp['text']}")
    lines.append("")
    for k, o in cp["options"].items():
        lines.append(f"- **{k}**：可信度 {o['credibility']:+d} / 家族 {o['family']:+d} / 压力 {o['pressure']:+d} —— {o['text']}")
    lines.append("")
lines.append("### 进呈方式")
lines.append("")
for k, o in data["final_choices"]["options"].items():
    lines.append(f"- **{k}**：可信度 {o['credibility']:+d} / 家族 {o['family']:+d} / 压力 {o['pressure']:+d} / 真相 +{o['folk_bonus']} —— {o['text']}")
lines.append("")
lines.append("## 五、三重版本结算")
lines.append("")
lines.append("同一生，产出三个名字：")
lines.append("")
lines.append("1. **官修《实录》**：基础谥号 + 你的笔法改动（直书/曲笔/隐去/移祸产生的官谥字）。")
lines.append("2. **民间与邻国所记**：底本真分值，不受你笔法影响；「副藏民间」额外 +2 真相。")
lines.append("3. **后世定论**：按可信度加权混合。可信度 ≥60 时官修占 70%，否则占 30%；副藏民间时再降 15%。")
lines.append("")
lines.append("## 六、结局表")
lines.append("")
lines.append("| 结局 | 判定条件（按顺序） | 文本 |")
lines.append("|---|---|---|")
for e in data["endings"]:
    lines.append(f"| {e['id']} {e['name']} | {e['condition']} | {e['desc']} |")
lines.append("")
lines.append("## 七、主循环中的动态年表")
lines.append("")
chronicle_names = {"说明":"总述", "取样":"取样", "重要度":"重要度", "年表":"年表", "新君期望":"新君期望", "专条":"大事专条"}
for k, v in data.get("chronicle_rules", {}).items():
    if k == "flag_entries":
        continue
    lines.append(f"- **{chronicle_names.get(k, k)}**：{v}")
lines.append("")
lines.append("独立小游戏使用固定的六条示例起居注；主循环则按上述规则从本局真实决策中取样，两条路径共用同一套笔法、检查点与结局判定。")
lines.append("")
lines.append("## 八、平衡说明")
lines.append("")
calibration_names = {"quota_note":"篇幅", "pressure_note":"新君压力", "truth_note":"真相留存", "balance_note":"数值校准", "legacy_note":"遗产继承"}
for k, v in data["calibration"].items():
    lines.append(f"- **{calibration_names.get(k, k)}**：{v}")
lines.append("")
fe = data["chronicle_rules"].get("flag_entries", [])
lines.append("## 大事专条（v2.0）")
lines.append("")
lines.append(data["chronicle_rules"].get("专条", ""))
lines.append("")
lines.append("| 触发标记 | 专条 | 真值谥分 | 案底 |")
lines.append("|---|---|---|---|")
for e in fe:
    sc = "、".join(f"{k}+{v}" for k, v in e["truth_score"].items())
    lines.append(f"| {e['flag']} | {e['title']} | {sc} | {e['text']} |")
lines.append("")
lines.append("**按朝代称谓**：大事专条与起居注在显示时按当前朝代替换官署名——首朝西汉作太常、女史、大司农、将作大匠、御史府、太尉府，"
             "唐作市舶使，明作都察院，隋作民部、内史；映射只改文字，不改真值谥分。")
lines.append("")
lines.append("**单一实现**：主循环原型与独立小游戏的资源、篇幅、新君期望、检查点、结局与三重版本混合，"
             "统一由 `.workbuddy/史官引擎.js` 计算，两个生成脚本注入同一份代码；界面渲染各自保留。")
lines.append("")

# 独立小游戏也要用与主循环相同的谥字品级、恶谥字与双字组合顺序；
# 数据从字库与结局表读取，规则本身仍只有史官引擎一份实现。
LIB = json.loads((BASE / "盖棺-谥号字库.json").read_text(encoding="utf-8"))
END = json.loads((BASE / "盖棺-结局表.json").read_text(encoding="utf-8"))
DYN = json.loads((BASE / "盖棺-朝代模板.json").read_text(encoding="utf-8"))
html_data = dict(data)
html_data["offices"] = DYN["dynasties"][0]["offices"]
html_data["compound_rules"] = {
    "bad_chars": END["target_rules"]["bad_chars"],
    "grades": {c["char"]: c["grade"] for c in LIB["chars"]},
    "order": LIB["compound_rules"]["order"],
}

OUT_MD.write_text("\n".join(lines), encoding="utf-8")
OUT_HTML.write_text(tpl.replace("/*__SCRIBE_ENGINE__*/", engine)
                    .replace("/*__DATA__*/", json.dumps(html_data, ensure_ascii=False)), encoding="utf-8")

print(f"校验: {'通过' if not errors else '发现 ' + str(len(errors)) + ' 个问题'}")
for e in errors:
    print("  -", e)
print(f"起居注: {len(data['entries'])} · 检查点: {len(data['checkpoints'])} · 结局: {len(data['endings'])}")
print(f"已生成: {OUT_MD}")
print(f"已生成: {OUT_HTML}")
