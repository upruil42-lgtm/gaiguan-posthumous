/* 史官书写共享引擎 v2.0
   由 生成主循环原型.py 与 生成史官分支树文档.py 注入两份原型。
   规则（资源、篇幅、新君期望、检查点、结局、三重版本混合）只此一份实现。 */
var Scribe = (function () {
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var KEYS = ['直书', '曲笔', '隐去', '移祸'];
  var compoundRules = null;
  var officeMap = null, officeRE = null;

  /* 官署称谓按朝代替换：西汉不得出现太常寺、起居郎、户部等后世机构。 */
  function setOffices(map) {
    officeMap = map || null;
    var keys = officeMap ? Object.keys(officeMap).sort(function (a, b) { return b.length - a.length; }) : [];
    if (!keys.length) { officeRE = null; return; }
    var esc = function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
    officeRE = new RegExp(keys.map(esc).join('|'), 'g');
  }
  function localize(s) {
    if (!officeRE || typeof s !== 'string') return s;
    return s.replace(officeRE, function (k) { return officeMap[k] || k; });
  }

  /* 双字谥组合规则由主循环注入（独立小游戏不注入，沿用原始取字以保持校准基线）。 */
  function configure(rules) { compoundRules = rules || null; }
  function compound(scores) {
    if (!compoundRules) return scores;
    var bad = compoundRules.bad_chars || [], grades = compoundRules.grades || {}, out = {};
    var keys = Object.keys(scores || {}).filter(function (k) { return scores[k] > 0; });
    var bads = keys.filter(function (k) { return bad.indexOf(k) >= 0; })
      .sort(function (a, b) { return scores[b] - scores[a] || a.localeCompare(b); });
    if (bads.length) {
      var top = Math.max.apply(null, keys.map(function (k) { return scores[k]; }));
      if (scores[bads[0]] >= top) { out[bads[0]] = scores[bads[0]]; return out; }
      keys = keys.filter(function (k) { return bad.indexOf(k) < 0; });
    }
    var order = compoundRules.order || ['上谥', '中谥', '下谥'];
    keys.sort(function (a, b) {
      var ga = order.indexOf(grades[a] || '中谥'), gb = order.indexOf(grades[b] || '中谥');
      return ga - gb || scores[b] - scores[a] || a.localeCompare(b);
    });
    keys.slice(0, 2).forEach(function (k) { out[k] = scores[k]; });
    return out;
  }

  function topCharsRaw(scores) {
    return Object.keys(scores || {}).filter(function (k) { return scores[k] > 0; })
      .sort(function (a, b) { return scores[b] - scores[a] || a.localeCompare(b); })
      .slice(0, 2).join('') || '无可称';
  }
  function topChars(scores) { return topCharsRaw(compound(scores)); }
  function scoreText(scores) {
    return Object.keys(scores || {}).filter(function (k) { return scores[k] > 0; })
      .sort(function (a, b) { return scores[b] - scores[a]; })
      .map(function (k) { return k + scores[k]; }).join(' · ') || '无';
  }

  function create(data, entries, baseScores) {
    var r = data.initial_resources, counts = {};
    KEYS.forEach(function (k) { counts[k] = 0; });
    return {
      cred: r.credibility, family: r.family, pressure: r.pressure, truth: r.truth,
      used: r.used_quota, quota: data.quota, idx: 0, doneCP: [], counts: counts,
      entries: entries || data.entries, official: Object.assign({}, baseScores || {}),
      folk: {}, log: [], bonus: 0, ending: null, blended: null, weight: 0
    };
  }

  function apply(s, d) {
    Object.keys(d || {}).forEach(function (k) {
      if (k === 'used' || k === 'truth') { s[k] += d[k]; }
      else if (k === 'cred' || k === 'family' || k === 'pressure') { s[k] = clamp(s[k] + d[k], 0, 100); }
    });
  }
  function merge(target, src) {
    Object.keys(src || {}).forEach(function (k) { target[k] = (target[k] || 0) + src[k]; });
  }

  function judge(s, data) {
    var E = data.endings;
    if (s.family <= 0 || s.pressure >= 100) return E[0];
    if (s.counts['隐去'] >= 4) return E[1];
    if (s.cred <= 20) return E[2];
    if (topCharsRaw(s.official) !== topCharsRaw(s.folk) && s.cred < 50) return E[3];
    if (s.cred >= 70 && s.truth >= 8) return E[4];
    if (s.family >= 70 && s.cred <= 50) return E[5];
    return E[6];
  }

  function settle(s, data) {
    if (s.ending) return;
    s.ending = judge(s, data);
    var w = clamp((s.cred >= 60 ? 0.7 : 0.3) - (s.bonus > 0 ? 0.15 : 0), 0.1, 0.9);
    var keys = Object.keys(s.official).concat(Object.keys(s.folk).filter(function (k) { return !(k in s.official); }));
    var blended = {};
    keys.forEach(function (k) {
      blended[k] = Math.round((s.official[k] || 0) * w + (s.folk[k] || 0) * (1 - w));
    });
    s.blended = blended; s.weight = w;
  }

  function next(s, data) {
    if (s.family <= 0 || s.pressure >= 100) { settle(s, data); return { kind: 'result' }; }
    var cp = (data.checkpoints || []).find(function (c) {
      return c.after_entry === s.idx && s.doneCP.indexOf(c.id) < 0;
    });
    if (cp) return { kind: 'checkpoint', cp: cp };
    if (s.idx >= s.entries.length) return { kind: 'final' };
    return { kind: 'entry' };
  }

  function choose(s, data, k) {
    var e = s.entries[s.idx], o = data.record_options[k];
    if (!e || !o || s.used + o.cost > s.quota) return { ok: false, step: next(s, data) };
    apply(s, { cred: o.credibility, family: o.family, pressure: o.pressure, truth: o.truth, used: o.cost });
    var r = data.expect_rules;
    if (k === e.expect_action) apply(s, r.match);
    else if ((r.conflict_pairs || []).some(function (p) { return p[0] === k && p[1] === e.expect_action; })) apply(s, r.conflict);
    else apply(s, r.neutral);
    merge(s.official, e.options[k].official);
    merge(s.folk, e.truth_score || {});
    s.counts[k] = (s.counts[k] || 0) + 1;
    s.log.push((e.flag_entry ? '大事专条 · ' : '') + localize(e.title) + '：' + k + '。' + localize(e.options[k].text || ''));
    s.idx++;
    return { ok: true, step: next(s, data) };
  }

  function checkpoint(s, data, cp, k) {
    var o = cp.options[k];
    apply(s, { cred: o.credibility, family: o.family, pressure: o.pressure });
    s.doneCP.push(cp.id); s.log.push(cp.title + '：' + k + '。');
    return next(s, data);
  }

  function final(s, data, k) {
    var o = data.final_choices.options[k];
    apply(s, { cred: o.credibility, family: o.family, pressure: o.pressure, truth: o.folk_bonus || 0 });
    s.bonus = o.folk_bonus || 0;
    s.log.push(data.final_choices.title + '：' + k + '。');
    settle(s, data);
    return { kind: 'result' };
  }

  function result(s) {
    return { ending: s.ending, blended: s.blended, weight: s.weight,
             official: s.official, folk: s.folk, cred: s.cred, family: s.family,
             pressure: s.pressure, truth: s.truth, used: s.used, counts: s.counts };
  }

  return { create: create, choose: choose, checkpoint: checkpoint, final: final,
           next: next, settle: settle, result: result, judge: judge, apply: apply,
           configure: configure, setOffices: setOffices, localize: localize,
           compound: compound, topCharsRaw: topCharsRaw,
           topChars: topChars, scoreText: scoreText, KEYS: KEYS };
})();
