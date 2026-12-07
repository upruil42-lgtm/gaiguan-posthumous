/* 《盖棺：一字千年》线上版 · 共享行为（构建时内联注入） */
(function(){
  "use strict";
  var CONF = /*__PAGE__*/;
  var TERMS = /*__TERMS__*/;
  var PAGE = CONF.page || 'index';
  var $ = function(s){ return document.querySelector(s); };

  /* ---------------- 本地存储：不可用时退回内存 ---------------- */
  var mem = {};
  function read(k){ try{ return localStorage.getItem(k); }catch(e){ return mem[k] === undefined ? null : mem[k]; } }
  function write(k,v){ try{ localStorage.setItem(k,v); }catch(e){ mem[k]=v; } }
  function readJSON(k){ try{ return JSON.parse(read(k)||'null'); }catch(e){ return null; } }

  /* ---------------- 极轻音效：WebAudio 合成，无外部音频文件 ---------------- */
  var SOUND_KEY = 'gg-sound-v2', actx = null, soundOn = read(SOUND_KEY) !== 'off';
  function audio(){
    if(!soundOn) return null;
    try{
      var AC = window.AudioContext || window.webkitAudioContext;
      if(!AC) return null;
      if(!actx) actx = new AC();
      if(actx.state === 'suspended') actx.resume();
      return actx;
    }catch(e){ return null; }
  }
  function tone(freq, dur, type, vol, delay){
    var a = audio(); if(!a) return;
    try{
      var t = a.currentTime + (delay||0), o = a.createOscillator(), g = a.createGain();
      o.type = type||'sine'; o.frequency.setValueAtTime(freq, t);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(Math.max(.0002,vol||.03), t+.012);
      g.gain.exponentialRampToValueAtTime(.0001, t + (dur||.1));
      o.connect(g); g.connect(a.destination); o.start(t); o.stop(t + (dur||.1) + .02);
    }catch(e){}
  }
  var SFX = {
    tap:  function(){ tone(520,.045,'sine',.022); },
    page: function(){ tone(330,.09,'triangle',.022); tone(494,.08,'sine',.016,.055); },
    bell: function(){ tone(196,.75,'sine',.05); tone(392,.6,'sine',.022,.05); tone(587,.5,'sine',.012,.11); },
    warn: function(){ tone(146,.3,'triangle',.026); tone(110,.24,'sine',.018,.06); },
    good: function(){ tone(523,.13,'sine',.03); tone(784,.19,'sine',.022,.1); },
    undo: function(){ tone(440,.09,'sine',.024); tone(294,.13,'triangle',.02,.07); }
  };
  function sfx(name){ if(soundOn && SFX[name]) SFX[name](); }
  function sfxFor(id){
    if(id==='death' || id==='ending' || id==='scribe-result' || id==='result') sfx('bell');
    else if(id==='yearend' || id==='play' || id==='entry') sfx('page');
    else sfx('tap');
  }
  /* 原型里的 show 是全局函数，包一层即可让换屏带声音 */
  if(typeof window.show === 'function'){
    var origShow = window.show;
    window.show = function(id){ var r = origShow.apply(this, arguments); sfxFor(id); return r; };
  }
  document.addEventListener('click', function(e){
    var t = e.target;
    if(t && t.tagName === 'BUTTON' || (t && t.closest && t.closest('button'))) sfx('tap');
  }, true);

  /* ---------------- 顶栏按钮 ---------------- */
  var mute = $('#gg-mute');
  function paintSound(){
    if(!mute) return;
    mute.innerHTML = '<span class="gg-dot'+(soundOn?'':' off')+'"></span>'+(soundOn?'音效开':'音效关');
    mute.title = soundOn ? '点击关闭音效' : '点击开启音效';
  }
  if(mute) mute.addEventListener('click', function(){
    soundOn = !soundOn; write(SOUND_KEY, soundOn ? 'on' : 'off'); paintSound();
    if(soundOn) sfx('good');
  });
  paintSound();

  /* ---------------- 通用弹层：引导 / 术语 ---------------- */
  var mask = $('#gg-mask'), modal = $('#gg-modal');
  function openModal(html){
    if(!mask || !modal) return;
    modal.innerHTML = html; mask.classList.add('gg-show');
  }
  function closeModal(){ if(mask) mask.classList.remove('gg-show'); }
  if(mask) mask.addEventListener('click', function(e){ if(e.target === mask) closeModal(); });
  document.addEventListener('keydown', function(e){ if(e.key === 'Escape') closeModal(); });
  document.addEventListener('click', function(e){
    var t = e.target;
    if(t && t.getAttribute && t.getAttribute('data-gg-close') !== null) closeModal();
  }, true);

  function guideHTML(){
    var steps = (CONF.guide || []).map(function(s){
      return '<li><b>'+s.t+'</b><span>'+s.d+'</span></li>';
    }).join('');
    return '<button class="gg-modal-close" data-gg-close="1" aria-label="关闭">×</button>'
      + '<h2>'+CONF.guideTitle+'</h2><p class="gg-lead">'+CONF.guideLead+'</p>'
      + '<ol class="gg-steps">'+steps+'</ol>'
      + '<div class="gg-modal-actions"><button class="gg-btn" data-gg-close="1">知道了</button>'
      + '<button class="gg-btn" id="gg-never">本页不再提示</button></div>';
  }
  function openGuide(){
    openModal(guideHTML());
    var never = $('#gg-never');
    if(never) never.addEventListener('click', function(){
      write('gg-guide-'+PAGE+'-v2','off'); closeModal();
    });
  }
  var help = $('#gg-help');
  if(help) help.addEventListener('click', openGuide);
  var first = read('gg-guide-'+PAGE+'-v2') !== 'off' && read('gg-guide-'+PAGE+'-v2') !== 'seen';
  if(first){
    write('gg-guide-'+PAGE+'-v2','seen');
    setTimeout(openGuide, 420);
  }

  function termHTML(q){
    var kw = (q||'').trim();
    var rows = TERMS.filter(function(t){
      return !kw || (t.k+t.v).indexOf(kw) >= 0;
    }).map(function(t){
      return '<div class="gg-term-row"><b>'+t.k+'</b><span>'+t.v+'</span></div>';
    }).join('');
    return '<button class="gg-modal-close" data-gg-close="1" aria-label="关闭">×</button>'
      + '<h2>术语速查</h2><p class="gg-lead">读不懂的词，点开看一下；完整对照见历代图鉴。</p>'
      + '<input class="gg-search" id="gg-term-q" placeholder="输入字词，例如：谥分、天命、直书" value="'+(kw||'')+'">'
      + '<div id="gg-term-list">'+(rows || '<p class="gg-empty">没有匹配的词条。</p>')+'</div>'
      + '<div class="gg-modal-actions"><a class="gg-btn" href="codex.html#terms">完整术语表</a>'
      + '<button class="gg-btn gg-primary" data-gg-close="1">合上</button></div>';
  }
  function openTerms(kw){
    openModal(termHTML(kw || ''));
    var q = $('#gg-term-q');
    if(q) q.addEventListener('input', function(){
      var list = $('#gg-term-list'); if(!list) return;
      var kw = q.value.trim();
      var rows = TERMS.filter(function(t){ return !kw || (t.k+t.v).indexOf(kw) >= 0; })
        .map(function(t){ return '<div class="gg-term-row"><b>'+t.k+'</b><span>'+t.v+'</span></div>'; }).join('');
      list.innerHTML = rows || '<p class="gg-empty">没有匹配的词条。</p>';
    });
    setTimeout(function(){ if(q) q.focus(); }, 60);
  }
  var termBtn = $('#gg-terms');
  if(termBtn) termBtn.addEventListener('click', openTerms);

  /* ---------------- 轻提示 ---------------- */
  var toastEl = $('#gg-toast'), toastTimer = null;
  function toast(msg){
    if(!toastEl) return;
    toastEl.textContent = msg; toastEl.classList.add('gg-show');
    clearTimeout(toastTimer); toastTimer = setTimeout(function(){ toastEl.classList.remove('gg-show'); }, 2200);
  }
  window.GG = { toast:toast, sfx:sfx, openGuide:openGuide, openTerms:openTerms,
                read:read, write:write, readJSON:readJSON, closeModal:closeModal, terms:TERMS };

  /* ---------------- 续玩 / 重开直达：入口页带 ?resume=1 或 ?new=1 ---------------- */
  if(PAGE === 'game'){
    var qs = location.search || '';
    if(/[?&]resume=1/.test(qs)){
      setTimeout(function(){
        var b = $('#btn-resume');
        if(b && b.style.display !== 'none' && typeof b.onclick === 'function') b.onclick();
        else toast('没有可续的本朝，已从受命开始。');
      }, 60);
    }else if(/[?&]new=1/.test(qs)){
      setTimeout(function(){
        var b = $('#btn-reset');
        if(b && typeof b.onclick === 'function'){ b.onclick(); toast('已回到第一朝，历代图鉴保留。'); }
      }, 60);
    }
  }

  /* ---------------- 撤销：每朝 3 次，只撤回议政抉择 ---------------- */
  if(PAGE === 'game'){
    var MAX = 3, KEY = 'gg-undo-v2', snap = null, fab = $('#gg-undo');
    function undoLeft(){
      var dyn = 1;
      try{ dyn = (typeof G !== 'undefined' && G) ? G.dynasty : 1; }catch(e){}
      var st = readJSON(KEY);
      if(!st || st.dynasty !== dyn){ st = { dynasty:dyn, left:MAX }; write(KEY, JSON.stringify(st)); }
      return st;
    }
    function cloneState(){
      try{
        var sel = (typeof S !== 'undefined' && S && S.selected instanceof Set) ? Array.from(S.selected) : (S && S.selected) || [];
        return { G: JSON.parse(JSON.stringify(G)), S: JSON.parse(JSON.stringify(Object.assign({}, S, {selected:sel}))) };
      }catch(e){ return null; }
    }
    function paintUndo(){
      if(!fab) return;
      var st = undoLeft();
      fab.disabled = !(snap && st.left > 0);
      fab.innerHTML = '↩ 撤回上一诏 · 余 '+st.left+' 次';
      fab.classList.toggle('gg-show', !!snap);
    }
    document.addEventListener('click', function(e){
      var t = e.target, btn = null;
      if(t && t.closest) btn = t.closest('button.opt');
      else if(t && t.classList && t.classList.contains('opt')) btn = t;
      var active = document.querySelector('.screen.active');
      if(btn && active && active.id === 's-play' && !btn.disabled){
        snap = cloneState(); paintUndo();
      }
    }, true);
    if(fab) fab.addEventListener('click', function(){
      var st = undoLeft();
      if(!snap || st.left <= 0) return;
      try{
        G = snap.G; S = snap.S;
        S.selected = new Set(S.selected || []);
        if(typeof renderFactions === 'function') renderFactions();
        if(typeof renderDanger === 'function') renderDanger();
        renderPlay();
        st.left--; write(KEY, JSON.stringify(st));
        snap = null; paintUndo(); sfx('undo'); toast('已撤回上一道诏令，本朝还可撤回 '+st.left+' 次。');
      }catch(e){ toast('撤回失败，当前局面不宜回溯。'); }
    });
    paintUndo();
  }
})();
