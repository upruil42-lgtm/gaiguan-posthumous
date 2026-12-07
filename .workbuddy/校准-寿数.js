// 寿数参数扫描：比较不同初始寿数下的在位长度、终点来源与结局分布
const fs = require('fs');
const vm = require('vm');
const path = 'C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html';
const base = fs.readFileSync(path, 'utf8');
const N = +(process.env.N || 300);
const CANDIDATES = (process.env.LIVES || '20,24,26,30,34').split(',').map(Number);

function El(id) {
  const e = {
    id, textContent: '', style: {}, children: [], disabled: false, onclick: null,
    classList: {
      _s: new Set(id && id.startsWith('s-') ? ['screen'] : []),
      add(x) { this._s.add(x); }, remove(x) { this._s.delete(x); }, contains(x) { return this._s.has(x); }
    },
    appendChild(c) { this.children.push(c); }
  };
  let h = '';
  Object.defineProperty(e, 'innerHTML', { get(){ return h; }, set(v){ h = v; if (v === '') e.children = []; } });
  return e;
}
function build(html) {
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const els = {};
  ['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final',
   's-scribe-result','s-ending','s-chronicle','s-endlist','s-codex'].forEach(id => els[id] = El(id));
  const doc = {
    querySelector(q) { const id = q.replace('#',''); if (!els[id]) els[id] = El(id); return els[id]; },
    querySelectorAll(q) { return q === '.screen' ? Object.values(els).filter(e => e.classList.contains('screen')) : []; },
    createElement() { return El('button'); }
  };
  const ctx = { document: doc, Math, Object, Array, String, Number, JSON, console };
  vm.createContext(ctx);
  vm.runInContext(script, ctx);
  const active = () => Object.values(els).find(e => e.classList.contains('active') && e.classList.contains('screen'));
  return { ctx, els, doc, active };
}
function simulate(html) {
  const { ctx, els, doc, active } = build(html);
  let years = 0, reign = 0, lifeEnd = 0, capEnd = 0, scribe = {};
  const deaths = {};
  for (let g = 0; g < N; g++) {
    vm.runInContext("G={dynasty:1,target:'孝武',legacy:{},legacyName:'无',history:[],chars:{},endings:{},crisis:{},achieved:{}}; newDynasty();", ctx);
    for (let st = 0; st < 600; st++) {
      const id = active().id;
      if (id === 's-ending') break;
      const click = box => {
        const o = els[box].children.filter(c => !c.disabled && c.onclick);
        if (!o.length) throw new Error('无可用选项：' + box);
        o[Math.floor(Math.random()*o.length)].onclick();
      };
      if (id === 's-intro') doc.querySelector('#btn-start').onclick();
      else if (id === 's-yearend') doc.querySelector('#btn-nextyear').onclick();
      else if (id === 's-death') doc.querySelector('#btn-scribe').onclick();
      else if (id === 's-scribe-result') doc.querySelector('#btn-showending').onclick();
      else if (id === 's-chronicle') doc.querySelector('#btn-chronicle-back').onclick();
      else if (id === 's-play') click('play-options');
      else if (id === 's-entry') click('s-options');
      else if (id === 's-cp') click('cp-options');
      else if (id === 's-final') click('fin-options');
      else throw new Error('unexpected screen ' + id);
    }
    const S = vm.runInContext('S', ctx);
    years += S.year;
    if (S.death.kind === 'reign') reign++;
    else {
      const logs = vm.runInContext('JSON.stringify(S.log)', ctx);
      if (logs.indexOf('寿数已尽') >= 0) lifeEnd++;
      if (logs.indexOf('在位逾') >= 0) capEnd++;
    }
    deaths[S.death.name] = (deaths[S.death.name] || 0) + 1;
    const sn = els['end-scribe'].textContent || '未入史馆';
    scribe[sn] = (scribe[sn] || 0) + 1;
  }
  return { years: years/N, reign, lifeEnd, capEnd, scribe, deaths };
}
console.log('每档 ' + N + ' 局随机对局（其余规则不变）');
for (const life of CANDIDATES) {
  const html = base.replace(/("initial_life"\s*:\s*)\d+/, '$1' + life);
  const r = simulate(html);
  const top = Object.entries(r.deaths).sort((a,b)=>b[1]-a[1]).slice(0,4)
    .map(([k,v])=>k+' '+(v/N*100).toFixed(0)+'%').join(' / ');
  console.log('初寿 ' + life
    + ' ｜ 平均在位 ' + r.years.toFixed(1) + ' 年'
    + ' ｜ 在位中止 ' + (r.reign/N*100).toFixed(1) + '%'
    + ' ｜ 寿数归零 ' + (r.lifeEnd/N*100).toFixed(1) + '%'
    + ' ｜ 回合兜底 ' + (r.capEnd/N*100).toFixed(1) + '%'
    + ' ｜ 常见结局 ' + top);
  console.log('    史官余波：' + Object.entries(r.scribe).sort((a,b)=>b[1]-a[1])
    .map(([k,v])=>k+' '+(v/N*100).toFixed(0)+'%').join(' / '));
}
