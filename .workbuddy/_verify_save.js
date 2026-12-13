// 存档读档专项：中途落盘 → 新会话读档 → 界面与状态一致 → 能继续走完一局
const fs = require('fs'), vm = require('vm');
const script = fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html', 'utf8')
  .match(/<script>([\s\S]*?)<\/script>/)[1];
const store = {};
const storage = {
  getItem(k){ return Object.prototype.hasOwnProperty.call(store,k) ? store[k] : null; },
  setItem(k,v){ store[k] = String(v); },
  removeItem(k){ delete store[k]; }
};

function boot(){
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
  const ctx={document:doc,localStorage:storage,Math,Object,Array,String,Number,JSON,console};
  vm.createContext(ctx); vm.runInContext(script,ctx);
  const active=()=>Object.values(els).find(e=>e.classList.contains('active')&&e.classList.contains('screen'));
  const get=e=>vm.runInContext(e,ctx);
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
  return {els,doc,ctx,active,get,step};
}

// 零、同一屏内连续抉择也必须立即落盘（玩家中途离开的真实场景）
const c = boot();
c.doc.querySelector('#btn-start').onclick();
for(let i=0;i<2;i++){
  if(c.active().id!=='s-play') throw new Error('即时存档测试前提失效：未停在议政屏');
  const opt = c.els['play-options'].children.find(x=>!x.disabled && x.onclick);
  if(!opt) throw new Error('即时存档测试无可用选项');
  opt.onclick();
}
if(c.active().id!=='s-play') throw new Error('两次抉择后不应换屏');
const mid = { idx:c.get('S.cardIdx'), life:c.get('S.stats.life'), folk:c.get('S.lastFolk') };
const midRaw = store['gaiguan-save-v2'];
if(!midRaw) throw new Error('同屏抉择后未自动落盘');
const midDisk = JSON.parse(midRaw);
if(midDisk.S.cardIdx!==mid.idx || midDisk.S.stats.life!==mid.life)
  throw new Error('同屏存档落后于当前状态');
const d = boot();
if(d.els['btn-resume'].style.display==='none') throw new Error('同屏存档未显示续前朝');
d.doc.querySelector('#btn-resume').onclick();
if(d.get('S.cardIdx')!==mid.idx || d.get('S.stats.life')!==mid.life)
  throw new Error('同屏断点恢复不一致');
console.log('同屏即时存档：第', (mid.idx+1), '事 ｜ 余寿', mid.life, '｜', mid.folk);

// 一、第一会话走到中途
const a = boot();
if(!store['gaiguan-codex-v2'] && a.get('READY')!==true) throw new Error('启动未完成');
a.doc.querySelector('#btn-start').onclick();
for(let i=0;i<23;i++) if(a.step()) throw new Error('过早进入终局');
const shot = { screen:a.active().id, year:a.get('S.year'), era:a.get('S.era'),
  target:a.get('G.target'), life:a.get('S.stats.life'), cards:a.get('S.cards.length'),
  idx:a.get('S.cardIdx'), flags:JSON.parse(a.get('JSON.stringify(S.flags)')) };
const raw = store['gaiguan-save-v2'];
if(!raw) throw new Error('未写入整局存档');
const disk = JSON.parse(raw);
console.log('存档落盘：', disk.info, '｜ 字节', raw.length, '｜ 界面', shot.screen, '｜ 年份', shot.era+shot.year);
if('s-'+disk.S.screen !== shot.screen) throw new Error('存档界面与当前界面不符');

// 二、新会话读档
const b = boot();
if(b.active().id !== 's-intro') throw new Error('新会话未停在开局页');
if(b.els['btn-resume'].style.display === 'none') throw new Error('续前朝按钮未显示');
console.log('开局页提示：', b.els['intro-note'].textContent.slice(-48));
b.doc.querySelector('#btn-resume').onclick();
const after = { screen:b.active().id, year:b.get('S.year'), era:b.get('S.era'),
  target:b.get('G.target'), life:b.get('S.stats.life'), idx:b.get('S.cardIdx') };
console.log('读档恢复：', after.screen, '｜', after.era+after.year, '｜ 余寿', after.life, '｜ 天命', after.target);
if(after.screen!==shot.screen || after.year!==shot.year || after.target!==shot.target || after.era!==shot.era)
  throw new Error('读档状态不一致');
if(b.get('S.selected') instanceof Object && b.get('S.selected instanceof Set')===false && shot.screen==='s-chronicle')
  throw new Error('年表选取集合未还原');

// 三、从断点继续走完一局
let done=false;
for(let i=0;i<400&&!done;i++) done=b.step();
if(!done) throw new Error('读档后无法走完一局');
const h=JSON.parse(b.get('JSON.stringify(G.history[G.history.length-1])'));
console.log('续玩终局：', h.dyn, '｜ 在位', h.years, '年 ｜', h.death, '｜ 后世', h.final||'无谥', '｜ 天命判定', h.fate);
if(b.get('G.history.length')<1) throw new Error('图鉴未记录续玩结果');

// 四、重开本朝：清本局进度但保留图鉴
const historyLen = b.get('G.history.length');
b.doc.querySelector('#btn-reset').onclick();
const resetDisk = JSON.parse(store['gaiguan-save-v2']||'null');
if(resetDisk && resetDisk.S.year!==1) throw new Error('重开后仍留着旧局的存档');
if(b.get('G.dynasty')!==1) throw new Error('重开未回到首朝');
if(!b.get('TRULE.inherit["首朝池"]').includes(b.get('G.target'))) throw new Error('重开的首朝天命不在首朝池中');
if(b.get('G.history.length')!==historyLen) throw new Error('重开误清了历代图鉴');
console.log('重开本朝：回到第 1 朝 ·', b.get('G.target'), '｜ 图鉴保留', historyLen, '朝');
console.log('存档专项验证通过');
