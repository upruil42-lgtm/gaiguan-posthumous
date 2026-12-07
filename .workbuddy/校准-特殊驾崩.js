// 特殊驾崩校准：统计随机打法的分布，并验证每种危局都能被玩家主动走到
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
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result','s-ending','s-chronicle','s-endlist'].forEach(id => els[id] = El(id));
const doc = {
  querySelector(q) { const id = q.replace('#',''); if (!els[id]) els[id] = El(id); return els[id]; },
  querySelectorAll(q) { return q === '.screen' ? Object.values(els).filter(e => e.classList.contains('screen')) : []; },
  createElement() { return El('button'); }
};
const ctx = { document: doc, Math, Object, Array, String, Number, JSON, console };
vm.createContext(ctx);
vm.runInContext(script, ctx);
const END = JSON.parse(vm.runInContext('JSON.stringify(END)', ctx));
const CARDS = JSON.parse(vm.runInContext('JSON.stringify(CARDS)', ctx));
const STAT_CN = CARDS.stats;

const active = () => Object.values(els).find(e => e.classList.contains('active') && e.classList.contains('screen'));
const N = +(process.env.N || 2000);
const PN = +(process.env.PN || 300);
const MODE = process.env.MODE || 'random';
const TARGET = process.env.TARGET || '孝武';

const GUIDE = {
  S1: ['丹药', '求仙', '丹毒'], S2: ['藩镇', '藩镇坐大'], S3: ['北伐', '北伐败'],
  S4: ['继承危机', '继承不稳', '诸王争立'], S5: ['大工程', '叛乱', '宫变']
};
const OWN_LOCK = { S1: '丹毒', S2: '藩镇坐大', S3: '北伐败', S4: '诸王争立', S5: '宫变' };
const ALL_LOCKS = Object.values(OWN_LOCK);
function buildSpec(id) {
  const e = END.special_deaths.find(x => x.id === id);
  const flags = new Set(GUIDE[id] || []), statDown = new Set();
  let dan = false, noHeir = false;
  (e.conds || []).forEach(b => b.forEach(c => {
    if (c.type === 'flag') flags.add(c.key);
    if (c.type === 'flag_any') (c.keys || []).forEach(k => flags.add(k));
    if (c.type === 'stat' && c.max !== undefined) statDown.add(c.key);
    if (c.type === 'dan') dan = true;
    if (c.type === 'noHeir') noHeir = true;
  }));
  return { flags: [...flags], statDown: [...statDown], dan, noHeir, ownLock: OWN_LOCK[id] };
}
function optionScore(html, spec, guard) {
  if (!spec) return Math.random();
  let s = Math.random() * 0.8;
  spec.flags.forEach(f => { if (html.indexOf('标记 ' + f) >= 0) s += 4; });
  ALL_LOCKS.forEach(f => { if (f !== spec.ownLock && html.indexOf('标记 ' + f) >= 0) s -= 8; });
  spec.statDown.forEach(k => { if (html.indexOf(STAT_CN[k] + '-') >= 0) s += 2; });
  if (spec.dan && html.indexOf('服丹') >= 0) s += 5;
  if (spec.noHeir && html.indexOf('暂不立储') >= 0) s += 5;
  // 逼近触底时收手：模拟真人不会把六维压到 0 再谈结局
  Object.keys(STAT_CN).forEach(k => {
    if (k !== 'life' && guard[k] < 22 && html.indexOf(STAT_CN[k] + '-') >= 0) s -= 6;
  });
  return s;
}
function pickOption(box, spec, guard) {
  const opts = els[box].children.filter(c => !c.disabled && c.onclick);
  if (!opts.length) throw new Error('无可用选项：' + box);
  if (!spec) return opts[Math.floor(Math.random() * opts.length)].onclick();
  let best = null, bestScore = -Infinity;
  opts.forEach(o => { const s = optionScore(o.innerHTML, spec, guard); if (s > bestScore) { bestScore = s; best = o; } });
  best.onclick();
}

// 与游戏内 condState 等价的条件求值，用于统计「条件被满足的局数」
function condMet(c, S) {
  if (c.type === 'flag') return (S.flags[c.key] || 0) >= (c.min || 1);
  if (c.type === 'flag_any') return Math.max.apply(null, (c.keys || []).map(k => S.flags[k] || 0)) >= (c.min || 1);
  if (c.type === 'stat') return c.max !== undefined ? S.stats[c.key] <= c.max : S.stats[c.key] >= (c.min || 0);
  if (c.type === 'dan') return S.dan >= c.dan;
  if (c.type === 'noHeir') return !S.log.some(x => x.indexOf('立太子') >= 0);
  return false;
}

function runBatch(mode, n) {
  const spec = mode.indexOf('pursue:') === 0 ? buildSpec(mode.slice(7)) : null;
  const deaths = {}, reign = {}, conds = {}, locks = {};
  let normal = 0, years = 0, lockedGames = 0;
  END.special_deaths.forEach(e => { conds[e.id] = 0; });
  for (let g = 0; g < n; g++) {
    vm.runInContext("G={dynasty:1,target:'" + TARGET + "',legacy:{},legacyName:'无'}; newDynasty();", ctx);
    for (let st = 0; st < 500; st++) {
      const a = active();
      if (!a) throw new Error('无活动界面');
      const id = a.id;
      if (id === 's-ending') break;
      if (id === 's-intro') doc.querySelector('#btn-start').onclick();
      else if (id === 's-yearend') doc.querySelector('#btn-nextyear').onclick();
      else if (id === 's-death') doc.querySelector('#btn-scribe').onclick();
      else if (id === 's-scribe-result') doc.querySelector('#btn-showending').onclick();
      else if (id === 's-chronicle') doc.querySelector('#btn-chronicle-back').onclick();
      else {
        const box = id === 's-play' ? 'play-options' : id === 's-entry' ? 's-options' : id === 's-cp' ? 'cp-options' : 'fin-options';
        // 锁定危局后改稳健打法：真人玩家也不会在必胜局面里继续压空六维
        const curLock = vm.runInContext('S.lock', ctx);
        const guard = JSON.parse(vm.runInContext('JSON.stringify(S.stats)', ctx));
        pickOption(box, curLock ? null : spec, guard);
      }
    }
    const S = JSON.parse(vm.runInContext('JSON.stringify(S)', ctx));
    years += S.year;
    if (S.lock) { lockedGames++; locks[S.lock] = (locks[S.lock] || 0) + 1; }
    END.special_deaths.forEach(e => {
      if ((e.conds || []).some(b => b.every(c => condMet(c, S)))) conds[e.id]++;
    });
    if (S.death.kind === 'reign') { reign[S.death.name] = (reign[S.death.name] || 0) + 1; continue; }
    normal++;
    deaths[S.death.name] = (deaths[S.death.name] || 0) + 1;
  }
  return { deaths, reign, conds, locks, normal, years, lockedGames };
}

function show(title, r, n) {
  console.log('\n== ' + title + '（' + n + ' 局）==');
  console.log('平均在位 ' + (r.years / n).toFixed(1) + ' 年；在位中止 ' + (n - r.normal) + ' 局；获得败局锁定 ' + r.lockedGames + ' 局 ' + JSON.stringify(r.locks));
  const order = Object.entries(r.deaths).sort((a, b) => b[1] - a[1]);
  console.log('特殊驾崩：' + order.map(([k, v]) => k + ' ' + (v / r.normal * 100).toFixed(1) + '%').join('　'));
  const missing = END.special_deaths.filter(e => e.id !== 'S6' && !r.deaths[e.name]).map(e => e.name);
  console.log('未触发：' + (missing.length ? missing.join('、') : '无'));
}

if (MODE === 'random') {
  const r = runBatch('random', N);
  show('随机打法', r, N);
  console.log('\n各危局条件在驾崩时被满足的局数：' + JSON.stringify(r.conds));
  console.log('在位中止分布：' + JSON.stringify(r.reign));
} else if (MODE === 'all') {
  ['S1', 'S2', 'S3', 'S4', 'S5'].forEach(id => {
    const name = END.special_deaths.find(e => e.id === id).name;
    const r = runBatch('pursue:' + id, PN);
    show('主动追「' + name + '」', r, PN);
    console.log('  目标结局达成率：' + ((r.deaths[name] || 0) / PN * 100).toFixed(1) + '%');
  });
} else {
  const r = runBatch(MODE, N);
  show(MODE, r, N);
}
