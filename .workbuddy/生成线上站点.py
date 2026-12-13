# -*- coding: utf-8 -*-
"""《盖棺：一字千年》线上完整版构建脚本
把六份数据源 + 两份可玩原型 + 入口页 / 图鉴页，组装成 site/ 下四个自包含 HTML。
纯静态、本地存档，不依赖后端。运行：python .workbuddy/生成线上站点.py
"""
import json
import re
import shutil
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")
WB = BASE / ".workbuddy"
OUT = BASE / "site"
OUT.mkdir(exist_ok=True)


def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def text(name):
    return (WB / name).read_text(encoding="utf-8")


cards = load("盖棺-事件卡库.json")
lib = load("盖棺-谥号字库.json")
end = load("盖棺-结局表.json")
dyn = load("盖棺-朝代模板.json")
codex = load("盖棺-帝王图鉴.json")
scribe = load("盖棺-史官书写分支树.json")

VERSION = lib["version"]
errors = []
for name, d in [("事件卡库", cards), ("谥号字库", lib), ("结局表", end),
                ("朝代模板", dyn), ("帝王图鉴", codex), ("史官分支树", scribe)]:
    if d.get("version") != VERSION:
        errors.append(f"{name} 版本 {d.get('version')} 与字库 {VERSION} 不一致")

# ---------------------------------------------------------------- 术语表（全中文）
TERMS = [
    {"k": "谥号", "v": "帝王身后依其行迹所定之号，如「孝文皇帝」。本作用谥字而非庙号评分。"},
    {"k": "庙号", "v": "太庙奉祀之名，如太宗、世宗。与谥号分列，绝不互代；由字库里的庙号判定表取定。"},
    {"k": "天命谥号", "v": "开局上天预先写好的评语。可以活成它，也可以证明它错了；判定结果会影响下一朝遗产。"},
    {"k": "谥分", "v": "每个谥字随抉择累积的分值。达门槛且通过治理裁定者，才进入礼部议谥与最终定谥。"},
    {"k": "上谥 / 中谥 / 下谥", "v": "谥字品级。文、武等为上谥，恭、穆等为中谥，炀、厉、灵等为下谥。"},
    {"k": "六维", "v": "国库、民望、军备、朝堂、礼法、余寿。前五维任一归零即在位中止；余寿每年减一，归零驾崩。"},
    {"k": "余寿", "v": "预计还能在位的年数，起手二十年。服丹、求仙等可续命，但常要拿礼法或民望去换。"},
    {"k": "派系好感", "v": "外戚、军方、士族等对本朝的态度，影响抽卡权重与岁末朝堂结算；极端态度会留一半给下一朝。"},
    {"k": "标记", "v": "抉择留下的长期记号（封禅、求仙、大工程等），可解锁连锁事件、锁定危局、触发政策回响。"},
    {"k": "政策回响", "v": "带标记的诏令三年后回来结算，再次改动六维与谥分，并写进起居注；选项上会提前预告。"},
    {"k": "连锁事件", "v": "由前序抉择解锁的事件卡，只在标记与条件齐备时才会进入抽卡池。"},
    {"k": "危局", "v": "北伐惨败、宫变、丹毒、藩镇坐大、诸王争立五种非正常驾崩路径；右栏实时显示达成度。"},
    {"k": "在位中止", "v": "六维触底导致的当场结束：无谥号、不付史馆，只有一份中止结局。"},
    {"k": "岁末", "v": "每年结算派系、兑现回响、余寿减一并由礼部奏谥；之后进入下一年抽卡。"},
    {"k": "四季四事", "v": "一年分春夏秋冬各一件事：两件完整大事记谥分，两件季事小幅增减六维、改变一位派系好感，并附一句坊间口碑。"},
    {"k": "谥号天平", "v": "右栏常驻面板。实时显示当前谥分最高的几个字、今日若崩的定谥、与天命字的相合数；标注「命」者为天命字。"},
    {"k": "坊间口碑", "v": "每次抉择后的短评。带谥分的选择引用该字的坊间口碑，季事则用条目自带的短评，让后果立刻可见。"},
    {"k": "派系饱和", "v": "季事对已到 ±3 极端的派系不再同向推动，避免轻量小事引发岁末失衡；六维触底与极端驾崩仍由大事决定。"},
    {"k": "按朝称谓", "v": "官署名随朝代显示：西汉用太常、女史、大司农、将作大匠、御史府，不用太常寺、起居郎、户部等后世机构。"},
    {"k": "太常 / 大司农", "v": "西汉九卿。太常掌宗庙礼仪，大司农掌国家财政；户部之名起于唐，隋称民部。"},
    {"k": "起居注", "v": "一朝所有决策与岁末记事的编年记录，可随时翻查，也是史官取样的来源。"},
    {"k": "入选实录", "v": "史馆按初政、中期、后期分段取样、重要者优先，被选入官修《实录》的记事。"},
    {"k": "大事专条", "v": "封禅、求仙等重大标记单独成条，替换权重最低的普通记事；总条数与篇幅不变。"},
    {"k": "篇幅", "v": "史馆共十格。直书、曲笔、移祸各占两格，隐去不占，因此最多只能完整写下五条。"},
    {"k": "直书", "v": "照实落笔：真相留存最多，但违背新君期望时会加压、损及家族安危。"},
    {"k": "曲笔", "v": "换个说法：少占真相、多保家族，官修版本会向新君期望倾斜。"},
    {"k": "隐去", "v": "整条删去：不占篇幅、不加压，但这条真事从此不入官修。"},
    {"k": "移祸", "v": "把罪推给别人：官修好看、可信度受损，民间记载反而更可能留下真相。"},
    {"k": "可信度", "v": "后世信谁。可信度越高，官修《实录》在后世定论里的权重越大。"},
    {"k": "家族安危", "v": "史官的身家。归零即史祸及身，是直书最直接的代价。"},
    {"k": "新君压力", "v": "违背期望时累积；过高会逼出检查点抉择，甚至改写结局。"},
    {"k": "真相留存", "v": "有多少真事被写进副本、流传到民间与邻国，决定民间版本的分量。"},
    {"k": "三重版本", "v": "官修《实录》、民间与邻国所记、后世定论；三者按可信度混合成最终定谥。"},
    {"k": "天命判定", "v": "把开局天命与官修、后世定论比对，给出成谶、应谶、半谶、改命、未竟五类判词。"},
    {"k": "遗产", "v": "上一朝的谥字、派系余势与天命判定，会改动下一朝的起手六维、抽卡数与谥分。"},
    {"k": "千载同谥", "v": "若定谥字与图鉴中真实帝王的谥字相合，终局会列出对照；仅严格谥字计入。"},
    {"k": "撤回上一诏", "v": "议政阶段点错选项时，可用右下角按钮回到上一道诏令之前；每朝三次，自动存档同步。"},
]

FLOW = [
    {"t": "受命", "d": "上天掷下天命谥号，五朝模板决定起手六维、派系与事件偏好。"},
    {"t": "议政", "d": "每年抽两张事件卡；六维、派系好感、谥分与标记同时变化，选项会预告三年后的政策回响。"},
    {"t": "岁末", "d": "派系结算、回响兑现、余寿减一。寿数是硬资源，续命往往要拿礼法或民望去换。"},
    {"t": "驾崩", "d": "寿终正寝、五种危局或在位中止；右栏实时显示危局达成度，可主动趋近或避开。"},
    {"t": "付史馆", "d": "史馆按初政、中期、后期取样六条起居注，逐条直书、曲笔、隐去或移祸，篇幅有限。"},
    {"t": "盖棺", "d": "官修、民间、后世三重版本混合成定谥；天命判定给出判词，遗产带入下一朝。"},
]

GG_DATA = {
    "version": VERSION,
    "chars": lib["chars"],
    "emperors": codex["emperors"],
    "achievements": codex["achievements"],
    "dynasties": dyn["dynasties"],
    "time_rules": dyn["time_rules"],
    "endings": {k: end[k] for k in ["layers", "reign_endings", "special_deaths",
                                     "posthumous_endings", "scribe_endings", "fate_verdicts"]},
    "flow": FLOW,
    "terms": TERMS,
}

# ---------------------------------------------------------------- 共享层
CSS = text("站点样式.css")
SHARED = text("站点脚本.js")
INDEX_SCRIPT = text("入口页脚本.js")
CODEX_SCRIPT = text("图鉴页脚本.js")

GUIDES = {
    "index": {
        "guideTitle": "这一局怎么玩",
        "guideLead": "五步看懂《盖棺：一字千年》，随时可以从顶栏「玩法」再打开。",
        "guide": [
            {"t": "先受一个谥号", "d": "开局上天写好「文」「炀」之类的评语，它是目标，不是判决。"},
            {"t": "每年只做几道抉择", "d": "事件卡同时改动六维、派系、谥分与标记；选项下方会预告三年后的回响。"},
            {"t": "余寿是硬资源", "d": "每年岁末减一，归零驾崩。续命要付代价，六维触底则当场中止本朝。"},
            {"t": "死后还要过史官这一关", "d": "六条起居注、十格篇幅，直书还是曲笔，决定后世读到的是哪一版你。"},
            {"t": "下一朝带着遗产重来", "d": "定谥、派系余势与天命判定会改动新朝起手，历代图鉴持续累积。"}
        ]
    },
    "game": {
        "guideTitle": "入朝理政 · 上手五条",
        "guideLead": "第一次进朝局，先看这几条，其余可随时点顶栏「玩法」「术语」。",
        "guide": [
            {"t": "看六维与余寿", "d": "顶部六个数是命根子；前五维任一归零立刻结束，余寿归零则寿终定谥。"},
            {"t": "看选项的三行小字", "d": "第一行是六维与谥分变化，第二行是派系与标记，第三行预告三年后的政策回响。"},
            {"t": "天命谥号始终在右侧", "d": "「成谶」「未竟」等提示会随当前议谥实时变化，可据此调整打法。"},
            {"t": "点错可撤回", "d": "右下角「撤回上一诏」能退回上一个抉择之前，每朝三次，自动同步存档。"},
            {"t": "不必担心中途离开", "d": "每次抉择、换屏、切到后台或关闭页面都会自动落盘；回到首页点「续前朝」即可接着写。"}
        ]
    },
    "scribe": {
        "guideTitle": "史馆试笔 · 上手四条",
        "guideLead": "这是可以单独玩的小局：不经营一朝，只决定怎么写一朝。",
        "guide": [
            {"t": "六条起居注，十格篇幅", "d": "直书、曲笔、移祸各占两格，隐去不占，最多完整写下五条。"},
            {"t": "四种笔法各有代价", "d": "直书存真但加压、损家族；曲笔保身；隐去省篇幅；移祸伤可信度。"},
            {"t": "新君期望会冲突", "d": "条目上写明新君想看什么；违背期望会触发检查点抉择。"},
            {"t": "看三重版本", "d": "官修、民间、后世按可信度混合，最后给出一个「后世定论」。"}
        ]
    },
    "codex": {
        "guideTitle": "图鉴怎么用",
        "guideLead": "七个栏目都由同一份数据源生成，可搜索；解锁进度来自本机浏览器。",
        "guide": [
            {"t": "谥号字库", "d": "十六字的谥法出处、引文、加分公式、治理裁定与下一朝遗产。"},
            {"t": "历代帝王", "d": "十九位真实帝王对照，庙号与谥号分列，严格谥字者参与「千载同谥」。"},
            {"t": "结局与成就", "d": "五层结局体系、在位中止、特殊驾崩、天命判定与八项成就的解锁状态。"},
            {"t": "术语表", "d": "读不懂的词在这里查；游戏里也能随时点顶栏「术语」。"}
        ]
    },
}
PAGES = {"index": "首页", "game": "入朝理政", "scribe": "史官试笔", "codex": "历代图鉴"}


def bar(page):
    links = "".join(
        f'<a href="{p}.html" class="{"gg-on" if p == page else ""}">{n}</a>'
        for p, n in PAGES.items()
    )
    return ('<div class="gg-bar">\n'
            '<a class="gg-brand" href="index.html"><span class="gg-seal">盖</span>'
            '<b>盖棺：一字千年</b><small>谥号模拟经营</small></a>\n'
            f'<nav class="gg-nav">{links}'
            '<button class="gg-tool" id="gg-terms">术语</button>'
            '<button class="gg-tool" id="gg-help">玩法</button>'
            '<button class="gg-tool" id="gg-mute"></button>'
            '</nav>\n</div>\n')


def layer(page):
    fab = '<button class="gg-fab" id="gg-undo" disabled>↩ 撤回上一诏</button>\n' if page == "game" else ""
    return ('<div class="gg-mask" id="gg-mask"><div class="gg-modal" id="gg-modal"></div></div>\n'
            '<div class="gg-toast" id="gg-toast"></div>\n' + fab)


def shared_js(page):
    conf = dict(GUIDES[page]); conf["page"] = page
    return (SHARED.replace("/*__PAGE__*/", json.dumps(conf, ensure_ascii=False))
                  .replace("/*__TERMS__*/", json.dumps(TERMS, ensure_ascii=False)))


def fill(html, page, extra_script=""):
    html = html.replace("/*__SITE_CSS__*/", CSS)
    html = html.replace("/*__SITE_BAR__*/", bar(page))
    html = html.replace("/*__SITE_LAYER__*/", layer(page))
    html = html.replace("/*__SITE_JS__*/", shared_js(page))
    html = html.replace("/*__SITE_SCRIPT__*/", extra_script)
    html = html.replace("/*__SITE_DATA__*/", "const GG_DATA = " + json.dumps(GG_DATA, ensure_ascii=False) + ";")
    return html


def wrap_proto(src_name, page, title):
    html = (BASE / src_name).read_text(encoding="utf-8")
    html = re.sub(r"<title>.*?</title>", f"<title>{title} · 盖棺：一字千年</title>", html, count=1)
    desc = ('<meta name="description" content="《盖棺：一字千年》线上完整版：'
            '受天命谥号、经营一朝、驾崩定谥、史官书写、后世定论。">\n')
    html = html.replace('<meta name="viewport" content="width=device-width,initial-scale=1">',
                        '<meta name="viewport" content="width=device-width,initial-scale=1">\n' + desc, 1)
    html = html.replace("</head>", "<style>\n" + CSS + "\n</style>\n</head>", 1)
    html = html.replace("<body>", "<body>\n" + bar(page), 1)
    extra = ("<script>\n" + shared_js(page) + "\n</script>\n")
    html = html.replace("</body>", layer(page) + extra + "</body>", 1)
    return html


# ---------------------------------------------------------------- 生成四页
pages = {
    "index.html": fill(text("入口页模板.html"), "index", INDEX_SCRIPT),
    "codex.html": fill(text("图鉴页模板.html"), "codex", CODEX_SCRIPT),
    "game.html": wrap_proto("盖棺-主循环原型.html", "game", "入朝理政"),
    "scribe.html": wrap_proto("史官书写-可玩原型.html", "scribe", "史官试笔"),
}

for name, html in pages.items():
    if "/*__" in html:
        errors.append(f"{name} 仍有未替换占位符")
    if "gg-bar" not in html or "window.GG" not in html:
        errors.append(f"{name} 缺少共享层")
    if "<title>" not in html or "</body>" not in html:
        errors.append(f"{name} 结构不完整")
    (OUT / name).write_text(html, encoding="utf-8")

# 配图随站点一起发布：线上站点与 VibeHub 素材包各放一份
art_src = BASE / "配图"
art_files = sorted(art_src.glob("*.jpg")) if art_src.exists() else []
for target in (OUT, BASE / "发布素材" / "盖棺-站点四页"):
    dest = target / "配图"
    dest.mkdir(parents=True, exist_ok=True)
    for img in art_files:
        shutil.copy2(img, dest / img.name)

# 链接完整性
for target in ["index.html", "game.html", "scribe.html", "codex.html"]:
    if not (OUT / target).exists():
        errors.append(f"导航目标缺失：{target}")

# 共享层一致性：四个页面注入的是同一份 CSS / JS
for name in pages:
    s = (OUT / name).read_text(encoding="utf-8")
    if CSS.strip()[:120] not in s:
        errors.append(f"{name} 未注入共享样式")
    if "var CONF =" not in s:
        errors.append(f"{name} 未注入共享脚本")

if errors:
    print("构建校验未通过：")
    for e in errors:
        print("  -", e)
    raise SystemExit(1)

print(f"已生成线上站点 → {OUT}")
for name in pages:
    p = OUT / name
    print(f"  {name:14s} {p.stat().st_size/1024:7.1f} KiB")
print(f"  版本 v{VERSION}｜术语 {len(TERMS)} 条｜谥字 {len(lib['chars'])} 个｜帝王 {len(codex['emperors'])} 位"
      f"｜事件卡 {len(cards['cards'])} 张｜朝代 {len(dyn['dynasties'])} 朝")
