/* 入口页：存档状态、玩法流程、术语速查、存档导入导出 */
(function(){
  "use strict";
  var $ = function(s){ return document.querySelector(s); };
  var save = GG.readJSON('gaiguan-save-v2');
  var cx = GG.readJSON('gaiguan-codex-v2') || {};
  var has = !!(save && save.v === 2 && save.S);
  var hist = (cx.history || []).length;

  var main = $('#gg-main-cta');
  if(has){
    main.href = 'game.html?resume=1';
    main.textContent = '续前朝 · ' + (save.info || '未完成的本朝');
    $('#gg-save-title').textContent = '本机有一朝尚未写完';
    $('#gg-save-detail').textContent = (save.info || '未完成的本朝')
      + '　｜　天命谥号 ' + ((save.G && save.G.target) || '无')
      + '　｜　余寿 ' + Math.round((save.S.stats && save.S.stats.life) || 0) + ' 年';
    $('#gg-save-actions').innerHTML =
      '<a class="gg-btn gg-primary" href="game.html?resume=1">续前朝</a>'
      + '<a class="gg-btn" href="game.html?new=1">重开新局（回到第一朝）</a>'
      + '<a class="gg-btn" href="scribe.html">先去史馆试笔</a>';
  }else{
    main.href = 'game.html';
    main.textContent = '即位 · 入朝理政';
    $('#gg-save-title').textContent = hist ? '已走完 ' + hist + ' 朝，尚无在途本朝' : '尚无存档，随时可以即位';
    $('#gg-save-detail').textContent = hist
      ? '历代图鉴已记下 ' + hist + ' 朝、' + Object.keys(cx.chars || {}).length + ' 个谥字、'
        + Object.keys(cx.achieved || {}).length + ' 项成就。新的一朝会接着上一朝的遗产受命。'
      : '存档会自动保存在这台设备的浏览器里：关掉页面、刷新、甚至隔天再来，都能接着写。';
    $('#gg-save-actions').innerHTML =
      '<a class="gg-btn gg-primary" href="game.html">开始第一朝</a>'
      + '<a class="gg-btn" href="scribe.html">史官试笔（不必经营一朝）</a>';
  }

  var FLOW = [
    ['受命','上天掷下天命谥号，五朝模板决定起手六维、派系与事件偏好。'],
    ['议政','每年抽两张事件卡；六维、派系好感、谥分与标记同时变化，选项会预告三年后的政策回响。'],
    ['岁末','派系结算、回响兑现、余寿减一。寿数是硬资源，续命往往要拿礼法或民望去换。'],
    ['驾崩','寿终正寝、五种危局或在位中止；右栏实时显示危局达成度，可主动趋近或避开。'],
    ['付史馆','史馆按初政、中期、后期取样六条起居注，逐条直书、曲笔、隐去或移祸，篇幅有限。'],
    ['盖棺','官修、民间、后世三重版本混合成定谥；天命判定给出判词，遗产带入下一朝。']
  ];
  $('#gg-flow').innerHTML = FLOW.map(function(f,i){
    return '<div class="gg-step"><i>第 ' + (i+1) + ' 步</i><b>' + f[0] + '</b><span>' + f[1] + '</span></div>';
  }).join('');

  var pills = (GG.terms || []).slice(0, 10);
  $('#gg-term-pills').innerHTML = pills.map(function(t){
    return '<button class="gg-pill" data-k="' + t.k + '">' + t.k + '</button>';
  }).join('') + '<a class="gg-pill" href="codex.html#terms">全部术语 →</a>';
  Array.prototype.forEach.call(document.querySelectorAll('#gg-term-pills .gg-pill[data-k]'), function(b){
    b.addEventListener('click', function(){ GG.openTerms(b.getAttribute('data-k')); });
  });

  $('#gg-hero-guide').addEventListener('click', function(){ GG.openGuide(); });

  /* 存档导出 / 导入 / 清除 */
  var KEYS = /^(gg-|gaiguan-)/;
  function allKeys(){
    var out = {};
    try{
      for(var i=0;i<localStorage.length;i++){
        var k = localStorage.key(i);
        if(KEYS.test(k)) out[k] = localStorage.getItem(k);
      }
    }catch(e){}
    return out;
  }
  $('#gg-export').addEventListener('click', function(){
    var payload = { app:'盖棺：一字千年', version:2, exported:new Date().toISOString(), data:allKeys() };
    try{
      var blob = new Blob([JSON.stringify(payload,null,2)], {type:'application/json'});
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = '盖棺-存档.json';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function(){ URL.revokeObjectURL(a.href); }, 2000);
      GG.toast('存档已导出，可在另一台设备导入。'); GG.sfx('good');
    }catch(e){ GG.toast('此浏览器不支持导出，可改用截图记录进度。'); }
  });
  $('#gg-import').addEventListener('click', function(){ $('#gg-file').click(); });
  $('#gg-file').addEventListener('change', function(e){
    var f = e.target.files && e.target.files[0]; if(!f) return;
    var rd = new FileReader();
    rd.onload = function(){
      try{
        var d = JSON.parse(rd.result);
        if(!d || d.app !== '盖棺：一字千年' || !d.data) throw new Error('格式不符');
        var n = 0;
        Object.keys(d.data).forEach(function(k){ if(KEYS.test(k)){ GG.write(k, d.data[k]); n++; } });
        GG.toast('已导入 ' + n + ' 项记录，页面即将刷新。'); GG.sfx('good');
        setTimeout(function(){ location.reload(); }, 900);
      }catch(err){ GG.toast('导入失败：请选择本游戏导出的存档文件。'); }
    };
    rd.readAsText(f);
  });
  $('#gg-wipe').addEventListener('click', function(){
    if(!window.confirm('将清除本机所有游戏存档、历代图鉴与成就，且无法恢复。确定继续吗？')) return;
    if(!window.confirm('再确认一次：真的要清空全部进度吗？')) return;
    try{
      var del = [];
      for(var i=0;i<localStorage.length;i++){ var k = localStorage.key(i); if(KEYS.test(k)) del.push(k); }
      del.forEach(function(k){ localStorage.removeItem(k); });
    }catch(e){}
    GG.toast('本机进度已清空。'); setTimeout(function(){ location.reload(); }, 800);
  });
})();
