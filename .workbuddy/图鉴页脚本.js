/* 图鉴页：数据驱动的分栏、搜索与本机解锁进度 */
(function(){
  "use strict";
  var D = GG_DATA, $ = function(s){ return document.querySelector(s); };
  var cx = GG.readJSON('gaiguan-codex-v2') || {};
  var save = GG.readJSON('gaiguan-save-v2');
  var STAT = {treasury:'国库',people:'民望',army:'军备',court:'朝堂',rite:'礼法',life:'余寿'};
  var TABS = [
    {id:'chars', name:'谥号字库'}, {id:'emperors', name:'历代帝王'}, {id:'dynasties', name:'五朝模板'},
    {id:'endings', name:'结局体系'}, {id:'achievements', name:'成就'}, {id:'terms', name:'术语表'},
    {id:'flow', name:'玩法流程'}
  ];
  var cur = (location.hash || '').replace('#','') || 'chars';
  if(!TABS.some(function(t){ return t.id === cur; })) cur = 'chars';
  var kw = '';

  function esc(s){
    return String(s === undefined || s === null ? '' : s)
      .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function statText(o){
    if(!o) return '无偏移';
    return Object.keys(o).map(function(k){ return (STAT[k]||k) + (o[k]>0?' +':' ') + o[k]; }).join('　');
  }
  function gateText(c){
    var g = c.game || {}, gates = g.stat_gate || {}, ks = Object.keys(gates);
    if(!ks.length) return '无数值门槛';
    var op = g.gate_op === '<' || g.gate_op === '<=' ? '低于' : '达到';
    return ks.map(function(k){ return (STAT[k]||k) + op + gates[k]; }).join('、');
  }
  function item(title, meta, body, cls, extra){
    var tags = (extra||[]).map(function(t){ return '<span class="gg-tag '+(t[1]||'')+'">'+esc(t[0])+'</span>'; }).join('');
    return { html:'<article class="gg-item '+(cls||'')+'"><h4>'+esc(title)+'</h4>'
      + '<div class="gg-meta">'+esc(meta)+'</div>'+(tags?'<div style="margin-bottom:8px">'+tags+'</div>':'')
      + body + '</article>', text:(title+' '+meta+' '+body+' '+tags).replace(/<[^>]+>/g,'') };
  }

  function chars(){
    return D.chars.map(function(c){
      var g = c.game || {}, L = c.legacy || {};
      var body = '<p><b>谥法</b>：'+esc(c.quote)+'</p>'
        + '<p>'+esc(c.meaning)+'　｜　品级 '+esc(c.grade)+'　｜　达 '+esc(g.threshold)+' 分入定谥</p>'
        + '<p><b>加分</b>：'+esc(g.formula)+'</p>'
        + '<p><b>治理裁定</b>：'+esc(gateText(c))+(g.tags&&g.tags.length?'　｜　相关：'+esc(g.tags.join('、')):'')+'</p>'
        + (L.name ? '<p><b>遗产</b>：'+esc(L.name)+' · '+esc(L.bonus)+(L.cost?'（代价：'+esc(L.cost)+'）':'')+'</p>' : '')
        + (c.suppresses && c.suppresses.length ? '<p><b>相冲</b>：压制 '+esc(c.suppresses.join('、'))+'</p>' : '')
        + (c.scribe_hook ? '<p><b>史笔</b>：'+esc(c.scribe_hook)+'</p>' : '')
        + '<div class="gg-src">'+esc(c.example)+'　｜　'+esc(c.source)+'</div>';
      var got = !!(cx.chars && cx.chars[c.char]);
      return item(c.char, c.grade+' · '+c.source, body, got?'gg-unlocked':'',
        got ? [['已录入','gg-good']] : [['未录入']]);
    });
  }
  function emperors(){
    return D.emperors.map(function(e){
      var body = '<p><b>庙号</b> '+esc(e.temple)+'　｜　<b>谥号</b> '+esc(e.posthumous)+'</p>'
        + '<p>'+esc(e.comment)+'</p>'
        + (e.strict ? '<p>谥字「'+esc(e.char)+'」与游戏中可用的谥字相合。</p>'
                    : '<p>此为庙号或谥法旁证，不作「千载同谥」的严格判定。</p>')
        + '<div class="gg-src">'+esc(e.source)+'</div>';
      var got = !!(cx.chars && cx.chars[e.char]);
      return item(e.habit + '　' + e.name, e.dynasty + ' · 在位 ' + e.reign, body,
        got?'gg-unlocked':'gg-locked', got?[['已同谥','gg-good']]:[['待解锁']]);
    });
  }
  function dynasties(){
    return D.dynasties.map(function(d,i){
      var fs = Object.keys(d.factions||{}).map(function(k){ return k+(d.factions[k]>0?' +':' ')+d.factions[k]; }).join('　');
      var ws = Object.keys(d.weights||{}).filter(function(k){ return d.weights[k] > 1.2; })
        .sort(function(a,b){ return d.weights[b]-d.weights[a]; }).slice(0,3).join('、');
      var body = '<p>'+esc(d.intro)+'</p>'
        + '<p><b>朝局特色</b>：'+esc(d.feature)+'　｜　多见：'+esc(ws||'诸事持平')+'</p>'
        + '<p><b>六维起手</b>：'+esc(statText(d.stats))+'</p>'
        + '<p><b>派系起手</b>：'+esc(fs)+'</p>'
        + '<p><b>年号</b>：'+esc(d.eras.join('、'))+'（每 '+esc(D.time_rules.era_span)+' 年改元）</p>';
      return item('第 '+(i+1)+' 朝 · '+d.label, d.name+' · '+d.feature, body);
    });
  }
  function endings(){
    var E = D.endings, out = [];
    (E.layers||[]).forEach(function(t,i){
      out.push(item('第 '+(i+1)+' 层', '结局层级', '<p>'+esc(t)+'</p>'));
    });
    (E.reign_endings||[]).forEach(function(e){
      out.push(item(e.name, '在位中止', '<p>'+esc(e.desc)+'</p><p>触发：'+esc((e.trigger||[]).join('、'))+'</p>'));
    });
    (E.special_deaths||[]).forEach(function(e){
      out.push(item(e.name, '特殊驾崩', '<p>'+esc(e.desc)+'</p><p>路径：'+esc(e.path||'')+'</p>',
        '', (cx.crisis && cx.crisis[e.id]) ? [['已亲历','gg-good']] : []));
    });
    (E.posthumous_endings||[]).forEach(function(e){
      out.push(item(e.char + ' · ' + e.typical, '定谥结局', '<p>'+esc(e.meaning)+'</p>'));
    });
    (E.scribe_endings||[]).forEach(function(e){
      out.push(item(e.name, '史官余波', '<p>'+esc(e.desc)+'</p><p>条件：'+esc(e.condition)+'</p>'));
    });
    (E.fate_verdicts||[]).forEach(function(e){
      var L = e.legacy || {}, LM = {rite:'礼法起手 +',draw_count:'每年多抽卡 +',people:'民望起手 +',treasury:'国库起手 +',army:'军备起手 +',court:'朝堂起手 +'};
      var leg = Object.keys(L).map(function(k){ return (LM[k]||k+' +') + L[k]; }).join('、') || '无额外遗产';
      out.push(item(e.type, '天命判定 · '+e.grade, '<p>'+esc(e.desc)+'</p><p>遗产：'+esc(leg)+'</p>'));
    });
    return out;
  }
  function achievements(){
    return D.achievements.map(function(a){
      var got = !!(cx.achieved && cx.achieved[a.id]);
      return item(a.name, got?'已达成 · '+a.id:'未达成 · '+a.id,
        '<p>'+esc(a.desc)+'</p>', got?'gg-unlocked':'gg-locked', got?[['已达成','gg-good']]:[['待解锁']]);
    });
  }
  function flow(){
    return D.flow.map(function(f,i){
      return item('第 '+(i+1)+' 步 · '+f.t, '一朝流程', '<p>'+esc(f.d)+'</p>');
    });
  }

  function renderStats(){
    var box = $('#gg-stats');
    var vals = [
      [(cx.history||[]).length, '已历朝数'],
      [Object.keys(cx.chars||{}).length + '/' + D.chars.length, '录入谥字'],
      [Object.keys(cx.endings||{}).length, '见到结局'],
      [Object.keys(cx.achieved||{}).length + '/' + D.achievements.length, '解锁成就'],
      [save && save.v===2 ? save.info : '无在途本朝', '当前存档']
    ];
    box.innerHTML = vals.map(function(v){
      return '<div class="gg-stat"><b>'+esc(v[0])+'</b><span>'+esc(v[1])+'</span></div>';
    }).join('');
  }
  function renderTabs(){
    $('#gg-tabs').innerHTML = TABS.map(function(t){
      return '<button class="gg-tab '+(t.id===cur?'gg-on':'')+'" data-id="'+t.id+'">'+esc(t.name)+'</button>';
    }).join('');
    Array.prototype.forEach.call(document.querySelectorAll('.gg-tab'), function(b){
      b.addEventListener('click', function(){
        cur = b.getAttribute('data-id');
        try{ history.replaceState(null,'','#'+cur); }catch(e){ location.hash = cur; }
        render();
      });
    });
  }
  function render(){
    renderTabs();
    var list = $('#gg-list'), block = $('#gg-term-block');
    if(cur === 'terms'){
      list.style.display = 'none'; block.style.display = 'block';
      var rows = D.terms.filter(function(t){ return !kw || (t.k+t.v).indexOf(kw) >= 0; })
        .map(function(t){ return '<div class="gg-term-row"><b>'+esc(t.k)+'</b><span>'+esc(t.v)+'</span></div>'; }).join('');
      block.innerHTML = rows || '<p class="gg-empty">没有匹配的词条。</p>';
      return;
    }
    list.style.display = 'grid'; block.style.display = 'none';
    var items = ({chars:chars, emperors:emperors, dynasties:dynasties, endings:endings,
                  achievements:achievements, flow:flow})[cur]();
    var shown = items.filter(function(x){ return !kw || x.text.indexOf(kw) >= 0; });
    list.innerHTML = shown.map(function(x){ return x.html; }).join('')
      || '<p class="gg-empty">没有匹配的内容，换个词试试。</p>';
    $('#gg-search').placeholder = '当前栏目共 ' + items.length + ' 条，输入关键词筛选…';
  }
  $('#gg-search').addEventListener('input', function(e){ kw = e.target.value.trim(); render(); });
  renderStats(); render();
})();
