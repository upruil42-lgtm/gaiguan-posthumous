// v2.0 代理试玩：随机打法统计在位中止率、寿数、后世谥字分布、
// 政策回响与大事专条密度，以及连续五朝的天命继承（双字率、恶谥连续率）。
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const els = {};
function El(id){
  const e={id,textContent:'',style:{},children:[],disabled:false,onclick:null,
    classList:{_s:new Set(id&&id.startsWith('s-')?['screen']:[]),add(x){this._s.add(x)},remove(x){this._s.delete(x)},contains(x){return this._s.has(x)}},
    appendChild(c){this.children.push(c)}};
  let h=''; Object.defineProperty(e,'innerHTML',{get(){return h},set(v){h=v;if(v==='')e.children=[];}});
  return e;
}
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result',
 's-ending','s-chronicle','s-endlist','s-codex'].forEach(id=>els[id]=El(id));
const doc={querySelector(q){const id=q.replace('#','');if(!els[id])els[id]=El(id);return els[id]},
  querySelectorAll(q){return q==='.screen'?Object.values(els).filter(e=>e.classList.contains('screen')):[]},
  createElement(){return El('button')}};
const ctx={document:doc,Math,Object,Array,String,Number,JSON,console};
vm.createContext(ctx); vm.runInContext(script,ctx);
if (process.env.LIFE) vm.runInContext('TIME.initial_life=' + (+process.env.LIFE), ctx);
const get = expr => vm.runInContext(expr,ctx);
const active = () => Object.values(els).find(e=>e.classList.contains('active')&&e.classList.contains('screen'));
function click(box){
  const o=els[box].children.filter(c=>!c.disabled&&c.onclick);
  if(!o.length) throw new Error('无可用选项：'+box);
  o[Math.floor(Math.random()*o.length)].onclick();
}
function step(){
  const id=active().id;
  if(id==='s-intro') doc.querySelector('#btn-start').onclick();
  else if(id==='s-play') click('play-options');
  else if(id==='s-yearend') doc.querySelector('#btn-nextyear').onclick();
  else if(id==='s-death') doc.querySelector('#btn-scribe').onclick();
  else if(id==='s-entry') click('s-options');
  else if(id==='s-cp') click('cp-options');
  else if(id==='s-final') click('fin-options');
  else if(id==='s-scribe-result') doc.querySelector('#btn-showending').onclick();
  else if(id==='s-ending') return true;
  else if(id==='s-chronicle') doc.querySelector('#btn-chronicle-back').onclick();
  else throw new Error('unexpected '+id);
  return false;
}
function tally(map,k){ map[k]=(map[k]||0)+1; }
function pct(v,n){ return (v/n*100).toFixed(1)+'%'; }

const N=+(process.env.N||500);
const deaths={}, finals={}, fates={}, kinds={};
let reignAbort=0, years=0, echoSum=0, flagSum=0, aborts5=0, minYear=999, maxYear=0;
for(let g=0;g<N;g++){
  vm.runInContext('G=freshG(); newDynasty();',ctx);
  let done=false;
  for(let s=0;s<400&&!done;s++) done=step();
  if(!done) throw new Error('第 '+g+' 局未收束');
  const h=JSON.parse(get('JSON.stringify(G.history[G.history.length-1])'));
  const echo=Object.values(JSON.parse(get('JSON.stringify(S.echoCount)'))).reduce((a,b)=>a+b,0);
  const flags=JSON.parse(get('JSON.stringify(S.scribe ? S.scribe.entries.filter(e=>e.flag_entry).length : 0)'));
  tally(deaths,h.death); tally(finals,h.final||'无谥'); tally(fates,h.fate); tally(kinds,h.kind);
  echoSum+=echo; flagSum+=flags; years+=h.years; minYear=Math.min(minYear,h.years); maxYear=Math.max(maxYear,h.years);
  if(h.kind==='reign') reignAbort++;
}
console.log('=== 单局手感（随机打法 '+N+' 局）===');
console.log('在位中止率:',pct(reignAbort,N),'｜ 平均在位:',(years/N).toFixed(1),'年 ｜ 最短/最长:',minYear+'/'+maxYear);
console.log('驾崩分布:',Object.entries(deaths).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+pct(v,N)).join('　'));
console.log('后世定论谥字:',Object.entries(finals).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,v])=>k+' '+pct(v,N)).join('　'));
console.log('天命判定:',Object.entries(fates).map(([k,v])=>k+' '+pct(v,N)).join('　'));
console.log('平均政策回响:',(echoSum/N).toFixed(2),'次/局 ｜ 平均大事专条:',(flagSum/N).toFixed(2),'条/局');

// 连续五朝：天命继承
const M=+(process.env.M||100);
const targets={}, badTargets={}, verdicts={};
let twoChar=0, badTotal=0, consecutive=0, maxStreak=0, totalDyn=0;
for(let m=0;m<M;m++){
  vm.runInContext('G=freshG(); newDynasty();',ctx);
  let streak=0;
  for(let d=0;d<5;d++){
    let done=false;
    for(let s=0;s<400&&!done;s++) done=step();
    if(!done) throw new Error('多朝局未收束');
    const t=get('G.target');
    tally(targets,t);
    if(Array.from(t).length>=2) twoChar++;
    const bad=get('isBadTarget(G.target)');
    if(bad) badTotal++;
    streak = bad ? streak+1 : 0;
    maxStreak=Math.max(maxStreak,streak);
    if(streak>=2) consecutive++;
    const h=JSON.parse(get('JSON.stringify(G.history[G.history.length-1])'));
    tally(verdicts,h.fate); totalDyn++;
    doc.querySelector('#btn-next').onclick();
  }
}
console.log('');
console.log('=== 天命继承（'+M+' 轮 × 5 朝 = '+totalDyn+' 朝）===');
console.log('双字天命:',pct(twoChar,totalDyn),'｜ 恶谥天命:',pct(badTotal,totalDyn),'｜ 连续两朝恶谥天命:',pct(consecutive,totalDyn),'｜ 最长连续:',maxStreak);
console.log('天命池样本:',Object.entries(targets).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,v])=>k+' '+pct(v,totalDyn)).join('　'));
console.log('跨朝判定:',Object.entries(verdicts).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+pct(v,totalDyn)).join('　'));
if(consecutive>0) console.log('提示：仍有连续恶谥天命（应为 0，检查 badStreak 更新时机）。');
