const fs = require('fs');
const vm = require('vm');
const path = 'C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html';
const html = fs.readFileSync(path, 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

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
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result','s-ending','s-chronicle','s-endlist','s-codex'].forEach(id => els[id] = El(id));
global.document = {
  querySelector(sel) { const id = sel.replace('#',''); if (!els[id]) els[id] = El(id); return els[id]; },
  querySelectorAll(sel) { return sel === '.screen' ? Object.values(els).filter(e => e.classList.contains('screen')) : []; },
  createElement() { return El('button'); }
};

const ctx = { document: global.document, Math, Object, Array, String, Number, JSON, console };
vm.createContext(ctx);
vm.runInContext(script, ctx);

function active() {
  return Object.values(els).find(e => e.classList.contains('active') && e.classList.contains('screen'));
}
function clickFirst(id) {
  const el = els[id];
  const opts = el.children.filter(c => !c.disabled && c.onclick);
  if (!opts.length) throw new Error('no enabled button in ' + id);
  const b = process.env.POL === 'first' ? opts[0] : opts[Math.floor(Math.random() * opts.length)];
  b.onclick();
}

let steps = 0;
while (steps < 400) {
  steps++;
  const a = active();
  if (!a) throw new Error('no active screen');
  const id = a.id;
  if (id === 's-ending') break;
  if (id === 's-intro') {
    if (process.env.FORCE_REIGN) vm.runInContext('S.stats.treasury=0', ctx);
    ctx.document.querySelector('#btn-start').onclick();
  }
  else if (id === 's-play') clickFirst('play-options');
  else if (id === 's-yearend') ctx.document.querySelector('#btn-nextyear').onclick();
  else if (id === 's-death') ctx.document.querySelector('#btn-scribe').onclick();
  else if (id === 's-entry') clickFirst('s-options');
  else if (id === 's-cp') clickFirst('cp-options');
  else if (id === 's-final') clickFirst('fin-options');
  else if (id === 's-scribe-result') ctx.document.querySelector('#btn-showending').onclick();
  else if (id === 's-chronicle') ctx.document.querySelector('#btn-chronicle-back').onclick();
  else throw new Error('unexpected screen ' + id);
}
vm.runInContext("openChronicle('ending')", ctx);
const chronRows = (els['chronicle-body'].innerHTML.match(/class="row"/g) || []).length;
console.log('年表行数:', chronRows, '| 入选实录标注:', (els['chronicle-body'].innerHTML.match(/入选实录/g) || []).length, '|', els['chronicle-summary'].textContent);
if (chronRows < 1) throw new Error('年表为空');
vm.runInContext("show('ending')", ctx);
console.log('steps:', steps);
console.log('ending screen:', !!active() && active().id);
console.log('end name:', els['end-name'].textContent);
console.log('posthumous:', els['end-post'].textContent);
console.log('scribe:', els['end-scribe'].textContent);
console.log('官修版本:', (els['sr-official']||{}).textContent || '（本朝未入史馆）');
console.log('天命判定:', (els['end-fate']||{}).textContent, '|', (els['end-fate-s']||{}).textContent);
console.log('派系余势:', (els['end-rule']||{}).textContent);
