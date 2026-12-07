# -*- coding: utf-8 -*-
"""v2.0 数据补齐：初政卡、政策回响、天命继承、谥号组合、史官大事专条、版本统一。
改数据后重跑五个生成脚本即可同步文档与原型。"""
import json
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代")


def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def save(name, data):
    (BASE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


cards_doc = load("盖棺-事件卡库.json")
lib = load("盖棺-谥号字库.json")
end = load("盖棺-结局表.json")
scr = load("盖棺-史官书写分支树.json")
dyn = load("盖棺-朝代模板.json")
codex = load("盖棺-帝王图鉴.json")

# ---------------------------------------------------------------- ① 初政卡 8 张
NEW_CARDS = [
    {
        "id": "E068", "name": "大行皇帝丧仪", "category": "礼制", "stage": "early", "require": None,
        "text": "梓宫未葬，礼部进《三年之丧议》：新君宜成服守制，百官请权以日易月，宗室中亦有人主张从简薄葬、省下经费充边饷。这一道丧仪诏书，是本朝第一笔写进起居注的抉择。",
        "context": "史笔按语：历代新君常借丧仪定下「孝」或「礼」的基调；守制与从权之争，表面是礼文，实则是国用与名分谁先。",
        "options": [
            {"label": "成服三年", "stats": {"rite": 3, "treasury": -2, "court": -1}, "posthumous": {"孝": 2},
             "faction": {"士族": 1, "军方": -1}, "flags": ["起居注"], "unlock": []},
            {"label": "以日易月", "stats": {"rite": 1, "court": 2}, "posthumous": {"孝": 1, "恭": 1},
             "faction": {"士族": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "从简薄葬", "stats": {"treasury": 2, "rite": -2, "people": 1}, "posthumous": {"恭": 1, "文": 1},
             "faction": {"寒门": 1, "宗室": -1}, "flags": ["起居注"], "unlock": []},
        ],
    },
    {
        "id": "E069", "name": "元日改元诏", "category": "礼制", "stage": "early", "require": None,
        "text": "明日元日，太史令已择定新号。中书请一并下诏大赦、免逋赋，以显与民更始；户部则提醒，仓廪未复，赦得太宽便无粮可支。改元是给天下看的第一个年号，也是给史官看的第一个断限。",
        "context": "史笔按语：改元即重新纪年，史书由此分卷；「与民更始」四字常写在开国诏里，兑现与否要看三五年后的户口。",
        "options": [
            {"label": "改元并大赦减赋", "stats": {"treasury": -3, "people": 3, "rite": 1}, "posthumous": {"惠": 2},
             "faction": {"寒门": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "只改正朔", "stats": {"rite": 2, "court": 1}, "posthumous": {"文": 1, "恭": 1},
             "faction": {"士族": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "循用旧号", "stats": {"treasury": 1, "rite": -1, "court": -1}, "posthumous": {"穆": 1},
             "faction": {"宗室": 1}, "flags": ["起居注"], "unlock": []},
        ],
    },
    {
        "id": "E070", "name": "顾命旧臣", "category": "宫廷", "stage": "early", "require": None,
        "text": "先帝留下的三位顾命大臣仍在政事堂，诏敕非他们画诺不出。有人劝你尽换近侍以立威，有人主张分其职事、令六部直奏。新君初立，朝堂的人事比年号更早被群臣读懂。",
        "context": "史笔按语：顾命之臣的去留决定一朝中枢骨架；骤换则朝局震荡，尽留则政出多门，史书多以此判「朝堂」清浊。",
        "options": [
            {"label": "尽仍其旧", "stats": {"court": 2, "rite": 1}, "posthumous": {"恭": 1, "穆": 1},
             "faction": {"士族": 2}, "flags": [], "unlock": []},
            {"label": "分职直奏", "stats": {"court": 1, "army": -1, "people": 1}, "posthumous": {"文": 1, "昭": 1},
             "faction": {"寒门": 1, "士族": -1}, "flags": [], "unlock": []},
            {"label": "尽易近侍", "stats": {"court": -3, "army": 1}, "posthumous": {"厉": 1},
             "faction": {"宦官": 2, "士族": -2}, "flags": [], "unlock": []},
        ],
    },
    {
        "id": "E071", "name": "边关第一报", "category": "军事", "stage": "early", "require": None,
        "text": "北境都尉驰奏：烽燧频举，请增戍卒三千、预支明年军饷。兵部以为边将常虚报以邀粮，枢密则言新君初立，最易被试探。这道奏报压在案头，开年第一笔军国大计就此定调。",
        "context": "史笔按语：新君即位之初的边报，往往被邻国当作试探；增戍耗帑、不备示弱，其后果常在下一次秋防时显现。",
        "options": [
            {"label": "如数增戍", "stats": {"army": 2, "treasury": -3}, "posthumous": {"武": 1, "桓": 1},
             "faction": {"军方": 1}, "flags": [], "unlock": []},
            {"label": "核减虚数", "stats": {"army": 1, "treasury": -1, "court": 1}, "posthumous": {"文": 1},
             "faction": {"军方": -1, "寒门": 1}, "flags": [], "unlock": []},
            {"label": "置之不报", "stats": {"army": -2, "treasury": 1}, "posthumous": {"炀": 1},
             "faction": {"军方": -2}, "flags": ["藩镇"], "unlock": []},
        ],
    },
    {
        "id": "E072", "name": "籍田亲耕", "category": "民生", "stage": "early", "require": None,
        "text": "春耕将至，司农请修籍田之礼，天子亲推三推，以示重农；亦有人奏请免括田、罢苑囿之役，把话落到实政上。田间的一道诏令，往往比朝堂言论更久地留在民望里。",
        "context": "史笔按语：籍田是象征，免括田是实政；史家论「惠」，看的是仓廪与流民，不是仪注是否齐备。",
        "options": [
            {"label": "亲耕并免括田", "stats": {"people": 3, "rite": 1, "treasury": -2}, "posthumous": {"惠": 2},
             "faction": {"寒门": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "仅行籍田礼", "stats": {"rite": 2, "people": 1}, "posthumous": {"文": 1},
             "faction": {"士族": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "仍课旧额", "stats": {"treasury": 2, "people": -2}, "posthumous": {"厉": 1},
             "faction": {"士族": 1, "寒门": -1}, "flags": ["流民军"], "unlock": []},
        ],
    },
    {
        "id": "E073", "name": "太庙议谥", "category": "礼制", "stage": "early", "require": None,
        "text": "太常寺请为先帝定谥。礼官拟上美谥，起居郎却捧出一册实录：末年徭役、边费与宫变皆在卷中。你尚未为自己写下任何一字，却要先替上一位皇帝盖棺——这一课，史官会记着。",
        "context": "史笔按语：为先帝议谥是新君第一次操练「盖棺」之权；今日你如何取舍旧事，来日史馆便如何取舍你的旧事。",
        "options": [
            {"label": "从礼官上美谥", "stats": {"rite": 2, "court": 1}, "posthumous": {"孝": 2},
             "faction": {"士族": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "据实录平议", "stats": {"rite": 1, "court": -1, "people": 1}, "posthumous": {"文": 1, "昭": 1},
             "faction": {"寒门": 1, "宗室": -1}, "flags": ["起居注"], "unlock": []},
            {"label": "追尊加字", "stats": {"rite": 3, "treasury": -2}, "posthumous": {"穆": 1, "炀": 1},
             "faction": {"宗室": 2}, "flags": ["大工程"], "unlock": ["E043", "E063"]},
        ],
    },
    {
        "id": "E074", "name": "内帑与宫用", "category": "财政", "stage": "early", "require": None,
        "text": "内府呈上先帝末年的宫用簿：织造、赏赐、苑囿三项几占岁入之半。少府请裁撤以实边储，内廷则言新君即位不可过分示俭，恐失体统。簿册末页留白，等你朱批。",
        "context": "史笔按语：裁宫用最易得罪近臣、最难写进功德碑；史家却常以「恭」「炀」之分，取决于这一笔朱批。",
        "options": [
            {"label": "裁宫用实边储", "stats": {"treasury": 3, "army": 1, "court": -1}, "posthumous": {"恭": 2},
             "faction": {"宦官": -2, "军方": 1}, "flags": [], "unlock": []},
            {"label": "酌减织造", "stats": {"treasury": 1, "rite": 1}, "posthumous": {"恭": 1, "文": 1},
             "faction": {"宦官": -1}, "flags": [], "unlock": []},
            {"label": "增修苑囿", "stats": {"treasury": -3, "rite": 1, "people": -1}, "posthumous": {"炀": 2},
             "faction": {"宦官": 2}, "flags": ["大工程"], "unlock": ["E043", "E063"]},
        ],
    },
    {
        "id": "E075", "name": "下诏求直言", "category": "文化", "stage": "early", "require": None,
        "text": "谏院请下诏求直言，许吏民封事奏闻；宰相担心讦告成风，反坏朝纲。也有老臣提醒：开言路容易，难在言来之后如何处置——史官会把第一封封事的下场写得清清楚楚。",
        "context": "史笔按语：求言诏几乎每朝都有，分别只在「言者得罪与否」；后世论「文」与「厉」，常从此处落笔。",
        "options": [
            {"label": "许吏民封事", "stats": {"people": 2, "court": -1, "rite": 1}, "posthumous": {"文": 2},
             "faction": {"寒门": 1, "士族": -1}, "flags": ["起居注"], "unlock": []},
            {"label": "设匦择善而纳", "stats": {"court": 1, "people": 1}, "posthumous": {"文": 1, "昭": 1},
             "faction": {"士族": 1}, "flags": ["起居注"], "unlock": []},
            {"label": "罪其讦者", "stats": {"court": 2, "people": -2}, "posthumous": {"厉": 2},
             "faction": {"士族": 1, "寒门": -2}, "flags": ["叛乱"], "unlock": []},
        ],
    },
]

existing = {c["id"] for c in cards_doc["cards"]}
added = [c for c in NEW_CARDS if c["id"] not in existing]
cards_doc["cards"].extend(added)

# ---------------------------------------------------------------- ② 政策回响
cards_doc["echoes"] = [
    {"id": "R01", "flag": "大工程", "delay": 3, "title": "工役余波", "preview": "三年后徭役之弊回到民望",
     "text": "三年前征发的丁夫陆续还乡，田畴荒了三熟。户部奏称丁籍减、仓廪虚，御史台却仍在等那道「毕功」的诏书。",
     "stats": {"treasury": -2, "people": -1}, "posthumous": {"文": 1, "炀": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R02", "flag": "封禅", "delay": 3, "title": "封禅账目", "preview": "三年后礼成而府库见底",
     "text": "封禅的碑石立好了，随行供亿的账簿却到今日才核完。沿途州县逋赋累累，太常寺奏请「礼成不可追论」。",
     "stats": {"treasury": -2, "rite": 2, "people": -1}, "posthumous": {"穆": 1, "炀": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R03", "flag": "求仙", "delay": 3, "title": "方士再至", "preview": "三年后方士持旧诏复来",
     "text": "当年遣出海的方士无功而返，却持着你亲笔的旧诏再请给驿。祠官不敢拦，起居郎照例把这一笔写在「祠祀」卷里。",
     "stats": {"treasury": -1, "rite": 1}, "posthumous": {"灵": 1}, "flags": ["求仙"], "max_per_reign": 2},
    {"id": "R04", "flag": "丹药", "delay": 3, "title": "丹力反噬", "preview": "三年后药力伤及余寿",
     "text": "尚药局呈上脉案：积年服丹，燥热侵骨。太医令只敢写「宜静摄」，不敢写那味丹名。",
     "stats": {"life": -1}, "posthumous": {"灵": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R05", "flag": "海外", "delay": 3, "title": "海舶归港", "preview": "三年后市舶之利与争讼同来",
     "text": "海舶终于归港，带回了异香与市舶之利，也带回了沿海豪右争利的讼牒。户部与市舶司各执一辞。",
     "stats": {"treasury": 2, "court": -1}, "posthumous": {"昭": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R06", "flag": "通胀", "delay": 3, "title": "钱轻物重", "preview": "三年后物价压到民望",
     "text": "新钱行用三年，斗米之价倍于旧岁。市井以物易物，户部仍在奏称「钱币流通无碍」。",
     "stats": {"treasury": -1, "people": -1}, "posthumous": {"厉": 1}, "flags": ["通胀"], "max_per_reign": 2},
    {"id": "R07", "flag": "流民军", "delay": 3, "title": "流民成伍", "preview": "三年后流民结伍，军备受牵",
     "text": "当年失籍的流民已自相结伍，州郡不敢上报，只调边军回防。兵部奏称「军伍分戍，边防渐虚」。",
     "stats": {"army": -1, "people": -1}, "posthumous": {"厉": 1}, "flags": ["流民军"], "max_per_reign": 2},
    {"id": "R08", "flag": "藩镇", "delay": 3, "title": "节镇自署", "preview": "三年后藩镇自署官吏",
     "text": "节度使三年不请朝命，自署管内官吏，奏表却仍称「恭候圣裁」。中书门下收了表，不敢拟旨。",
     "stats": {"army": 1, "court": -1}, "posthumous": {"庄": 1, "厉": 1}, "flags": ["藩镇"], "max_per_reign": 2},
    {"id": "R09", "flag": "北伐", "delay": 3, "title": "北伐粮尾", "preview": "三年后军资尾欠才结清",
     "text": "北伐的捷报早已颁告天下，转运使今日才把尾欠的粮草账结清。边郡仓空，招募新卒的诏令只能再缓一年。",
     "stats": {"army": -1, "treasury": -1}, "posthumous": {"武": 1, "炀": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R10", "flag": "叛乱", "delay": 3, "title": "乱后余党", "preview": "三年后余党仍在州县",
     "text": "当年檄文里的名字大半已诛，可州县报送的「自首册」还有厚厚一叠。朝堂争论该赦还是该再按问。",
     "stats": {"court": -1, "army": -1}, "posthumous": {"武": 1, "厉": 1}, "flags": [], "max_per_reign": 2},
    {"id": "R11", "flag": "继承不稳", "delay": 3, "title": "储位私议", "preview": "三年后储位之议复起",
     "text": "东宫属官三年未备，宗室私议却从未停过。起居郎记下今日殿上一句「此事容后再议」。",
     "stats": {"court": -1}, "posthumous": {"哀": 1}, "flags": ["继承不稳"], "max_per_reign": 2},
    {"id": "R12", "flag": "起居注", "delay": 3, "title": "旧注复核", "preview": "三年后旧注被史馆复核",
     "text": "史馆按例复核三年前的起居注，把当年那几道诏令并排摊开。字句无改，褒贬却在并置中自己显了出来。",
     "stats": {"rite": 1}, "posthumous": {"文": 1}, "flags": [], "max_per_reign": 2},
]
cards_doc["echo_rules"] = {
    "说明": "选项一旦带标记，便把对应回响排进队列；到期在岁末结算，写进起居注与年表。「这道诏令三年后回来找你」由它承载。",
    "触发": "按选项 flags 匹配 echoes.flag，入队年份 = 当前年 + delay；同一回响每朝最多触发 max_per_reign 次。",
    "结算": "岁末先结算到期回响，再扣余寿、做派系结算；回响若使任一数值触底，同样可在位中止。",
    "取样": "回响记录标 echo:true，按重要度参与史馆三段取样，可与大事专条并列。",
}

# ---------------------------------------------------------------- ③ 天命继承
if not any(v.get("type") == "半谶" for v in end["fate_verdicts"]):
    end["fate_verdicts"].append({
        "id": "F5", "type": "半谶", "grade": "美谥半合",
        "desc": "天命二字，只应了一字。史册记下你做到的那一半，另一半留给后人争论。",
        "legacy": {"rite": 1},
    })
end["fate_rules"]["相合"] = "天命按字拆分：全部命中为成谶/应谶；美谥天命命中一半为半谶；一字未中为未竟（恶谥天命则为改命）。"
end["fate_rules"]["遗产"] = "以「后世定论」的判定为准：成谶给下一朝礼法 +3，半谶给礼法 +1，改命给下一朝抽卡数 +1。"

end["target_rules"] = {
    "说明": "下一朝的天命不是上一朝定谥的照抄，而是后世追想、新朝矫弊与前朝余烈共同掷下的评语。防止跨朝连续滑向双恶谥。",
    "pools": {
        "承平": ["孝文", "孝武", "文武", "孝惠", "恭穆", "献文", "昭桓", "文", "武", "孝", "惠", "恭", "穆", "昭"],
        "矫弊": ["孝文", "孝惠", "恭穆", "献文", "文武", "昭桓", "文惠", "恭献", "孝", "惠", "文", "恭", "穆", "懿", "庄", "桓"],
        "惩戒": ["炀", "厉", "灵", "哀", "悼"],
    },
    "inherit": {
        "首朝": "孝武",
        "美谥沿用概率": 0.55,
        "恶谥沿用概率": 0.12,
        "恶谥沿用截字": 1,
        "恶谥改入惩戒池概率": 0.10,
        "连续恶谥上限": 1,
        "在位中止": "新朝从矫弊池另起，不沿用中止之朝",
    },
    "bad_chars": ["炀", "厉", "灵", "哀", "悼"],
    "notes": [
        "美谥天命：过半沿用上一朝定谥（后世追慕），其余从承平池另掷，避免每朝都重复同一个字。",
        "恶谥天命：只截取一字留存，且连续两朝恶谥天命被硬性禁止；多数新朝从矫弊池取字，呼应「新朝欲洗前朝之弊」。",
        "惩戒池保留少数恶谥天命，让「逆天改命」仍是可得的戏剧性结局，而不再是随机打法下的常态。",
    ],
}

# ---------------------------------------------------------------- ④ 谥号组合与庙号
lib["compound_rules"] = {
    "说明": "双字谥不是任意两字拼接。按谥品排序，上谥在前、中谥次之、下谥独占；相冲之字只取分高者。",
    "order": ["上谥", "中谥", "下谥"],
    "pairs": [
        {"rule": "上谥相承", "example": "孝文 / 文武", "note": "两字皆上谥，按分值降序并称，最多两字。"},
        {"rule": "上中相次", "example": "昭桓 / 恭穆", "note": "上谥在前、中谥在后，不得倒置。"},
        {"rule": "下谥居首则独占", "example": "炀 / 厉 / 灵", "note": "下谥分值居全局最高时只取一个下谥字；若美谥分值更高，下谥被压制不列，改取 1–2 个美谥。"},
        {"rule": "压制避重", "example": "文压制炀", "note": "若两字构成压制关系且分值相若，只取压制方。"},
        {"rule": "同品避复", "example": "厉灵（不取）", "note": "两个下谥不得连称；两个上谥可连称但须不同字。"},
    ],
    "bad_chars": ["炀", "厉", "灵", "哀", "悼"],
    "notes": [
        "庙号与谥号分列：庙号由庙号判定表取定，谥字由分值门槛与双字组合规则取定，两者不互相替代。",
        "天命谥号同样过此规则，因此不会出现「厉灵」这类双恶谥天命；下谥被美谥压制时，恶谥不进定谥。",
    ],
}
lib["temple_rules"] = [
    {"name": "太祖", "test": {"all": [{"type": "first_dynasty"}, {"type": "score", "key": "武", "min": 2}]},
     "note": "开国而有武功。"},
    {"name": "太宗", "test": {"all": [{"type": "score_sum", "keys": ["文", "武"], "min": 5}]},
     "note": "继业而有文治武功。"},
    {"name": "中宗", "test": {"all": [{"type": "flag", "key": "继承危机", "min": 1}, {"type": "stat", "key": "court", "min": 60}]},
     "note": "储位动而复定、朝堂不坠。"},
    {"name": "世宗", "test": {"all": [{"type": "stat", "key": "court", "min": 70}, {"type": "year", "min": 6}]},
     "note": "承统而能中兴。"},
    {"name": "高宗", "test": {"default": True}, "note": "守成之君，功不逮前。"},
]
lib["scoring_pipeline"] = [
    "1. 每局结束汇总 16 字分值（0-9）",
    "2. 标记压制：若 A 压制 B，则 A 分值 ≥ B 时 B 分值 -1（最低 0）",
    "3. 按分值降序取前 1-3 字，分值需 ≥ 该字的分值门槛",
    "4. 依双字组合规则裁定：上谥在先、中谥次之、下谥居首则独占、相冲取一",
    "5. 依庙号判定表取庙号，输出「庙号 + 谥字 + 皇帝」；庙号与谥号分列，绝不互代",
    "6. 史官书写阶段可对单字分值做 ±1~2 修正，得到「官修谥号」与「真相版本」两套结果",
]

# ---------------------------------------------------------------- ⑤ 史官大事专条
scr["chronicle_rules"]["flag_entries"] = [
    {"flag": "封禅", "title": "封禅大典", "truth_score": {"穆": 1, "炀": 1},
     "text": "封禅勒石，礼官请全录仪注；沿途供亿与州县逋赋，另有一册账簿压在史馆案底。"},
    {"flag": "求仙", "title": "求仙遣使", "truth_score": {"灵": 1},
     "text": "遣方士入海求药，诏书在、船不返。起居郎只记「遣使」，未记所费几许。"},
    {"flag": "大工程", "title": "大役兴作", "truth_score": {"炀": 1, "文": 1},
     "text": "堤成而丁籍减。工部奏称万世之利，州县册上却添了三熟荒田。"},
    {"flag": "藩镇", "title": "节镇擅命", "truth_score": {"厉": 1, "庄": 1},
     "text": "节度使自署官吏，奏表仍称恭候圣裁。史馆该照录表文，还是照录实情？"},
    {"flag": "北伐", "title": "北伐始末", "truth_score": {"武": 1, "炀": 1},
     "text": "捷报已颁天下，转运使的尾欠粮册却直到今日才送到史馆。"},
    {"flag": "通胀", "title": "钱法更张", "truth_score": {"厉": 1},
     "text": "新钱行用三年，斗米倍价；户部奏称流通无碍，市井却已以物易物。"},
    {"flag": "起居注", "title": "起居注旧例", "truth_score": {"文": 1},
     "text": "史馆复核旧注，几道诏令并排摊开，字句无改而褒贬自见。"},
    {"flag": "叛乱", "title": "乱后按问", "truth_score": {"厉": 1},
     "text": "檄文里的名字大半已诛，自首册仍有厚厚一叠；赦与再按问，两说并陈。"},
]
scr["chronicle_rules"]["专条"] = "主循环中，本朝累计的重大标记最多替换 2 条普通起居注，成为「大事专条」；总条数恒为 6，篇幅配额不变。专条真值含恶谥字，直书代价因此更重。独立小游戏无当朝标记，仍用固定 6 条。"
scr["calibration"]["专条说明"] = "大事专条由主循环按标记动态生成，最多 2 条；独立原型的六条固定条目与校准基线保持不变。"

# ---------------------------------------------------------------- ⑤-b 手感：初寿
dyn["time_rules"]["initial_life"] = 20
dyn["time_rules"]["note"] = (
    "寿数即预计在位年数，起手二十年：每年岁末减 1，归零即驾崩定谥；40 年只是防止续命叠加失控的兜底。"
    "v2.0 校准（每档 300–400 局随机对局）：初政卡与政策回响加入后，初寿 22 的在位中止率升到 13–16%；"
    "初寿 20 降至约 6%、平均在位 22.5 年、寿终正寝近四成，故改取 20。"
    "服丹、求仙、迁宫等续命抉择因此成为真选择——多活几年，往往要拿礼法、民望或谥号字去换。"
)

# ---------------------------------------------------------------- ⑥ 版本统一
for doc in (cards_doc, lib, end, scr, dyn, codex):
    doc["version"] = "2.0"
cards_doc["notes"] = [n for n in cards_doc.get("notes", []) if "史官书写阶段作为独立条目" not in n and not n.startswith("v2.0：")]
cards_doc["notes"].append("v2.0：初政卡扩至 12 张，新增 12 条三年政策回响；重大标记已可成为史官阶段的大事专条。")

save("盖棺-事件卡库.json", cards_doc)
save("盖棺-谥号字库.json", lib)
save("盖棺-结局表.json", end)
save("盖棺-史官书写分支树.json", scr)
save("盖棺-朝代模板.json", dyn)
save("盖棺-帝王图鉴.json", codex)

print("初政卡新增:", len(added), "张，early 共", sum(1 for c in cards_doc["cards"] if c["stage"] == "early"), "张")
print("政策回响:", len(cards_doc["echoes"]), "条 | 大事专条:", len(scr["chronicle_rules"]["flag_entries"]), "条")
print("六份数据源版本统一为 2.0")
