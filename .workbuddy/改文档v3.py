# -*- coding: utf-8 -*-
"""同步生成脚本与文档：首朝池、四季季事、按朝称谓。"""
from pathlib import Path

W = Path('C:/Users/18531/Desktop/朝代/.workbuddy')


def patch(name, pairs):
    p = W / name
    s = p.read_text(encoding='utf-8')
    for old, new, label in pairs:
        if s.count(old) != 1:
            raise SystemExit('%s 的 %s 替换点数量异常: %d' % (name, label, s.count(old)))
        s = s.replace(old, new, 1)
    p.write_text(s, encoding='utf-8')
    print(name, '已改', len(pairs), '处')


# ---------------------------------------------------------------- 生成器加强校验
patch('生成主循环原型.py', [(
    'if set(versions.values()) != {"2.0"}:\n    errors.append("六份数据源版本未统一到 2.0：" + str(versions))',
    '''if set(versions.values()) != {"2.0"}:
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
    errors.append("首朝天命池须存在且保留「孝武」")''',
    '新数据校验'
)])

# ---------------------------------------------------------------- 事件卡库文档
patch('生成事件卡库文档.py', [(
    'lines.append("## 七、待办与平衡提示")',
    '''seasonal = data.get("seasonal", [])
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
lines.append("## 八、待办与平衡提示")''',
    '四季章节'
)])

# ---------------------------------------------------------------- 结局表文档
patch('生成结局表文档.py', [(
    'for k, v in tr.get("inherit", {}).items():\n    lines.append(f"| {k} | {v} |")',
    '''for k, v in tr.get("inherit", {}).items():
    shown = "、".join(v) if isinstance(v, list) else v
    lines.append(f"| {k} | {shown} |")''',
    '首朝池可读化'
)])

# ---------------------------------------------------------------- 史官文档
patch('生成史官分支树文档.py', [(
    'lines.append("**单一实现**：主循环原型与独立小游戏的资源、篇幅、新君期望、检查点、结局与三重版本混合，"',
    '''lines.append("**按朝代称谓**：大事专条与起居注在显示时按当前朝代替换官署名——首朝西汉作太常、女史、大司农、将作大匠、御史府、太尉府，"
             "唐作市舶使，明作都察院，隋作民部、内史；映射只改文字，不改真值谥分。")
lines.append("")
lines.append("**单一实现**：主循环原型与独立小游戏的资源、篇幅、新君期望、检查点、结局与三重版本混合，"''',
    '称谓说明'
)])

# ---------------------------------------------------------------- 站点术语
patch('生成线上站点.py', [(
    '    {"k": "岁末", "v": "每年结算派系、兑现回响、余寿减一并由礼部奏谥；之后进入下一年抽卡。"},',
    '''    {"k": "岁末", "v": "每年结算派系、兑现回响、余寿减一并由礼部奏谥；之后进入下一年抽卡。"},
    {"k": "四季四事", "v": "一年分春夏秋冬各一件事：两件完整大事记谥分，两件季事只小幅增减六维、一得一失。"},
    {"k": "按朝称谓", "v": "官署名随朝代显示：西汉用太常、女史、大司农、将作大匠、御史府，不用太常寺、起居郎、户部等后世机构。"},
    {"k": "太常 / 大司农", "v": "西汉九卿。太常掌宗庙礼仪，大司农掌国家财政；户部之名起于唐，隋称民部。"},''',
    '新增四条术语'
)])
