/* 线上站点专项回归：四页脚本、撤销、续玩、引导、术语、图鉴交互、中文扫描 */
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const BASE = 'C:/Users/18531/Desktop/朝代/';
const SITE = BASE + 'site/';

function boot(file, opts) {
  opts = opts || {};
  const html = fs.readFileSync(SITE + file, 'utf8');
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  if (!scripts.length) throw new Error(file + ' 没有脚本');
  const js = scripts.join('\n;\n');

  const els = {}, preset = new Set(), timers = [], docListeners = {};
  const SCREENS = ['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final',
                   's-scribe-result','s-ending','s-chronicle','s-endlist','s-codex',
                   's-result','s-final'];
  const EXTRA_IDS = ['gg-bar','gg-mute','gg-help','gg-terms','gg-mask','gg-modal','gg-toast',
                     'gg-undo','gg-tabs','gg-search','gg-list','gg-term-block','gg-stats',
                     'gg-main-cta','gg-save-title','gg-save-detail','gg-save-actions','gg-flow',
                     'gg-term-pills','gg-hero-guide','gg-export','gg-import','gg-wipe','gg-file'];

  function El(id, tag) {
    const e = {
      id: id || null, tagName: (tag || 'div').toUpperCase(), textContent: '', style: {},
      children: [], disabled: false, onclick: null, oninput: null, value: '', title: '',
      href: '', download: '', _attrs: {}, _lis: {}, parentNode: null,
      classList: {
        _s: new Set(id && SCREENS.indexOf(id) >= 0 ? ['screen'] : []),
        add(x) { this._s.add(x); }, remove(x) { this._s.delete(x); },
        contains(x) { return this._s.has(x); },
        toggle(x, on) { if (on) this._s.add(x); else this._s.delete(x); }
      },
      appendChild(c) { this.children.push(c); c.parentNode = this; return c; },
      removeChild(c) { this.children = this.children.filter(x => x !== c); return c; },
      addEventListener(t, fn) { (this._lis[t] = this._lis[t] || []).push(fn); },
      getAttribute(k) { return this._attrs[k] === undefined ? null : this._attrs[k]; },
      setAttribute(k, v) { this._attrs[k] = String(v); },
      focus() {},
      closest(sel) {
        let cur = this;
        while (cur) {
          let ok = true;
          if (sel.indexOf('button') === 0) ok = ok && cur.tagName === 'BUTTON';
          const m = sel.match(/\.([\w-]+)/);
          if (m) ok = ok && cur.classList.contains(m[1]);
          if (ok) return cur;
          cur = cur.parentNode;
        }
        return null;
      }
    };
    Object.defineProperty(e, 'className', {
      get() { return Array.from(e.classList._s).join(' '); },
      set(v) { e.classList._s = new Set(String(v).split(/\s+/).filter(Boolean)); }
    });
    let h = '';
    Object.defineProperty(e, 'innerHTML', {
      get() { return h; },
      set(v) {
        h = String(v); e.children = [];
        // 从注入的 HTML 里还原出可交互的简化子元素
        const re = /<([a-z]+)([^>]*)>/gi; let m;
        while ((m = re.exec(h))) {
          const attrs = m[2] || '', idm = /id="([^"]+)"/.exec(attrs), dk = /data-k="([^"]+)"/.exec(attrs),
                di = /data-id="([^"]+)"/.exec(attrs), cl = /class="([^"]+)"/.exec(attrs);
          if (!idm && !dk && !di && !(cl && /gg-(tab|pill)/.test(cl[1]))) continue;
          let c;
          if (idm && (!preset.has(idm[1]) || !els[idm[1]])) { c = els[idm[1]] = El(idm[1], m[1]); }
          else if (idm) c = els[idm[1]];
          else c = El(null, m[1]);
          if (cl) c.className = cl[1];
          if (dk) c.setAttribute('data-k', dk[1]);
          if (di) c.setAttribute('data-id', di[1]);
          if (cl && /gg-tab|gg-pill/.test(cl[1])) c.tagName = 'BUTTON';
          e.children.push(c); c.parentNode = e;
        }
      }
    });
    return e;
  }
  function ensure(id) { if (!els[id]) { els[id] = El(id); preset.add(id); } return els[id]; }
  SCREENS.forEach(ensure); EXTRA_IDS.forEach(ensure);

  const store = Object.assign({}, opts.store || {});
  const localStorage = {
    getItem: k => (store[k] === undefined ? null : store[k]),
    setItem: (k, v) => { store[k] = String(v); },
    removeItem: k => { delete store[k]; },
    key: i => Object.keys(store)[i],
    get length() { return Object.keys(store).length; }
  };
  const document = {
    body: ensure('body'),
    querySelector(q) {
      if (q === '.screen.active') return Object.values(els).find(e => e.classList.contains('screen') && e.classList.contains('active')) || null;
      if (q.charAt(0) === '#') return ensure(q.slice(1));
      if (q === '.gg-tab') return (els['gg-tabs'].children || []).find(c => c.classList.contains('gg-tab')) || null;
      if (q.indexOf('.gg-pill') >= 0) return (els['gg-term-pills'].children || []).find(c => c.classList.contains('gg-pill')) || null;
      return null;
    },
    querySelectorAll(q) {
      if (q === '.screen') return Object.values(els).filter(e => e.classList.contains('screen'));
      if (q === '.gg-tab') return (els['gg-tabs'].children || []).filter(c => c.classList.contains('gg-tab'));
      if (q.indexOf('.gg-pill') >= 0) return (els['gg-term-pills'].children || []).filter(c => c.getAttribute('data-k'));
      return [];
    },
    createElement(tag) { return El(null, tag); },
    addEventListener(t, fn, cap) { (docListeners[t] = docListeners[t] || []).push({ fn, cap: !!cap }); }
  };
  const ctx = {
    document, localStorage, console,
    location: { search: opts.search || '', hash: opts.hash || '', reload() {} },
    history: { replaceState() {} },
    setTimeout: (fn) => { timers.push(fn); return timers.length; },
    clearTimeout() {},
    Blob: function () {}, URL: { createObjectURL: () => 'blob:x', revokeObjectURL() {} },
    FileReader: function () {},
    Math, Object, Array, String, Number, JSON, Set, RegExp, Date, parseInt, parseFloat
  };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(js, ctx);

  function fire(el) {
    (docListeners.click || []).filter(l => l.cap).forEach(l => l.fn({ target: el }));
    if (el.onclick) el.onclick({ target: el });
    (el._lis.click || []).forEach(fn => fn({ target: el }));
    (docListeners.click || []).filter(l => !l.cap).forEach(l => l.fn({ target: el }));
  }
  function input(el, v) {
    el.value = v;
    (el._lis.input || []).forEach(fn => fn({ target: el }));
    if (el.oninput) el.oninput({ target: el });
  }
  return {
    els, ctx, store, fire, input, timers,
    get: e => vm.runInContext(e, ctx),
    active: () => Object.values(els).find(e => e.classList.contains('screen') && e.classList.contains('active')),
    runTimers: () => { const t = timers.splice(0); t.forEach(fn => fn()); return t.length; }
  };
}

function must(ok, msg) { if (!ok) throw new Error(msg); }

/* ---------------- 1. 主循环：完整一局 + 撤销 + 引导 ---------------- */
{
  const b = boot('game.html');
  must(b.get('typeof GG') === 'object', 'game 页未挂载共享层');
  must(b.els['gg-mute'].innerHTML.indexOf('音效') >= 0, '音效开关未渲染');
  b.runTimers();
  must(b.els['gg-modal'].innerHTML.indexOf('上手五条') >= 0, '首次引导未自动弹出');
  b.get('GG.closeModal()');
  must(!b.els['gg-mask'].classList.contains('gg-show'), '引导弹层未关闭');

  let undone = false, steps = 0;
  while (steps < 500) {
    steps++;
    const a = b.active(); must(a, 'game 无活动界面');
    const id = a.id;
    if (id === 's-ending') break;
    if (id === 's-intro') b.fire(b.els['btn-start']);
    else if (id === 's-play') {
      const opts = b.els['play-options'].children.filter(c => !c.disabled && c.onclick);
      must(opts.length > 0, '议政无可用选项');
      const btn = opts[Math.floor(Math.random() * opts.length)];
      if (!undone) {
        const before = b.get('S.records.length');
        b.fire(btn);
        must(b.els['gg-undo'].classList.contains('gg-show'), '撤销按钮未出现');
        must(!b.els['gg-undo'].disabled, '撤销按钮被禁用');
        must(b.get('S.records.length') === before + 1, '抉择未写入起居注');
        b.fire(b.els['gg-undo']);
        must(b.get('S.records.length') === before, '撤销未回退起居注');
        must(b.active().id === 's-play', '撤销后未回到议政');
        const left = JSON.parse(b.store['gg-undo-v2']).left;
        must(left === 2, '撤销次数未扣减，实际 ' + left);
        undone = true;
        b.fire(b.els['play-options'].children.filter(c => !c.disabled && c.onclick)[0]);
      } else b.fire(btn);
    }
    else if (id === 's-yearend') b.fire(b.els['btn-nextyear']);
    else if (id === 's-death') b.fire(b.els['btn-scribe']);
    else if (id === 's-entry') b.fire(b.els['s-options'].children.filter(c => !c.disabled && c.onclick)[0]);
    else if (id === 's-cp') b.fire(b.els['cp-options'].children.filter(c => !c.disabled && c.onclick)[0]);
    else if (id === 's-final') b.fire(b.els['fin-options'].children.filter(c => !c.disabled && c.onclick)[0]);
    else if (id === 's-scribe-result') b.fire(b.els['btn-showending']);
    else if (id === 's-chronicle') b.fire(b.els['btn-chronicle-back']);
    else throw new Error('未预期的界面 ' + id);
  }
  must(undone, '一局中未触发撤销验证');
  must(b.els['end-name'].textContent.length > 0, '终局定谥为空');
  must(b.store['gaiguan-save-v2'], '未写入本朝存档');
  console.log('[1] 主循环一局 + 撤销通过｜步数', steps, '｜定谥', b.els['end-name'].textContent,
              '｜天命', b.els['end-fate'].textContent);

  /* 续玩直达 */
  const save = b.store['gaiguan-save-v2'];
  const r = boot('game.html', { search: '?resume=1', store: { 'gaiguan-save-v2': save } });
  r.runTimers();
  must(r.active().id !== 's-intro', '续玩直达仍停在受命页');
  console.log('[2] 续玩直达通过｜恢复到', r.active().id, '｜', r.get('S.screen'));

  /* 重开新局 */
  const n = boot('game.html', { search: '?new=1', store: { 'gaiguan-save-v2': save, 'gaiguan-codex-v2': b.store['gaiguan-codex-v2'] } });
  n.runTimers();
  must(n.get('G.dynasty') === 1, '重开新局未回到第一朝');
  must(n.active().id === 's-intro', '重开新局未停在受命页');
  console.log('[3] 重开新局通过｜第一朝，图鉴保留', n.get('Object.keys(G.history||{}).length'), '条');
}

/* ---------------- 2. 独立史官页 ---------------- */
{
  const b = boot('scribe.html');
  must(b.get('typeof GG') === 'object', 'scribe 页未挂载共享层');
  b.runTimers();
  must(b.els['gg-modal'].innerHTML.indexOf('上手四条') >= 0, '史官引导未弹出');
  b.get('GG.closeModal()');
  b.fire(b.els['btn-start']);
  let steps = 0;
  while (steps < 60) {
    steps++;
    const id = b.active().id;
    if (id === 's-result') break;
    const box = id === 's-entry' ? 'entry-options' : id === 's-cp' ? 'cp-options' : id === 's-final' ? 'final-options' : null;
    must(box, '史官页未预期界面 ' + id);
    const opts = b.els[box].children.filter(c => !c.disabled && c.onclick);
    must(opts.length, '史官页无可用选项 ' + box);
    b.fire(opts[Math.floor(Math.random() * opts.length)]);
  }
  must(b.active().id === 's-result', '史官页未到达盖棺定论');
  must(b.els['v-official'].textContent && b.els['v-folk'].textContent && b.els['v-final'].textContent, '三重版本有空项');
  console.log('[4] 史官页一局通过｜', b.els['result-name'].textContent, '｜后世', b.els['v-final'].textContent);
}

/* ---------------- 3. 入口页 ---------------- */
{
  const b = boot('index.html');
  must(b.get('typeof GG') === 'object', 'index 页未挂载共享层');
  must(b.els['gg-main-cta'].textContent.indexOf('即位') >= 0, '无存档时未显示即位');
  must(b.els['gg-save-title'].textContent.indexOf('尚无存档') >= 0, '无存档状态文案缺失');
  must(b.els['gg-flow'].innerHTML.indexOf('受命') >= 0, '玩法流程未渲染');
  must(b.els['gg-term-pills'].children.length >= 10, '术语速查未渲染');
  b.runTimers();
  must(b.els['gg-modal'].innerHTML.indexOf('这一局怎么玩') >= 0, '首页引导未弹出');
  b.get('GG.closeModal()');
  b.fire(b.els['gg-hero-guide']);
  must(b.els['gg-modal'].innerHTML.indexOf('下一朝带着遗产重来') >= 0, '玩法按钮未打开引导');
  const pill = b.els['gg-term-pills'].children.find(c => c.getAttribute('data-k'));
  b.fire(pill);
  must(b.els['gg-modal'].innerHTML.indexOf('术语速查') >= 0, '术语按钮未打开速查');
  must(b.els['gg-modal'].innerHTML.indexOf(pill.getAttribute('data-k')) >= 0, '术语速查未预填词条');

  const save = JSON.stringify({ v: 2, G: { dynasty: 3, target: '孝文' }, S: { stats: { life: 12 }, era: '元狩', year: 8 },
                                info: '第 3 朝 · 元狩8 年 · 议政' });
  const c = boot('index.html', { store: { 'gaiguan-save-v2': save } });
  must(c.els['gg-main-cta'].textContent.indexOf('续前朝') >= 0, '有存档时未显示续前朝');
  must(c.els['gg-main-cta'].href.indexOf('resume=1') >= 0, '续玩链接未带 resume');
  must(c.els['gg-save-actions'].innerHTML.indexOf('重开新局') >= 0, '缺少重开新局入口');
  console.log('[5] 入口页通过｜无存档 / 有存档 / 引导 / 术语 / 存档入口');
}

/* ---------------- 4. 图鉴页 ---------------- */
{
  const b = boot('codex.html');
  must(b.get('typeof GG_DATA') === 'object', 'codex 页未注入数据');
  must(b.els['gg-stats'].innerHTML.indexOf('已历朝数') >= 0, '进度统计未渲染');
  must(b.els['gg-tabs'].children.length === 7, '栏目数量不为 7');
  must(b.els['gg-list'].innerHTML.indexOf('经纬天地') >= 0, '谥号字库未渲染');
  b.runTimers();
  must(b.els['gg-modal'].innerHTML.indexOf('图鉴怎么用') >= 0, '图鉴引导未弹出');
  b.get('GG.closeModal()');

  const tab = b.els['gg-tabs'].children.find(c => c.getAttribute('data-id') === 'emperors');
  must(tab, '缺少帝王栏目按钮');
  b.fire(tab);
  must(b.els['gg-list'].innerHTML.indexOf('汉文帝') >= 0, '帝王栏目未渲染');
  b.input(b.els['gg-search'], '炀帝');
  must(b.els['gg-list'].innerHTML.indexOf('炀帝') >= 0, '搜索无结果');
  b.input(b.els['gg-search'], '');
  const t2 = b.els['gg-tabs'].children.find(c => c.getAttribute('data-id') === 'terms');
  b.fire(t2);
  must(b.els['gg-term-block'].style.display === 'block', '术语栏目未显示');
  must(b.els['gg-term-block'].innerHTML.indexOf('谥号') >= 0, '术语表为空');

  const h = boot('codex.html', { hash: '#terms' });
  must(h.els['gg-term-block'].style.display === 'block', '术语锚点未直达');
  console.log('[6] 图鉴页通过｜7 栏目 / 搜索 / 锚点 / 进度');
}

/* ---------------- 5. 静态检查：结构、链接、中文 ---------------- */
{
  const files = ['index.html', 'game.html', 'scribe.html', 'codex.html'];
  const norm = x => x.replace(/\r/g, '');   // 生成器用 Python 写出，换行统一为 LF
  const css = norm(fs.readFileSync(BASE + '.workbuddy/站点样式.css', 'utf8')).trim().slice(0, 120);
  for (const f of files) {
    const s = norm(fs.readFileSync(SITE + f, 'utf8'));
    must(!s.includes('/*__'), f + ' 残留占位符');
    must(s.includes(css), f + ' 未内联共享样式');
    must(s.includes('window.GG'), f + ' 未内联共享脚本');
    must(/<title>[^<]*[\u4e00-\u9fa5]/.test(s), f + ' 标题非中文');
    for (const m of s.matchAll(/href="(index|game|scribe|codex)\.html/g)) {
      must(fs.existsSync(SITE + m[1] + '.html'), f + ' 指向不存在的页面 ' + m[1]);
    }
    // 界面静态文案中的英文单词（排除标签属性、脚本、样式）
    const visible = s.replace(/<script>[\s\S]*?<\/script>/g, '').replace(/<style>[\s\S]*?<\/style>/g, '')
      .replace(/<[^>]*>/g, ' ');
    const bad = visible.match(/\b(undefined|null|true|false|JSON|HTML|CSS|TODO|Lorem)\b/g);
    must(!bad, f + ' 可见文案含英文残留 ' + (bad || []).join(','));
    const arts = [...s.matchAll(/配图\/([\u4e00-\u9fa5]+)\.jpg/g)].map(m => m[1]);
    must(arts.length > 0, f + ' 未引用任何配图');
    for (const a of arts) must(fs.existsSync(SITE + '配图/' + a + '.jpg'), f + ' 配图缺失：' + a);
  }
  console.log('[7] 四页静态检查通过｜占位符 / 共享层 / 导航 / 标题 / 中文 / 配图');
}
console.log('线上站点专项回归全部通过');
