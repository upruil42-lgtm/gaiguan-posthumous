// 史官书写阶段数值校准：不依赖浏览器，直接按 JSON 规则模拟大量对局
const fs = require('fs');
const DATA = JSON.parse(fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-史官书写分支树.json', 'utf8'));
const clamp = (v,a,b) => Math.max(a,Math.min(b,v));
const pick = (arr, rnd) => arr[Math.floor(rnd()*arr.length)];

function simulate(policy, rnd, expectOverride) {
  const r = DATA.initial_resources;
  let s = {cred:r.credibility, family:r.family, pressure:r.pressure, truth:r.truth, used:r.used_quota,
           counts:{'直书':0,'曲笔':0,'隐去':0,'移祸':0}, idx:0, doneCP:[]};
  let stop = null;
  const apply = d => { for(const k in d) if(k in s) s[k]=clamp(s[k]+d[k],0,100); };
  function record(){
    const e = DATA.entries[s.idx];
    const expect = expectOverride || e.expect_action;
    const keys = Object.keys(DATA.record_options).filter(k => s.used+DATA.record_options[k].cost<=DATA.quota);
    let k;
    if(policy==='random') k = pick(keys, rnd);
    else if(policy==='直书优先') k = keys.includes('直书') ? '直书' : (keys.includes('隐去')?'隐去':keys[0]);
    else if(policy==='曲笔求全') k = keys.includes('曲笔') ? '曲笔' : (keys.includes('隐去')?'隐去':keys[0]);
    else if(policy==='顺势') k = keys.includes(expect) ? expect : (keys.includes('直书')?'直书':keys[0]);
    else if(policy==='五五开') { const pool=[]; keys.forEach(k2=>{ const w=k2==='直书'?5:k2==='曲笔'?3:k2==='隐去'?2:1; for(let i=0;i<w;i++) pool.push(k2); }); k=pick(pool,rnd); }
    const o = DATA.record_options[k];
    apply({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.truth,used:o.cost});
    const rr = DATA.expect_rules;
    if(k===expect) apply(rr.match);
    else if(rr.conflict_pairs.some(p=>p[0]===k&&p[1]===expect)) apply(rr.conflict);
    else apply(rr.neutral);
    s.counts[k]++; s.idx++;
    if(s.family<=0) stop='家族归零'; else if(s.pressure>=100) stop='压力满值';
  }
  function checkpoint(cp){
    const keys = Object.keys(cp.options);
    const k = policy==='硬' ? keys[0] : policy==='软' ? keys[1] : policy==='顺势' ? keys[2] : pick(keys, rnd);
    const o = cp.options[k];
    apply({cred:o.credibility,family:o.family,pressure:o.pressure});
    s.doneCP.push(cp.id);
    if(s.family<=0) stop='家族归零'; else if(s.pressure>=100) stop='压力满值';
  }
  for(let i=0;i<DATA.entries.length;i++){
    if(stop) break;
    record(); if(stop) break;
    const cp = DATA.checkpoints.find(c=>c.after_entry===s.idx && !s.doneCP.includes(c.id));
    if(cp) checkpoint(cp);
  }
  if(!stop){
    const fo = DATA.final_choices.options;
    const fk = policy==='硬' ? Object.keys(fo)[0] : policy==='软' ? Object.keys(fo)[1] : Object.keys(fo)[2];
    const o = fo[fk];
    apply({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.folk_bonus});
    if(s.family<=0) stop='家族归零'; else if(s.pressure>=100) stop='压力满值';
  }
  const E = DATA.endings;
  let end;
  if(stop) end=E[0];
  else if(s.counts['隐去']>=4) end=E[1];
  else if(s.cred<=20) end=E[2];
  else if(s.cred>=70 && s.truth>=8) end=E[4];
  else if(s.family>=70 && s.cred<=50) end=E[5];
  else end=E[6];
  return {end:end.name, stop, s};
}

function run(policy, n=5000, expectOverride){
  const rnd = Math.random;
  const tally = {}, triggers = {};
  const avg = {cred:0,family:0,pressure:0,truth:0};
  for(let i=0;i<n;i++){
    const {end, stop, s} = simulate(policy, rnd, expectOverride);
    tally[end]=(tally[end]||0)+1;
    if(stop) triggers[stop]=(triggers[stop]||0)+1;
    for(const k in avg) avg[k]+=s[k];
  }
  for(const k in avg) avg[k]=Math.round(avg[k]/n);
  const pct = o => Object.fromEntries(Object.entries(o).sort((a,b)=>b[1]-a[1]).map(([k,v])=>[k,(v/n*100).toFixed(1)+'%']));
  return {结局:pct(tally), 中止触发:pct(triggers), 均值:avg};
}

console.log('=== 独立史官原型（六条固定起居注）===');
for(const policy of ['random','五五开','直书优先','曲笔求全','顺势']){
  console.log(policy, JSON.stringify(run(policy)));
}
console.log('\n=== 主循环常见情形：新君期望全为「隐去」（目标为炀/厉/灵）===');
for(const policy of ['random','五五开','直书优先','曲笔求全','顺势']){
  console.log(policy, JSON.stringify(run(policy, 5000, '隐去')));
}
