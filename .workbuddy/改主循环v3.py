# -*- coding: utf-8 -*-
"""在主循环模板中接入：首朝随机 / 再掷、官署按朝替换、四季事件。"""
from pathlib import Path

P = Path('C:/Users/18531/Desktop/朝代/.workbuddy/主循环原型模板.html')
s = P.read_text(encoding='utf-8')


def rep(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit('%s 替换点数量异常: %d' % (label, s.count(old)))
    s = s.replace(old, new, 1)
    print('已改:', label)


# ---------------------------------------------------------------- ① 首朝随机
rep("function freshG(){ return { dynasty:1, target:TRULE.inherit['首朝'], legacy:{}, legacyName:'无',",
    "function freshG(){ return { dynasty:1, target:pick(TRULE.inherit['首朝池'] || TRULE.pools['承平']), legacy:{}, legacyName:'无',",
    '开局从首朝池随机抽取')

rep('<button class="primary" id="btn-start">即位</button>',
    '<button class="primary" id="btn-start">即位</button>\n<button class="plain" id="btn-reroll" style="margin-left:8px">再掷天命</button>',
    '开局加再掷按钮')

rep("$('#btn-start').onclick=()=>{ clearSave(); renderStats(); drawCards(); };",
    "$('#btn-start').onclick=()=>{ clearSave(); renderStats(); drawCards(); };\n"
    "$('#btn-reroll').onclick=()=>{ G.target=pick(TRULE.inherit['首朝池']||TRULE.pools['承平']); "
    "initIntro(); $('#intro-note').textContent += '　｜　已再掷天命。'; };",
    '再掷按钮绑定')

# ---------------------------------------------------------------- ② 官署按朝替换
rep("const pick = a => a[Math.floor(Math.random()*a.length)];",
    """const pick = a => a[Math.floor(Math.random()*a.length)];
const SEASONS = ['春','夏','秋','冬'];
let _loc = { key:'', re:null, map:null };
function localize(s){
  if(typeof s !== 'string' || !s) return s;
  const d = DYN.dynasties[(G.dynasty-1) % DYN.dynasties.length];
  const m = (d && d.offices) || {};
  const keys = Object.keys(m);
  if(!keys.length) return s;
  const cacheKey = G.dynasty + '|' + keys.join(',');
  if(_loc.key !== cacheKey){
    const sorted = keys.slice().sort((a,b)=>b.length-a.length);
    const esc = k => k.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
    _loc = { key:cacheKey, map:m, re:new RegExp(sorted.map(esc).join('|'),'g') };
  }
  return s.replace(_loc.re, k => _loc.map[k] || k);
}""",
    '加入按朝代官署替换函数')

rep("  $('#play-text').textContent = c.text;\n  $('#play-note').textContent = c.context || '';",
    "  $('#play-text').textContent = localize(c.text);\n  $('#play-note').textContent = localize(c.context || '');",
    '事件正文按朝替换')

rep("    .concat(flagNames.map(f => f+' ×'+S.flags[f]));",
    "    .concat(flagNames.map(f => localize(f)+' ×'+S.flags[f]));",
    '标记名称按朝替换')

rep("  return hits.length ? '后效（'+hits.map(r=>r.delay+' 年后 · '+r.preview).join('；')+'）' : '';",
    "  return hits.length ? localize('后效（'+hits.map(r=>r.delay+' 年后 · '+r.preview).join('；')+'）') : '';",
    '后效预告按朝替换')

rep("    box.appendChild(optionButton(o.label, ss+'　'+pp+(ff?'　'+ff:'')+(fg?'　'+fg:''), echoPreview(o), () => chooseOption(i)));",
    "    box.appendChild(optionButton(localize(o.label), ss+'　'+pp+(ff?'　'+ff:'')+(fg?'　'+fg:''), echoPreview(o), () => chooseOption(i)));",
    '选项文案按朝替换')

rep("                chain:!!c.chain, text:S.era+S.year+' · '+c.name+'：'+o.label+' → 谥分 '+eff };",
    "                chain:!!c.chain, text:S.era+S.year+' · '+localize(c.name)+'：'+localize(o.label)+' → 谥分 '+eff };",
    '起居注记录按朝替换')

rep("      chain:false, echo:true, text:S.era+S.year+' · '+r.title+'：'+r.text };",
    "      chain:false, echo:true, text:S.era+S.year+' · '+localize(r.title)+'：'+localize(r.text) };",
    '政策回响记录按朝替换')

# ---------------------------------------------------------------- ③ 四季四事
rep("""function drawCards(){
  const used=new Set(), out=[];
  const chain=CARDS.cards.filter(c=>c.chain && eligible(c));
  if(chain.length && out.length<S.drawCount){
    const c=weightedPick(chain);
    out.push(c); used.add(c.id); S.chainUsed[c.id]=true;
  }
  const poolA=CARDS.cards.filter(c=>!c.chain && c.stage==='any' && eligible(c));
  const poolB=CARDS.cards.filter(c=>!c.chain && c.stage===stageKey() && eligible(c));
  const a=weightedPick(poolA.filter(c=>!used.has(c.id)));
  if(a && out.length<S.drawCount){ out.push(a); used.add(a.id); }
  if(out.length<S.drawCount){
    const b=weightedPick((poolB.length?poolB:poolA).filter(c=>!used.has(c.id)));
    if(b){ out.push(b); used.add(b.id); }
  }
  while(out.length<S.drawCount){
    const rest=CARDS.cards.filter(c=>eligible(c)&&!used.has(c.id));
    if(!rest.length) break;
    const c=weightedPick(rest); out.push(c); used.add(c.id);
    if(c.chain) S.chainUsed[c.id]=true;
  }
  if(!out.length) out.push(CARDS.cards[0]);
  S.cards=out; S.cardIdx=0;
  renderPlay();
}""",
    """function drawCards(){
  const used=new Set(), out=[];
  const bigN=Math.min(S.drawCount,4);
  const chain=CARDS.cards.filter(c=>c.chain && eligible(c));
  if(chain.length && out.length<bigN){
    const c=weightedPick(chain);
    out.push(c); used.add(c.id); S.chainUsed[c.id]=true;
  }
  const poolA=CARDS.cards.filter(c=>!c.chain && c.stage==='any' && eligible(c));
  const poolB=CARDS.cards.filter(c=>!c.chain && c.stage===stageKey() && eligible(c));
  const a=weightedPick(poolA.filter(c=>!used.has(c.id)));
  if(a && out.length<bigN){ out.push(a); used.add(a.id); }
  if(out.length<bigN){
    const b=weightedPick((poolB.length?poolB:poolA).filter(c=>!used.has(c.id)));
    if(b){ out.push(b); used.add(b.id); }
  }
  while(out.length<bigN){
    const rest=CARDS.cards.filter(c=>eligible(c)&&!used.has(c.id));
    if(!rest.length) break;
    const c=weightedPick(rest); out.push(c); used.add(c.id);
    if(c.chain) S.chainUsed[c.id]=true;
  }
  if(!out.length) out.push(CARDS.cards[0]);
  // 一年四事：大事散入春夏秋冬，其余位置补季事（只小幅增减六维，不写谥分）
  const slots=new Set();
  while(slots.size<bigN){ slots.add(Math.floor(Math.random()*4)); }
  const seasonPool=(CARDS.seasonal||[]).slice();
  const final=[]; let bi=0;
  for(let i=0;i<4;i++){
    if(slots.has(i) && bi<out.length){ final.push(out[bi++]); }
    else if(seasonPool.length){ final.push(seasonPool.splice(Math.floor(Math.random()*seasonPool.length),1)[0]); }
    else if(bi<out.length){ final.push(out[bi++]); }
  }
  final.forEach((c,i)=>{ c._season=SEASONS[i]; });
  S.cards=final; S.cardIdx=0;
  renderPlay();
}""",
    '一年四事编排')

rep("  $('#play-title').textContent = S.era+' '+S.year+' 年 · 第 '+(S.cardIdx+1)+'/'+S.cards.length+' 事';",
    "  $('#play-title').textContent = S.era+' '+S.year+' 年 · '+(S.cards[S.cardIdx]._season||'')+' · 第 '+(S.cardIdx+1)+'/'+S.cards.length+' 事';",
    '事件标题显示季节')

P.write_text(s, encoding='utf-8')
print('主循环模板改造完成')
