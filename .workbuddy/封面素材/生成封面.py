# -*- coding: utf-8 -*-
"""把 AI 生成的无字背景与精确中文排版合成为作品封面。"""
import base64
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path('C:/Users/18531/Desktop/朝代')
HERE = ROOT / '.workbuddy' / '封面素材'
OUT = ROOT / '发布素材'
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

bgs = sorted(HERE.glob('*.png'))
if not bgs:
    raise SystemExit('未找到背景图')
b64 = base64.b64encode(bgs[0].read_bytes()).decode('ascii')

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden}
body{font-family:"STKaiti","KaiTi","Kaiti SC","楷体","SimSun",serif;color:#26221d;-webkit-font-smoothing:antialiased}
.stage{position:relative;width:1600px;height:900px;overflow:hidden;background:#eee3cb}
.paper{position:absolute;inset:0;background-image:url(data:image/png;base64,__B64__);background-size:cover;background-position:center center}
.wash{position:absolute;inset:0;background:linear-gradient(90deg,rgba(247,239,221,.94) 0%,rgba(247,239,221,.86) 26%,rgba(247,239,221,.42) 47%,rgba(247,239,221,0) 66%),linear-gradient(0deg,rgba(247,239,221,.42) 0%,rgba(247,239,221,0) 32%)}
.frame{position:absolute;inset:34px;border:1px solid rgba(150,116,64,.55)}
.frame2{position:absolute;inset:42px;border:1px solid rgba(150,116,64,.22)}
.ghost{position:absolute;right:78px;top:96px;font-size:520px;line-height:1;color:rgba(38,34,29,.055);font-family:"STKaiti","KaiTi",serif;pointer-events:none}

.content{position:absolute;left:132px;top:158px;width:760px}
.eyebrow{font-family:"SimSun","宋体",serif;font-size:16px;letter-spacing:.46em;color:#a7332a;font-weight:bold;margin-bottom:30px}
.rule{width:118px;height:2px;background:linear-gradient(90deg,#a7332a,rgba(167,51,42,0));margin-bottom:38px}
.title{position:relative;display:flex;align-items:flex-start;gap:30px}
.title h1{font-size:168px;line-height:1.06;letter-spacing:.12em;font-weight:normal;text-shadow:0 3px 0 rgba(38,34,29,.13)}
.seal{margin-top:34px;width:84px;height:84px;background:#a7332a;color:#f7efdd;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:27px;line-height:1.18;border:3px solid #8e2a22;box-shadow:0 2px 0 rgba(142,42,34,.35);transform:rotate(-3deg)}
.subtitle{display:flex;align-items:center;gap:26px;margin-top:16px}
.subtitle span{font-family:"SimSun","宋体",serif;font-size:47px;letter-spacing:.42em;color:#3a332a}
.subtitle i{display:block;height:1px;background:#a8844c;flex:1;opacity:.75}
.tagline{margin-top:42px;font-size:22px;line-height:2.05;letter-spacing:.09em;color:rgba(38,34,29,.82);width:640px}
.chips{display:flex;gap:12px;margin-top:44px}
.chips div{font-family:"SimSun","宋体",serif;font-size:15px;letter-spacing:.12em;color:#4a4034;border:1px solid rgba(120,92,52,.55);padding:9px 16px;background:rgba(255,252,243,.35)}

.vertical{position:absolute;right:104px;top:150px;padding:16px 10px;background:rgba(247,239,221,.62);writing-mode:vertical-rl;font-family:"SimSun","宋体",serif;font-size:18px;letter-spacing:.36em;color:rgba(38,34,29,.82)}
.vertical small{font-size:14px;letter-spacing:.3em;color:rgba(167,51,42,.95)}
.seal-lg{position:absolute;right:118px;bottom:118px;width:112px;height:112px;border:4px double #a7332a;color:#a7332a;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;place-items:center;font-size:30px;line-height:1;transform:rotate(3deg);opacity:.9}
.foot{position:absolute;left:132px;bottom:82px;font-family:"SimSun","宋体",serif;font-size:15px;letter-spacing:.22em;color:rgba(38,34,29,.8)}
.foot b{color:#a7332a;font-weight:normal}

/* 方形版：重新构图，标题缩小并居中 */
body.square .stage{width:1080px;height:1080px}
body.square .paper{background-position:center 42%}
body.square .wash{background:linear-gradient(180deg,rgba(247,239,221,.90) 0%,rgba(247,239,221,.74) 45%,rgba(247,239,221,.05) 78%),linear-gradient(90deg,rgba(247,239,221,.35),rgba(247,239,221,.15))}
body.square .content{left:110px;top:150px;width:860px}
body.square .eyebrow{font-size:15px;margin-bottom:26px}
body.square .title h1{font-size:142px}
body.square .seal{width:72px;height:72px;font-size:23px}
body.square .subtitle span{font-size:40px}
body.square .tagline{font-size:21px;width:720px;margin-top:36px}
body.square .chips{margin-top:36px;flex-wrap:wrap}
body.square .ghost{right:40px;top:420px;font-size:440px}
body.square .vertical{right:70px;top:120px}
body.square .seal-lg{right:78px;bottom:78px;width:88px;height:88px;font-size:28px}
body.square .foot{display:none}
"""

BODY = """
<div class="stage">
  <div class="paper"></div><div class="wash"></div>
  <div class="frame"></div><div class="frame2"></div>
  <div class="ghost">谥</div>
  <div class="content">
    <div class="eyebrow">谥 号 模 拟 经 营 · 一 人 一 朝</div>
    <div class="rule"></div>
    <div class="title"><h1>盖棺</h1><div class="seal"><span>定</span><span>谥</span></div></div>
    <div class="subtitle"><i></i><span>一字千年</span><i></i></div>
    <p class="tagline">受天命谥号，经营一朝；驾崩定谥，<br>再由史官直书或曲笔，写定后世定论。</p>
    <div class="chips">
      <div>六十七张事件卡</div><div>五朝传承</div><div>史官三重版本</div><div>历代图鉴</div>
    </div>
  </div>
  <div class="vertical"><small>逸周书 · 谥法解</small>　一字之褒，荣于华衮</div>
  <div class="seal-lg"><span>盖</span><span>棺</span><span>论</span><span>定</span></div>
  <div class="foot"><b>盖棺：一字千年</b>　·　四页站点　·　六份数据源　·　纯静态可玩</div>
</div>
"""


def build(shape, w, h, dst):
    css = CSS.replace('__B64__', b64)
    cls = 'square' if shape == 'square' else 'wide'
    html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="color-scheme" content="light"><style>' + css + '</style></head>'
            '<body class="' + cls + '">' + BODY + '</body></html>')
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='gg-cover-'))
    f = tmp / 'cover.html'
    f.write_text(html, encoding='utf-8')
    profile = tempfile.mkdtemp(prefix='gg-cover-prof-')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
           '--force-device-scale-factor=1', '--virtual-time-budget=4000',
           '--window-size=%d,%d' % (w, h), '--user-data-dir=' + profile,
           '--screenshot=' + str(dst), f.as_uri()]
    try:
        subprocess.run(cmd, capture_output=True, timeout=90)
    except subprocess.TimeoutExpired:
        pass
    print(dst.name, 'OK' if dst.exists() and dst.stat().st_size > 20000 else '失败',
          dst.stat().st_size if dst.exists() else 0, '字节')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'wide'):
        build('wide', 1600, 900, OUT / '封面-主视觉.png')
    if which in ('all', 'square'):
        build('square', 1080, 1080, OUT / '封面-方形版.png')
