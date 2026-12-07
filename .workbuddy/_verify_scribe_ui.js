// 独立史官小游戏 UI 回归：引擎注入后，三种笔法都能走完六条起居注并出三重版本
const fs = require('fs'), vm = require('vm');
const base = 'C:/Users/18531/Desktop/朝代/';
const script = fs.readFileSync(base + '史官书写-可玩原型.html', 'utf8')
  .match(/<script>([\s\S]*?)<\/script>/)[1];
const main = fs.readFileSync(base + '盖棺-主循环原型.html', 'utf8');
const engine = fs.readFileSync(base + '.workbuddy/史官引擎.js', 'utf8');
const norm = s => s.replace(/\r\n/g, '\n');
const head = norm(engine).slice(0, 120);
if (!norm(main).includes(head) || !norm(script).includes(head))
  throw new Error('两份原型没有注入同一份史官引擎');

function boot() {
  const els = {};
  function El(id) {
    const e = { id, textContent:'', style:{}, children:[], disabled:false, onclick:null,
      classList:{_s:new Set(id&&id.startsWith('s-')?['screen']:[]),add(x){this._s.add(x)},remove(x){this._s.delete(x)},contains(x){return this._s.has(x)}},
      appendChild(c){this.children.push(c)} };
    let h=''; Object.defineProperty(e,'innerHTML',{get(){return h},set(v){h=v;if(v==='')e.children=[];}});
    return e;
  }
  ['s-intro','s-entry','s-cp','s-final','s-result'].forEach(id=>els[id]=El(id));
  const doc={querySelector(q){const id=q.replace('#','');if(!els[id])els[id]=El(id);return els[id]},
    querySelectorAll(q){return q==='.screen'?Object.values(els).filter(e=>e.classList.contains('screen')):[]},
    createElement(){return El('button')}};
  const ctx={document:doc,Math,Object,Array,String,Number,JSON,console};
  vm.createContext(ctx); vm.runInContext(script,ctx);
  return { els, doc, ctx, active:()=>Object.values(els).find(e=>e.classList.contains('active')&&e.classList.contains('screen')),
           get:e=>vm.runInContext(e,ctx) };
}

function play(policy) {
  const b = boot();
  if (b.active().id !== 's-intro') throw new Error('未停在开局页');
  if (b.get('typeof Scribe') !== 'object') throw new Error('共享引擎未注入');
  b.doc.querySelector('#btn-start').onclick();
  for (let i=0;i<60;i++) {
    const id=b.active().id;
    if (id==='s-result') break;
    let box = null;
    if (id==='s-entry') box='entry-options';
    else if (id==='s-cp') box='cp-options';
    else if (id==='s-final') box='final-options';
    else throw new Error('unexpected '+id);
    const opts=b.els[box].children.filter(c=>!c.disabled&&c.onclick);
    if(!opts.length) throw new Error('无可用选项：'+box);
    let k=opts[Math.floor(Math.random()*opts.length)];
    if (policy && id==='s-entry') {
      const want = opts.find(c=>c.innerHTML.includes('<b>'+policy+'</b>'));
      if (want) k=want;
    }
    k.onclick();
  }
  if (b.active().id!=='s-result') throw new Error('未到达结果屏');
  const e=b.els;
  if (!e['result-name'].textContent || !e['v-official'].textContent || !e['v-folk'].textContent || !e['v-final'].textContent)
    throw new Error('三重版本有空项');
  return { ending:e['result-name'].textContent, official:e['v-official'].textContent,
           folk:e['v-folk'].textContent, final:e['v-final'].textContent,
           rule:e['result-rule'].textContent, cred:b.get('S.cred'), truth:b.get('S.truth') };
}

for (const pol of [null,'直书','曲笔','隐去']) {
  const r=play(pol);
  console.log((pol||'随机')+'：',r.ending,'｜官修',r.official,'｜民间',r.folk,'｜后世',r.final,
              '｜可信度',Math.round(r.cred),'｜真相',Math.round(r.truth));
}
console.log('独立史官原型 UI 回归通过');
