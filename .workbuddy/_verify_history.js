/* 历史称谓与四季事件专项验证 */
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const els = {};
function El(id) {
  const e = { id, textContent: '', style: {}, children: [], disabled: false, onclick: null,
    classList: { _s: new Set(id && id.startsWith('s-') ? ['screen'] : []),
      add(x){this._s.add(x)}, remove(x){this._s.delete(x)}, contains(x){return this._s.has(x)} },
    appendChild(c){this.children.push(c)} };
  let h = ''; Object.defineProperty(e, 'innerHTML', { get(){return h}, set(v){h=v; if(v==='')e.children=[];} });
  return e;
}
global.document = {
  querySelector(sel){ const id=sel.replace('#',''); if(!els[id]) els[id]=El(id); return els[id]; },
  querySelectorAll(sel){ return sel==='.screen' ? Object.values(els).filter(e=>e.classList.contains('screen')) : []; },
  createElement(){ return El('button'); }
};
const ctx = { document: global.document, Math, Object, Array, String, Number, JSON, console };
vm.createContext(ctx); vm.runInContext(script, ctx);
const get = e => vm.runInContext(e, ctx);
const must = (ok, msg) => { if(!ok) throw new Error(msg); };

// 一、首朝随机
const pool = get('TRULE.inherit["首朝池"]');
const draws = new Set(Array.from({length:40}, () => get('freshG().target')));
must(draws.size >= 4, '开局天命没有随机化，40 次只抽到 ' + draws.size + ' 种');
must([...draws].every(t => pool.includes(t)), '首朝天命出现池外谥号');
console.log('[1] 开局随机：40 次抽到', draws.size, '种，均在', pool.length, '项首朝池中');

// 二、按朝代替换官署
const cases = [
  [1, '户部', '大司农'], [1, '太常寺', '太常'], [1, '起居郎', '女史'],
  [1, '枢密院', '太尉府'], [1, '市舶司', '少府'], [1, '节度使', '藩王'],
  [2, '市舶司', '市舶使'], [3, '户部', '户部'], [4, '御史台', '都察院'],
  [5, '户部', '民部'], [5, '中书', '内史']
];
for (const [dyn, from, to] of cases) {
  vm.runInContext('G.dynasty=' + dyn + ';', ctx);
  const got = get('localize(' + JSON.stringify(from) + ')');
  must(got === to, '第 ' + dyn + ' 朝「' + from + '」应作「' + to + '」，实得「' + got + '」');
}
console.log('[2] 官署按朝替换：', cases.length, '项断言通过');

// 三、跑一局汉，逐条检查事件文本无后世机构
vm.runInContext('G=freshG(); newDynasty();', ctx);
const ban = /太常寺|起居郎|户部|工部|御史台|中书门下|中书省|枢密院|市舶司|科举|贡士|节度使|藩镇|实录|寒门/;
const titles = [], bad = [];
let steps = 0;
const active = () => Object.values(els).find(e => e.classList.contains('active') && e.classList.contains('screen'));
while (steps++ < 500) {
  const a = active(); if(!a) throw new Error('无当前界面');
  if (a.id === 's-ending') break;
  if (a.id === 's-play') {
    const t = els['play-title'].textContent, txt = els['play-text'].textContent;
    if (titles.length < 4) titles.push(t);
    if (ban.test(txt)) bad.push(txt.slice(0, 60));
    const opts = els['play-options'].children.filter(c => c.onclick && !c.disabled);
    if (opts.some(o => ban.test(o.textContent))) bad.push('选项：'+opts[0].textContent.slice(0,60));
    opts[Math.floor(Math.random()*opts.length)].onclick();
  }
  else if (a.id === 's-intro') document.querySelector('#btn-start').onclick();
  else if (a.id === 's-yearend') document.querySelector('#btn-nextyear').onclick();
  else if (a.id === 's-death') document.querySelector('#btn-scribe').onclick();
  else if (a.id === 's-entry') { const o=els['s-options'].children.filter(c=>c.onclick&&!c.disabled); o[Math.floor(Math.random()*o.length)].onclick(); }
  else if (a.id === 's-cp') { const o=els['cp-options'].children.filter(c=>c.onclick); o[Math.floor(Math.random()*o.length)].onclick(); }
  else if (a.id === 's-final') { const o=els['fin-options'].children.filter(c=>c.onclick); o[Math.floor(Math.random()*o.length)].onclick(); }
  else if (a.id === 's-scribe-result') document.querySelector('#btn-showending').onclick();
  else throw new Error('意外界面 ' + a.id);
}
must(!bad.length, '首朝出现后世机构：' + bad.slice(0,3).join(' / '));
console.log('[3] 首朝全文无后世机构：通过（共', steps, '步）');

// 四、四季
const seasons = ['春','夏','秋','冬'];
must(titles.length === 4, '首年不是四件事，实得 ' + titles.length);
titles.forEach((t,i) => must(t.includes(seasons[i]), '第 '+(i+1)+' 事标题缺季节：'+t));
console.log('[4] 首年四事：', titles.map(t=>t.replace(/^.*?年 · /,'')).join(' → '));

console.log('历史称谓与四季专项验证通过');
