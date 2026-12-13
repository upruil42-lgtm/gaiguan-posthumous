/* v2.1 反馈系统专项：谥号天平、坊间口碑、季事派系后果 */
const fs = require('fs'), vm = require('vm');
const BASE = 'C:/Users/18531/Desktop/朝代/';
const html = fs.readFileSync(BASE + 'site/game.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

const els = {};
function El(id) {
  const e = { id, textContent: '', style: {}, children: [], disabled: false, onclick: null,
    classList: { _s: new Set(id && id.startsWith('s-') ? ['screen'] : []),
      add(x) { this._s.add(x); }, remove(x) { this._s.delete(x); }, contains(x) { return this._s.has(x); } },
    appendChild(c) { this.children.push(c); c.parent = this; } };
  let h = '';
  Object.defineProperty(e, 'innerHTML', { get() { return h; }, set(v) { h = v; if (v === '') e.children = []; } });
  return e;
}
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result','s-ending','s-chronicle','s-endlist','s-codex',
 'bl-name','bl-fit','bl-rows','bl-foot','balance-box','play-folk','play-options','play-title'].forEach(id => els[id] = El(id));

const store = {};
const doc = {
  querySelector(q) { const id = q.replace('#', ''); if (!els[id]) els[id] = El(id); return els[id]; },
  querySelectorAll(q) { return q === '.screen' ? Object.values(els).filter(e => e.classList.contains('screen')) : []; },
  createElement() { return El('button'); }
};
const ctx = { document: doc, Math, Object, Array, String, Number, JSON, console,
  localStorage: { getItem: k => store[k] || null, setItem: (k,v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } },
  location: { search: '' }, navigator: {}, setTimeout: () => {}, clearTimeout: () => {} };
vm.createContext(ctx);
vm.runInContext(script, ctx);
const get = e => vm.runInContext(e, ctx);

let checks = 0;
function must(ok, msg) { checks++; if (!ok) throw new Error(msg); }

// 1. 开局后天平初始化
vm.runInContext('G = freshG(); newDynasty();', ctx);
get("show('play')");
must(els['bl-name'].textContent === '尚无定论', '开局天平应显示尚无定论，实为 ' + els['bl-name'].textContent);
must(els['bl-fit'].textContent.includes('天命'), '天平应显示天命契合度');
const foot0 = els['bl-foot'].innerHTML || els['bl-foot'].textContent;
must(foot0.includes('抉择') || foot0.includes('领谥'), '天平脚注应有提示');
console.log('[1] 天平初始状态通过');

// 2. 制造谥分后天平实时更新
get('S.scores["文"]=5; S.scores["炀"]=2; renderStats();');
must(els['bl-name'].textContent.includes('文'), '谥分增加后天平应显示文，实为 ' + els['bl-name'].textContent);
must(els['bl-rows'].innerHTML.includes('文'), '天平行应列出文字');
must(els['bl-rows'].innerHTML.includes('炀'), '天平行应列出炀字');
must((els['bl-foot'].innerHTML || els['bl-foot'].textContent).includes('领谥'), '脚注应显示领谥');
console.log('[2] 天平实时更新通过：' + els['bl-name'].textContent + ' / ' + els['bl-fit'].textContent);

// 3. 季事卡带有派系后果与口碑
const seasonals = get('CARDS.seasonal');
must(seasonals.length === 16, '季事卡应为 16 张');
seasonals.forEach(c => {
  must(c.options.length === 2, c.id + ' 应有两个选项');
  c.options.forEach(o => {
    must(o.faction && Object.keys(o.faction).length === 1, c.id + ' 选项应含派系后果');
    must(typeof o.folk === 'string' && o.folk.length >= 6, c.id + ' 选项应含坊间口碑');
  });
});
console.log('[3] 16 张季事卡派系后果与口碑通过');

// 4. 谥字口碑齐备
const chars = get('LIB.chars');
must(chars.length === 16 && chars.every(c => c.folk_line && c.folk_line.length >= 6), '16 谥字应各有坊间口碑');
console.log('[4] 谥字坊间口碑通过');

// 5. 选择季事卡后派系改变 + 口碑显示
get('S.scores={}; S.factions={}; S.lastFolk=""; S.cards=[CARDS.seasonal[0],CARDS.seasonal[1]]; S.cardIdx=0; renderPlay();');
const before = JSON.parse(get('JSON.stringify(S.factions)'));
get('chooseOption(0)');
const after = JSON.parse(get('JSON.stringify(S.factions)'));
must(JSON.stringify(before) !== JSON.stringify(after), '季事选择应改变派系好感');
must(els['play-folk'].textContent.length >= 6, '选择后应显示坊间口碑，实为 ' + els['play-folk'].textContent);
console.log('[5] 季事后果与即时口碑通过：' + els['play-folk'].textContent);

// 5b. 季事派系饱和：已在极端的派系不再被季事同向推动
get('S.factions={寒门:3,士族:0,外戚:0,宦官:0,宗室:0,军方:0}; S.cards=[CARDS.seasonal[0]]; S.cardIdx=0; renderPlay();');
get('chooseOption(0)'); // S01 选项0 是寒门 +1，寒门已在 3，应被饱和拦住
const han = get('S.factions["寒门"]');
must(han === 3, '已极端的寒门不应被季事继续推高，实为 ' + han);
get('S.factions={寒门:-3,士族:0,外戚:0,宦官:0,宗室:0,军方:0}; S.cards=[CARDS.seasonal[0]]; S.cardIdx=0; renderPlay();');
get('chooseOption(1)'); // 选项1 是寒门 -1，寒门已在 -3，应被饱和拦住
const han2 = get('S.factions["寒门"]');
must(han2 === -3, '已极端的寒门不应被季事继续压低，实为 ' + han2);
console.log('[5b] 季事派系饱和规则通过');

// 6. 选择带谥分的大事卡后，天平同步更新
get('S.scores={}; S.lastFolk=""; const big=CARDS.cards.find(c=>Object.keys(c.options[0].posthumous||{}).some(k=>c.options[0].posthumous[k]>0)); S.cards=[big]; S.cardIdx=0; renderPlay();');
get('chooseOption(0)');
must(Object.keys(JSON.parse(get('JSON.stringify(S.scores)'))).length > 0, '大事选择应留下谥分');
must(els['bl-rows'].innerHTML.length > 0, '大事选择后天平应刷新');
console.log('[6] 大事谥分与天平联动通过');

console.log('\n反馈系统专项 ' + checks + ' 项断言全部通过');
