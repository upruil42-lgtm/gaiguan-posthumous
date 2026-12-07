# -*- coding: utf-8 -*-
"""主循环 v2.0：政策回响、大事专条、庙号/双字谥号数据驱动、天命继承、存档读档。"""
from pathlib import Path

TPL = Path(r"C:\Users\18531\Desktop\朝代\.workbuddy\主循环原型模板.html")
t = TPL.read_text(encoding="utf-8")
n = 0


def rep(old, new, tag):
    global t, n
    if old not in t:
        raise SystemExit("未找到替换点：" + tag)
    if t.count(old) != 1:
        raise SystemExit("替换点不唯一：" + tag + " ×" + str(t.count(old)))
    t = t.replace(old, new, 1)
    n += 1
    print("  ✓", tag)


# ---------------------------------------------------------------- 界面：续玩按钮、史笔按语
rep('<button class="primary" id="btn-start">即位</button>',
    '<button class="primary" id="btn-start">即位</button>\n'
    '<button class="plain" id="btn-resume" style="margin-left:8px;display:none">续前朝</button>\n'
    '<button class="plain" id="btn-reset" style="margin-left:8px">重开本朝</button>',
    "开局续玩/重开按钮")

rep('<div class="chips" id="play-flags"></div>\n<div id="play-options"></div>',
    '<div class="chips" id="play-flags"></div>\n'
    '<div class="note" id="play-note"></div>\n'
    '<div id="play-options"></div>',
    "事件页史笔按语")

# ---------------------------------------------------------------- 常量与初始状态
rep("const TIME = DYN.time_rules;",
    "const TIME = DYN.time_rules;\nconst TRULE = END.target_rules;\n"
    "const GRADES = {}; LIB.chars.forEach(c => { GRADES[c.char] = c.grade; });\n"
    "Scribe.configure({ bad_chars:TRULE.bad_chars, grades:GRADES, order:LIB.compound_rules.order });",
    "注入谥号组合规则")

rep("const TARGETS = ['孝武','孝文','文武','孝惠','恭穆','昭桓','献文','文','武','桓','献','恭','惠','昭','炀','厉','灵','哀','悼'];\n"
    "const BAD_TARGET = /[炀厉灵哀悼]/;",
    "const TARGETS = TRULE.pools['承平'].concat(TRULE.pools['矫弊']);\n"
    "const BAD_TARGET = new RegExp('['+TRULE.bad_chars.join('')+']');",
    "天命池与恶谥判定数据化")

rep("const STORE_KEY = 'gaiguan-codex-v1';\n\n"
    "let G = { dynasty:1, target:'孝武', legacy:{}, legacyName:'无',\n"
    "          history:[], chars:{}, endings:{}, crisis:{}, achieved:{} };\nlet S;",
    "const STORE_KEY = 'gaiguan-codex-v2';\nconst SAVE_KEY = 'gaiguan-save-v2';\n"
    "const SCREEN_LABEL = {intro:'受命',play:'议政',yearend:'岁末',death:'驾崩',entry:'史馆',cp:'检查点',"
    "final:'进呈','scribe-result':'定稿',ending:'终局',chronicle:'年表',endlist:'结局一览',codex:'图鉴'};\n\n"
    "function freshG(){ return { dynasty:1, target:TRULE.inherit['首朝'], legacy:{}, legacyName:'无',\n"
    "          history:[], chars:{}, endings:{}, crisis:{}, achieved:{}, badStreak:0, wasReign:false, nextTarget:'' }; }\n"
    "let G = freshG();\nlet S;\nlet READY = false, HAS_SAVE = false, SAVE_INFO = '';",
    "全局状态与存档键")

# ---------------------------------------------------------------- 存档读写
rep("function currentDynasty(){ return DYN.dynasties[(G.dynasty-1) % DYN.dynasties.length]; }",
    '''function saveGame(){
  if(!READY || !S) return;
  try{
    if(typeof localStorage==='undefined') return;
    const sel = (S.selected instanceof Set) ? Array.from(S.selected) : (S.selected||[]);
    const snap = { v:2, G:G, S:Object.assign({},S,{selected:sel}),
      info:'第 '+G.dynasty+' 朝 · '+S.era+S.year+' 年 · '+(SCREEN_LABEL[S.screen]||'本朝') };
    localStorage.setItem(SAVE_KEY, JSON.stringify(snap));
    HAS_SAVE = true; SAVE_INFO = snap.info;
  }catch(e){ /* 隐私模式、容量不足或测试环境无存储时退回内存 */ }
}
function loadGame(){
  try{
    if(typeof localStorage==='undefined') return;
    const raw = localStorage.getItem(SAVE_KEY); if(!raw) return;
    const d = JSON.parse(raw);
    if(d && d.v===2 && d.G && d.S){ HAS_SAVE = true; SAVE_INFO = d.info || '未完成的本朝'; }
  }catch(e){ /* 存档损坏时忽略，按新局处理 */ }
}
function clearSave(){
  HAS_SAVE = false; SAVE_INFO = '';
  try{ if(typeof localStorage!=='undefined') localStorage.removeItem(SAVE_KEY); }catch(e){}
}
function restoreGame(){
  try{
    if(typeof localStorage==='undefined') return;
    const d = JSON.parse(localStorage.getItem(SAVE_KEY)||'null');
    if(!d || d.v!==2 || !d.S) return;
    G = Object.assign(freshG(), d.G||{});
    S = d.S; S.selected = new Set(S.selected||[]);
    S.screen = S.screen || 'intro';
    restoreScreen(S.screen);
  }catch(e){ clearSave(); }
}
function restoreScreen(id){
  if(id==='intro') initIntro();
  else if(id==='play') renderPlay();
  else if(id==='yearend') renderYearEnd();
  else if(id==='death') renderDeath();
  else if(id==='entry') renderScribeEntry();
  else if(id==='cp'){
    const s=S.scribe, cp=SCR.checkpoints.find(c=>c.after_entry===s.idx && s.doneCP.indexOf(c.id)<0);
    scribeStep(cp ? {kind:'checkpoint',cp} : Scribe.next(s,SCR));
  }
  else if(id==='final') scribeStep({kind:'final'});
  else if(id==='scribe-result') sFinish();
  else if(id==='ending') showEnding();
  else if(id==='chronicle') openChronicle(S.chronicleBack||'death');
  else if(id==='endlist'){ renderEndList(); show('endlist'); }
  else if(id==='codex'){ renderCodex(); show('codex'); }
  else initIntro();
}

function currentDynasty(){ return DYN.dynasties[(G.dynasty-1) % DYN.dynasties.length]; }''',
    "整局存档与续玩")

# ---------------------------------------------------------------- 天命继承
rep("function normalizeTarget(t){",
    '''function isBadTarget(t){ return Array.from(t||'').some(ch => TRULE.bad_chars.indexOf(ch)>=0); }
function chooseNextTarget(lastTop, wasReign){
  const P=TRULE.pools, I=TRULE.inherit;
  if(wasReign) return pick(P['矫弊']);
  const bad = isBadTarget(lastTop);
  if(bad){
    if((G.badStreak||0) >= I['连续恶谥上限']) return pick(P['矫弊']);
    const r=Math.random();
    if(r < I['恶谥沿用概率']) return normalizeTarget(Array.from(lastTop||'').slice(0,I['恶谥沿用截字']).join(''));
    if(r < I['恶谥沿用概率'] + I['恶谥改入惩戒池概率']) return pick(P['惩戒']);
    return pick(P['矫弊']);
  }
  if(Math.random() < I['美谥沿用概率']) return normalizeTarget(lastTop) || pick(P['承平']);
  return pick(P['承平']);
}
function normalizeTarget(t){''',
    "天命继承抽池")

rep("    if((g[0]==='上谥'&&g[1]==='下谥') || (g[0]==='下谥'&&g[1]==='上谥')) return chars[0];",
    "    if((g[0]==='上谥'&&g[1]==='下谥') || (g[0]==='下谥'&&g[1]==='上谥')) return chars[0];\n"
    "    if(TRULE.bad_chars.indexOf(chars[0])>=0 && TRULE.bad_chars.indexOf(chars[1])>=0) return chars[0];",
    "双恶谥不并称")

rep("  $('#intro-note').textContent = '上一朝遗产：'+G.legacyName+'。本朝余寿 '+TIME.initial_life+' 年，每年岁末减 1，寿数归零即驾崩定谥；服丹、求仙等续命抉择会真实延长在位。国库、民望、军备、朝堂、礼法任一触底则当场中止本朝。';",
    "  $('#intro-note').textContent = '上一朝遗产：'+G.legacyName+'。本朝余寿 '+TIME.initial_life+' 年，每年岁末减 1，寿数归零即驾崩定谥；服丹、求仙等续命抉择会真实延长在位。国库、民望、军备、朝堂、礼法任一触底则当场中止本朝。'\n"
    "    + (HAS_SAVE ? '　｜　已存有未完成的本朝：'+SAVE_INFO+'，点「续前朝」可接着写。' : '');\n"
    "  $('#btn-resume').style.display = HAS_SAVE ? '' : 'none';\n"
    "  $('#btn-resume').textContent = HAS_SAVE ? '续前朝 · '+SAVE_INFO : '续前朝';",
    "开局页存档提示")

rep("        death:null, official:null, scribe:null, blended:null, fate:null, recorded:false };",
    "        death:null, official:null, scribe:null, blended:null, fate:null, recorded:false,\n"
    "        echoQueue:[], echoCount:{}, selected:null, screen:'intro', chronicleBack:'death' };",
    "本朝状态新增回响队列")

# ---------------------------------------------------------------- 自动存档
rep("function show(id){\n  document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));\n  $('#s-'+id).classList.add('active');\n}",
    "function show(id){\n  document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));\n"
    "  $('#s-'+id).classList.add('active');\n  if(S) S.screen = id;\n  saveGame();\n}",
    "切换界面即自动存档")

# ---------------------------------------------------------------- 数据驱动庙号与谥字
rep("function computeOfficial(){\n"
    "  const sc = predict();\n"
    "  const top = Object.keys(sc).filter(k=>sc[k]>0 && (LIB.chars.find(c=>c.char===k)||{}).game.threshold<=sc[k])\n"
    "    .sort((a,b)=>sc[b]-sc[a]).slice(0,3);\n"
    "  let temple = '高宗';\n"
    "  if(G.dynasty===1 && sc['武']>=2) temple='太祖';\n"
    "  else if((sc['文']||0)+(sc['武']||0)>=5) temple='太宗';\n"
    "  else if((S.flags['继承危机']||0)>0 && S.stats.court>=60) temple='中宗';\n"
    "  else if(S.stats.court>=70 && S.year>=6) temple='世宗';\n"
    "  return { name: temple+(top.join('')||'无谥')+'皇帝', top, scores:sc, temple };\n}",
    '''function ruleMet(c, sc){
  if(c.type==='first_dynasty') return G.dynasty===1;
  if(c.type==='score') return (sc[c.key]||0) >= c.min;
  if(c.type==='score_sum') return (c.keys||[]).reduce((a,k)=>a+(sc[k]||0),0) >= c.min;
  if(c.type==='flag') return (S.flags[c.key]||0) >= c.min;
  if(c.type==='stat') return S.stats[c.key] >= c.min;
  if(c.type==='year') return S.year >= c.min;
  return false;
}
function templeName(sc){
  const r=(LIB.temple_rules||[]).find(x => x.test && (x.test.default || (x.test.all||[]).every(c=>ruleMet(c,sc))));
  return r ? r.name : '高宗';
}
function officialChars(sc){
  const bad = TRULE.bad_chars;
  const list = Object.keys(sc).filter(k=>sc[k]>0 && (LIB.chars.find(c=>c.char===k)||{}).game.threshold<=sc[k])
    .sort((a,b)=>sc[b]-sc[a] || a.localeCompare(b));
  const bads = list.filter(k=>bad.indexOf(k)>=0);
  if(bads.length) return [bads[0]];
  const order = LIB.compound_rules.order;
  return list.sort((a,b)=>order.indexOf(GRADES[a])-order.indexOf(GRADES[b]) || sc[b]-sc[a] || a.localeCompare(b)).slice(0,2);
}
function computeOfficial(){
  const sc = predict();
  const top = officialChars(sc);
  const temple = templeName(sc);
  return { name: temple+(top.join('')||'无谥')+'皇帝', top, scores:sc, temple };
}''',
    "庙号与谥字组合改为数据驱动")

# ---------------------------------------------------------------- 后效预告与回响入队
rep("  $('#play-text').textContent = c.text;",
    "  $('#play-text').textContent = c.text;\n  $('#play-note').textContent = c.context || '';",
    "事件页显示史笔按语")

rep("    box.appendChild(optionButton(o.label, ss+'　'+pp+(ff?'　'+ff:'')+(fg?'　'+fg:''), '', () => chooseOption(i)));",
    "    box.appendChild(optionButton(o.label, ss+'　'+pp+(ff?'　'+ff:'')+(fg?'　'+fg:''), echoPreview(o), () => chooseOption(i)));",
    "选项显示后效预告")

rep("function optionButton(label, desc, hint, onClick, disabled){",
    '''function echoPreview(o){
  const hits=(CARDS.echoes||[]).filter(r=>(o.flags||[]).indexOf(r.flag)>=0).slice(0,2);
  return hits.length ? '后效（'+hits.map(r=>r.delay+' 年后 · '+r.preview).join('；')+'）' : '';
}
function queueEchoes(o, source){
  (o.flags||[]).forEach(f => {
    (CARDS.echoes||[]).filter(r=>r.flag===f).forEach(r=>{
      const used=S.echoCount[r.id]||0;
      if(used >= (r.max_per_reign||2)) return;
      S.echoCount[r.id]=used+1;
      S.echoQueue.push({ id:r.id, due:S.year+r.delay, rule:r, from:source });
    });
  });
}
function settleEchoes(){
  const due=S.echoQueue.filter(e=>e.due<=S.year);
  if(!due.length) return;
  S.echoQueue=S.echoQueue.filter(e=>e.due>S.year);
  due.forEach(e=>{
    const r=e.rule;
    Object.keys(r.stats||{}).forEach(k=>{ S.stats[k]=clamp(S.stats[k]+r.stats[k],0,100); });
    Object.keys(r.posthumous||{}).forEach(k=>{ S.scores[k]=clamp((S.scores[k]||0)+r.posthumous[k],0,9); });
    (r.flags||[]).forEach(f=>{ S.flags[f]=(S.flags[f]||0)+1; });
    const rec={ year:S.year, era:S.era, stage:phaseOf(S.year), card:r.id, name:r.title,
      label:'三年前那道诏令', scores:Object.assign({},r.posthumous||{}), flags:(r.flags||[]).slice(),
      chain:false, echo:true, text:S.era+S.year+' · '+r.title+'：'+r.text };
    S.records.push(rec); S.log.push(rec.text);
  });
}

function optionButton(label, desc, hint, onClick, disabled){''',
    "回响队列与岁末结算函数")

rep("  (o.unlock||[]).forEach(id => { S.unlocked[id] = (S.unlocked[id]||0)+1; });",
    "  (o.unlock||[]).forEach(id => { S.unlocked[id] = (S.unlocked[id]||0)+1; });\n  queueEchoes(o, c.name);",
    "抉择入队三年回响")

# ---------------------------------------------------------------- 岁末渲染拆分
rep("function yearEnd(){\n  S.stats.life = clamp(S.stats.life-TIME.year_cost,0,100);",
    "function yearEnd(){\n  settleEchoes();\n  for(const k of ['treasury','people','army','court','rite','life']){\n"
    "    if(S.stats[k]<=0){ if(k==='life') die(); else reignEnd(k); return; }\n  }\n"
    "  S.stats.life = clamp(S.stats.life-TIME.year_cost,0,100);",
    "岁末先结算回响")

rep("  const sc = predict();\n  const pred = Object.keys(sc).filter(k=>sc[k]>=2).sort((a,b)=>sc[b]-sc[a]).slice(0,4)",
    "}\n\nfunction renderYearEnd(){\n  const sc = predict();\n  const pred = Object.keys(sc).filter(k=>sc[k]>=2).sort((a,b)=>sc[b]-sc[a]).slice(0,4)",
    "拆出纯渲染函数")

# yearEnd 末尾需调用 renderYearEnd()
rep("  $('#year-danger').textContent = dangerSummary();\n  renderStats(); show('yearend');\n}",
    "  $('#year-danger').textContent = dangerSummary();\n  renderStats(); show('yearend');\n  renderYearEnd_placeholder: void 0;\n}",
    "占位（下一步替换）")

# ---------------------------------------------------------------- 年表与取样
rep("  w += (r.flags||[]).length*3;\n  if(r.chain) w+=2;",
    "  w += (r.flags||[]).length*3;\n  if(r.chain) w+=2;\n  if(r.echo) w+=3;",
    "回响记录参与重要度取样")

rep("  S.selected = new Set(chosen.map(x=>x.i));\n  return chosen.map(x=>x.r);",
    "  S.selected = new Set(chosen.map(x=>x.i));\n  chosen.forEach(x => { x.r._selIndex = x.i; });\n  return chosen.map(x=>x.r);",
    "取样留下原记录索引")

rep("    const extra = (r.flags.length?'　｜　标记 '+r.flags.join('、'):'')+(r.chain?'　｜　连锁事件':'');",
    "    const extra = (r.flags.length?'　｜　标记 '+r.flags.join('、'):'')+(r.chain?'　｜　连锁事件':'')\n"
    "      +(r.echo?'　｜　政策回响':'');",
    "年表标注政策回响")

# ---------------------------------------------------------------- 史官大事专条
rep("function buildScribeEntries(){\n  const recs = sampleRecords();",
    '''function buildFlagEntries(expect, reason){
  const defs=(SCR.chronicle_rules&&SCR.chronicle_rules.flag_entries)||[];
  return defs.filter(d=>(S.flags[d.flag]||0)>0)
    .sort((a,b)=>(S.flags[b.flag]||0)-(S.flags[a.flag]||0))
    .slice(0,2).map((d,i)=>({
      id:'Z'+(i+1), title:d.title, flag_entry:true, truth_score:Object.assign({},d.truth_score),
      truth_text:d.text+'（本朝「'+d.flag+'」累计 ×'+(S.flags[d.flag]||0)+'）',
      expect_action:expect, expect_reason:reason,
      options:{
        '直书':{official:Object.assign({},d.truth_score),text:'照案底全录，供亿与丁籍一并入卷。'},
        '曲笔':{official:{'穆':1},text:'只录仪注与功成，删去账簿。'},
        '隐去':{official:{},text:'此条大事整条不录。'},
        '移祸':{official:{'厉':1},text:'归罪于有司奉行不善。'}
      }}));
}
function buildScribeEntries(){
  const recs = sampleRecords();''',
    "大事专条生成函数")

rep("  return Array.from({length:6},(_,i)=>{\n"
    "    const r = recs[i];\n"
    "    const truth = r ? Object.assign({},r.scores) : {};\n"
    "    const title = r ? r.name : '旧档残阙';\n"
    "    const sc = Object.keys(truth).length ? scoreText(truth) : '无谥分';\n"
    "    const body = r\n"
    "      ? r.era+r.year+' 年，'+r.name+'，你选择了「'+r.label+'」。底本记：'+sc+'。'\n"
    "      : '此条底本残阙，只余空页与墨渍，无从稽考。';\n"
    "    return { id:'J'+(i+1), title, truth_text:body, truth_score:truth, expect_action:expect, expect_reason:reason,\n"
    "      options:{\n"
    "        '直书':{official:truth,text:'照底本录入。'},\n"
    "        '曲笔':{official:{[bad?'穆':G.target[0]]:1},text:'改写得合新君之意。'},\n"
    "        '隐去':{official:{},text:'整条不录。'},\n"
    "        '移祸':{official:{'厉':1},text:'归罪于臣下。'}\n"
    "      }};\n  });\n}",
    "  const makeEntry = (r,i) => {\n"
    "    const rec = r;\n"
    "    const truth = rec ? Object.assign({},rec.scores) : {};\n"
    "    const title = rec ? rec.name : '旧档残阙';\n"
    "  const sc = Object.keys(truth).length ? scoreText(truth) : '无谥分';\n"
    "  const body = rec\n"
    "    ? rec.era+rec.year+' 年，'+rec.name+'，你选择了「'+rec.label+'」。底本记：'+sc+'。'\n"
    "    : '此条底本残阙，只余空页与墨渍，无从稽考。';\n"
    "  return { id:'J'+(i+1), title, truth_text:body, truth_score:truth, expect_action:expect, expect_reason:reason,\n"
    "    recIndex:(rec && rec._selIndex!==undefined) ? rec._selIndex : -1, _w:rec ? recWeight(rec) : -1,\n"
    "    options:{\n"
    "      '直书':{official:truth,text:'照底本录入。'},\n"
    "      '曲笔':{official:{[bad?'穆':G.target[0]]:1},text:'改写得合新君之意。'},\n"
    "      '隐去':{official:{},text:'整条不录。'},\n"
    "      '移祸':{official:{'厉':1},text:'归罪于臣下。'}\n"
    "    }};\n  };\n"
    "  const list = Array.from({length:6},(_,i)=>makeEntry(recs[i],i));\n"
    "  buildFlagEntries(expect,reason).forEach(z=>{\n"
    "    let drop=-1, low=Infinity;\n"
    "    list.forEach((e,i)=>{ if(!e.flag_entry && e._w<low){ low=e._w; drop=i; } });\n"
    "    if(drop>=0){ if(list[drop].recIndex>=0 && S.selected instanceof Set) S.selected.delete(list[drop].recIndex); list[drop]=z; }\n"
    "  });\n"
    "  return list;\n}",
    "普通条目与专条替换")

# ---------------------------------------------------------------- 天命继承接线
rep("    G.nextLegacy={}; G.nextLegacyName='无'; G.nextTarget=pick(TARGETS);",
    "    G.nextLegacy={}; G.nextLegacyName='无'; G.nextTarget=''; G.wasReign=true;",
    "在位中止另起矫弊池")

rep("    G.nextLegacy=le; G.nextLegacyName=(lname.name||'无')+'（'+top[0]+'）'; G.nextTarget=top;",
    "    G.nextLegacy=le; G.nextLegacyName=(lname.name||'无')+'（'+top[0]+'）'; G.nextTarget=top; G.wasReign=false;",
    "正常结局传后世定论")

rep("  G.target=normalizeTarget(G.nextTarget) || pick(TARGETS);",
    "  G.target=chooseNextTarget(G.nextTarget, G.wasReign) || pick(TRULE.pools['承平']);\n"
    "  G.badStreak = isBadTarget(G.target) ? (G.badStreak||0)+1 : 0;",
    "下一朝按继承规则掷天命")

# ---------------------------------------------------------------- 启动与按钮
rep("$('#btn-start').onclick=()=>{ renderStats(); drawCards(); };",
    "$('#btn-start').onclick=()=>{ clearSave(); renderStats(); drawCards(); };\n"
    "$('#btn-resume').onclick=restoreGame;\n"
    "$('#btn-reset').onclick=()=>{ clearSave(); const keep=Object.assign({},G);\n"
    "  G=freshG(); G.history=keep.history||[]; G.chars=keep.chars||{}; G.endings=keep.endings||{};\n"
    "  G.crisis=keep.crisis||{}; G.achieved=keep.achieved||{}; newDynasty(); };",
    "按钮绑定")

rep("loadCodex();\nnewDynasty();",
    "loadCodex();\nloadGame();\nnewDynasty();\nREADY = true;",
    "启动顺序")

# 清理岁末占位：把 renderYearEnd 的函数体末尾多余占位还原
t = t.replace("  renderYearEnd_placeholder: void 0;\n}", "}", 1)
# yearEnd 尾部调用 renderYearEnd()
old_tail = "  factionYearEnd();\n  for(const k of ['treasury','people','army','court','rite']){\n    if(S.stats[k]<=0){ reignEnd(k); return; }\n  }\n"
if old_tail not in t:
    raise SystemExit("未找到岁末尾部")
t = t.replace(old_tail, old_tail + "  renderYearEnd();\n", 1)
print("  ✓ 岁末调用纯渲染")

TPL.write_text(t, encoding="utf-8")
print("主循环模板改造完成，共", n + 1, "处")
