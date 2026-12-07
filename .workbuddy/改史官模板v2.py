# -*- coding: utf-8 -*-
"""把两份原型的史官规则改为调用单一引擎；模板只保留界面渲染。"""
from pathlib import Path

BASE = Path(r"C:\Users\18531\Desktop\朝代\.workbuddy")
MAIN = BASE / "主循环原型模板.html"
SIDE = BASE / "史官书写原型模板.html"


def swap(text, start, end, body, label):
    i = text.index(start)
    j = text.index(end, i)
    print(label, "替换", text[i:j].count("\n"), "行")
    return text[:i] + body + text[j:]


# ---------------------------------------------------------------- 主循环原型
main = MAIN.read_text(encoding="utf-8")
main = main.replace("<script>\nconst CARDS =", "<script>\n/*__SCRIBE_ENGINE__*/\nconst CARDS =", 1)

MAIN_BODY = '''function scribeInit(){
  S.scribe = Scribe.create(SCR, buildScribeEntries(), {});
  renderScribeEntry();
}

const topChars = Scribe.topChars;
const scoreText = Scribe.scoreText;

function renderScribeEntry(){
  const s=S.scribe, e=s.entries[s.idx];
  $('#s-title').textContent = '起居注 '+(s.idx+1)+'/'+s.entries.length+' · '+e.title+(e.flag_entry?'（大事专条）':'');
  $('#s-text').textContent = e.truth_text;
  $('#s-expect').textContent = '新君期望：'+e.expect_action+'　｜　'+(e.expect_reason||SCR.entries[0].expect_reason);
  const box=$('#s-options'); box.innerHTML='';
  Object.keys(SCR.record_options).forEach(k=>{
    const o=SCR.record_options[k];
    const hint='篇幅 +'+o.cost+' · 可信度 '+sign(o.credibility)+' · 家族 '+sign(o.family)+' · 压力 '+sign(o.pressure)+' · 真相 +'+o.truth;
    box.appendChild(optionButton(k,o.desc,hint,()=>sChoose(k),s.used+o.cost>s.quota));
  });
  show('entry');
}

function scribeStep(step){
  const s=S.scribe;
  if(step.kind==='result'){ sFinish(); return; }
  if(step.kind==='checkpoint'){
    const cp=step.cp;
    $('#cp-title').textContent=cp.title; $('#cp-text').textContent=cp.text;
    const box=$('#cp-options'); box.innerHTML='';
    Object.keys(cp.options).forEach(k=>{ const o=cp.options[k];
      box.appendChild(optionButton(k,o.text,resHint(o),()=>sCP(cp,k))); });
    show('cp'); return;
  }
  if(step.kind==='final'){
    $('#fin-title').textContent=SCR.final_choices.title;
    const box=$('#fin-options'); box.innerHTML='';
    Object.keys(SCR.final_choices.options).forEach(k=>{ const o=SCR.final_choices.options[k];
      box.appendChild(optionButton(k,o.text,resHint(o)+(o.folk_bonus?' · 真相 +'+o.folk_bonus:''),()=>sFinal(k))); });
    show('final'); return;
  }
  renderScribeEntry();
}

function sChoose(k){
  const r=Scribe.choose(S.scribe, SCR, k);
  if(r.ok) scribeStep(r.step);
}
function sCP(cp,k){ scribeStep(Scribe.checkpoint(S.scribe, SCR, cp, k)); }
function sFinal(k){ scribeStep(Scribe.final(S.scribe, SCR, k)); }

function sFinish(){
  Scribe.settle(S.scribe, SCR);
  const s=S.scribe, r=Scribe.result(s);
  S.blended=r.blended; S.scribeEnding=r.ending; S.weight=r.weight;
  $('#sr-name').textContent=r.ending.name;
  $('#sr-text').textContent=r.ending.desc;
  const major=(s.entries||[]).filter(e=>e.flag_entry).length;
  $('#sr-note').textContent='礼部原议：'+(S.official?S.official.name:'无谥')
    +'　｜　史馆只改写入选《实录》的 '+s.entries.length+' 条起居注'
    +(major?'，其中 '+major+' 条为本朝大事专条':'')+'。';
  $('#sr-official').textContent=topChars(r.official)+'皇帝'; $('#sr-os').textContent=scoreText(r.official);
  $('#sr-folk').textContent=topChars(r.folk)+'皇帝'; $('#sr-fs').textContent=scoreText(r.folk);
  $('#sr-final').textContent=topChars(r.blended)+'皇帝'; $('#sr-ls').textContent=scoreText(r.blended);
  show('scribe-result');
}

'''
main = swap(main, "function scribeInit(){", "function factionEpilogue(){", MAIN_BODY, "主循环")
MAIN.write_text(main, encoding="utf-8")

# ---------------------------------------------------------------- 独立史官原型
side = SIDE.read_text(encoding="utf-8")
side = side.replace("const DATA = /*__DATA__*/;", "const DATA = /*__DATA__*/;\n/*__SCRIBE_ENGINE__*/", 1)

SIDE_BODY = '''function init(){
  S = Scribe.create(DATA, DATA.entries, DATA.base_scores);
  $('#premise').textContent = DATA.premise;
  $('#intro-text').textContent = '先帝既葬，新君命你主修《实录》。案上六条起居注，每一条都要落笔：照实写、换个说法、整条删去，或把罪推给别人。';
  $('#intro-note').textContent = '篇幅共 '+DATA.quota+' 格，直书、曲笔、移祸各占 2 格，隐去不占。你最多只能完整写下五条。可信度决定后世信谁；家族安危归零，则史祸及身。';
  $('#log').innerHTML = '';
  show('intro'); render();
}

function show(id){
  document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
  $('#s-'+id).classList.add('active');
}

function setRes(key, value, max){
  $('#v-'+key).textContent = Math.round(value);
  $('#b-'+key).style.width = clamp(value/max*100,0,100)+'%';
}

function render(){
  setRes('credibility', S.cred, 100);
  setRes('family', S.family, 100);
  setRes('pressure', S.pressure, 100);
  setRes('truth', S.truth, 16);
  $('#v-quota').textContent = S.used+'/'+S.quota;
  $('#b-quota').style.width = clamp(S.used/S.quota*100,0,100)+'%';
  $('#log').innerHTML = S.log.map(x => '<li>'+x+'</li>').join('');
}

function optionButton(label, desc, hint, onClick, disabled){
  const b = document.createElement('button');
  b.className = 'opt';
  b.innerHTML = '<b>'+label+'</b><span>'+desc+'</span><small>'+hint+'</small>';
  if(disabled){ b.disabled = true; }
  else { b.onclick = onClick; }
  return b;
}

const topChars = Scribe.topChars;
const scoreText = Scribe.scoreText;
const RES_LABEL = {credibility:'可信度', family:'家族', pressure:'压力'};
const resHint = o => Object.keys(RES_LABEL).map(x => RES_LABEL[x]+' '+sign(o[x])).join(' · ');

function renderEntry(){
  const e = S.entries[S.idx];
  $('#entry-title').textContent = '起居注 '+(S.idx+1)+'/'+S.entries.length+' · '+e.title;
  $('#entry-text').textContent = e.truth_text;
  $('#entry-expect').textContent = '新君期望：'+e.expect_action+'　｜　'+e.expect_reason;
  const box = $('#entry-options'); box.innerHTML = '';
  Object.keys(DATA.record_options).forEach(k => {
    const o = DATA.record_options[k];
    const hint = '篇幅 +'+o.cost+' · 可信度 '+sign(o.credibility)+' · 家族 '+sign(o.family)+' · 压力 '+sign(o.pressure)+' · 真相 +'+o.truth;
    box.appendChild(optionButton(k, o.desc, hint, () => chooseRecord(k), S.used+o.cost>S.quota));
  });
  show('entry');
}

function chooseRecord(k){
  const r = Scribe.choose(S, DATA, k);
  if(r.ok){ render(); advance(r.step); }
}

function renderCheckpoint(cp){
  $('#cp-title').textContent = cp.title;
  $('#cp-text').textContent = cp.text;
  const box = $('#cp-options'); box.innerHTML = '';
  Object.keys(cp.options).forEach(k => {
    const o = cp.options[k];
    box.appendChild(optionButton(k, o.text, resHint(o), () => chooseCheckpoint(cp,k)));
  });
  show('cp');
}

function chooseCheckpoint(cp,k){
  render(); advance(Scribe.checkpoint(S, DATA, cp, k));
}

function renderFinal(){
  $('#final-title').textContent = DATA.final_choices.title;
  $('#final-note').textContent = '进呈之后，你的名字将与这部书绑在一起。副本若能留在民间，真相便多一分留存。';
  const box = $('#final-options'); box.innerHTML = '';
  Object.keys(DATA.final_choices.options).forEach(k => {
    const o = DATA.final_choices.options[k];
    box.appendChild(optionButton(k, o.text, resHint(o) + (o.folk_bonus ? ' · 真相 +'+o.folk_bonus : ''), () => chooseFinal(k)));
  });
  show('final');
}

function chooseFinal(k){
  render(); advance(Scribe.final(S, DATA, k));
}

function advance(step){
  if(step.kind==='result'){ showResult(); return; }
  if(step.kind==='checkpoint'){ renderCheckpoint(step.cp); return; }
  if(step.kind==='final'){ renderFinal(); return; }
  renderEntry();
}

function showResult(){
  const r = Scribe.result(S);
  $('#result-name').textContent = r.ending.name;
  $('#result-desc').textContent = r.ending.desc;
  $('#v-official').textContent = topChars(r.official)+'皇帝';
  $('#s-official').textContent = scoreText(r.official);
  $('#v-folk').textContent = topChars(r.folk)+'皇帝';
  $('#s-folk').textContent = scoreText(r.folk);
  $('#v-final').textContent = topChars(r.blended)+'皇帝';
  $('#s-final').textContent = scoreText(r.blended);
  $('#result-rule').textContent = '官修权重 '+Math.round(r.weight*100)+'% · 民间权重 '+Math.round((1-r.weight)*100)+'%　｜　可信度 '+Math.round(r.cred)+' · 家族 '+Math.round(r.family)+' · 压力 '+Math.round(r.pressure)+' · 真相 '+Math.round(r.truth)+' · 隐去 '+r.counts['隐去']+' 条。后世定论将作为下一朝的史鉴遗产。';
  show('result');
}

'''
side = swap(side, "function init(){", "$('#btn-start').onclick", SIDE_BODY, "独立原型")
SIDE.write_text(side, encoding="utf-8")
print("两份模板已改为共享引擎")
