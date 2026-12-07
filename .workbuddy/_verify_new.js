// 专项验证：寿数、跨朝天命、朝代轮换与改元、图鉴与帝王对照
const fs = require('fs');
const vm = require('vm');
const path = 'C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html';
const script = fs.readFileSync(path, 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];

const els = {};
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
const get = expr => vm.runInContext(expr, ctx);

function click(box) {
  const o = els[box].children.filter(c => !c.disabled && c.onclick);
  if (!o.length) throw new Error('无可用选项：' + box);
  o[Math.floor(Math.random()*o.length)].onclick();
}

console.log('初始余寿：', get('S.stats.life'), '｜ 上限：', get('TIME.max_year'));
console.log('首朝：', get('currentDynasty().label'), '｜ 天命：', get('G.target'), '｜ 元年号：', get('S.era'));

const seen = [];
let eraChanges = 0, lastEra = get('S.era');
for (let st = 0; st < 3000 && seen.length < 5; st++) {
  const id = active().id;
  if (id === 's-intro') doc.querySelector('#btn-start').onclick();
  else if (id === 's-yearend') doc.querySelector('#btn-nextyear').onclick();
  else if (id === 's-death') doc.querySelector('#btn-scribe').onclick();
  else if (id === 's-scribe-result') doc.querySelector('#btn-showending').onclick();
  else if (id === 's-chronicle') doc.querySelector('#btn-chronicle-back').onclick();
  else if (id === 's-play') click('play-options');
  else if (id === 's-entry') click('s-options');
  else if (id === 's-cp') click('cp-options');
  else if (id === 's-final') click('fin-options');
  else if (id === 's-ending') {
    const h = JSON.parse(get('JSON.stringify(G.history[G.history.length-1])'));
    seen.push(h);
    console.log('第 ' + h.dynasty + ' 朝：' + h.dyn + ' ｜ 天命 ' + h.target
      + ' ｜ 官修 ' + (h.official || '无') + ' ｜ 后世 ' + (h.final || '无')
      + ' ｜ 在位 ' + h.years + ' 年 ｜ ' + h.death + ' ｜ 余寿 ' + get('S.stats.life'));
    console.log('   千载同谥：', (els['end-same'].textContent || els['end-same'].innerHTML).replace(/<[^>]+>/g,'').slice(0, 100));
    if (seen.length < 5) doc.querySelector('#btn-next').onclick();
  }
  else throw new Error('unexpected screen ' + id);
  const nowEra = get('S.era');
  if (nowEra !== lastEra) { eraChanges++; lastEra = nowEra; }
}

const twoChar = seen.filter(h => Array.from(h.target).length >= 2).length;
console.log('五朝中双字天命：', twoChar, '｜ 天命样本：', seen.map(h=>h.target).join(' / '));
console.log('朝代轮换：', seen.map(h=>h.dyn.split(' · ')[0]).join(' → '));
console.log('年号改元次数：', eraChanges);
console.log('图鉴记录数：', get('G.history.length'), '｜ 解锁谥字：', get('Object.keys(G.chars).length'),
  '｜ 危局：', get('Object.keys(G.crisis).length'), '｜ 成就：', get('Object.keys(G.achieved).join("、")'));

doc.querySelector('#btn-codex').onclick();
const body = els['codex-body'].innerHTML;
console.log('图鉴屏：', active().id, '｜ 系谱行：', (body.match(/class="row"/g)||[]).length,
  '｜ 谥字格：', (body.match(/class="gchar/g)||[]).length,
  '｜ 成就条：', (body.match(/class="ach /g)||[]).length,
  '｜ 摘要：', els['codex-summary'].textContent.slice(0,80));
if (active().id !== 's-codex') throw new Error('图鉴屏未打开');
if (seen.length < 5) throw new Error('未跑满五朝');
if (!body.includes('历代帝王对照')) throw new Error('图鉴缺少帝王对照段');
console.log('专项验证通过');
