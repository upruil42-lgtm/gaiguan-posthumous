// 参数扫描：对比不同直书/冲突代价下各策略的结局分布
const fs = require('fs');
const BASE = JSON.parse(fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-史官书写分支树.json', 'utf8'));
const clamp = (v,a,b) => Math.max(a,Math.min(b,v));
const pick = (arr, rnd) => arr[Math.floor(rnd()*arr.length)];

function variant(patch){
  const D = JSON.parse(JSON.stringify(BASE));
  Object.assign(D.initial_resources, patch.init||{});
  Object.assign(D.record_options['直书'], patch.straight||{});
  Object.assign(D.record_options['曲笔'], patch.twist||{});
  Object.assign(D.record_options['隐去'], patch.hide||{});
  Object.assign(D.expect_rules.conflict, patch.conflict||{});
  Object.assign(D.expect_rules.match, patch.match||{});
  Object.assign(D.expect_rules.neutral, patch.neutral||{});
  if(patch.cp) for(const cp of D.checkpoints) for(const k in cp.options) Object.assign(cp.options[k], patch.cp[k]||{});
  if(patch.final) for(const k in D.final_choices.options) Object.assign(D.final_choices.options[k], patch.final[k]||{});
  return D;
}

function simulate(D, policy, rnd, expectOverride){
  const r = D.initial_resources;
  const s = {cred:r.credibility,family:r.family,pressure:r.pressure,truth:r.truth,used:r.used_quota,
             counts:{'直书':0,'曲笔':0,'隐去':0,'移祸':0},idx:0,doneCP:[]};
  let stop=null;
  const apply = d => { for(const k in d) if(k in s) s[k]=clamp(s[k]+d[k],0,100); };
  function record(){
    const e=D.entries[s.idx], expect=expectOverride||e.expect_action;
    const keys=Object.keys(D.record_options).filter(k=>s.used+D.record_options[k].cost<=D.quota);
    let k;
    if(policy==='random') k=pick(keys,rnd);
    else if(policy==='直书优先') k=keys.includes('直书')?'直书':(keys.includes('隐去')?'隐去':keys[0]);
    else if(policy==='曲笔求全') k=keys.includes('曲笔')?'曲笔':(keys.includes('隐去')?'隐去':keys[0]);
    else if(policy==='顺势') k=keys.includes(expect)?expect:(keys.includes('直书')?'直书':keys[0]);
    else if(policy==='五五开'){ const pool=[]; keys.forEach(k2=>{ const w=k2==='直书'?5:k2==='曲笔'?3:k2==='隐去'?2:1; for(let i=0;i<w;i++) pool.push(k2); }); k=pick(pool,rnd); }
    const o=D.record_options[k];
    apply({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.truth,used:o.cost});
    const rr=D.expect_rules;
    if(k===expect) apply(rr.match);
    else if(rr.conflict_pairs.some(p=>p[0]===k&&p[1]===expect)) apply(rr.conflict);
    else apply(rr.neutral);
    s.counts[k]++; s.idx++;
    if(s.family<=0) stop='家'; else if(s.pressure>=100) stop='压';
  }
  for(let i=0;i<D.entries.length;i++){
    if(stop) break;
    record(); if(stop) break;
    const cp=D.checkpoints.find(c=>c.after_entry===s.idx&&!s.doneCP.includes(c.id));
    if(cp){ const keys=Object.keys(cp.options);
      const k = policy==='硬'?keys[0]:policy==='软'?keys[1]:policy==='顺势'?keys[2]:pick(keys,rnd);
      const o=cp.options[k]; apply({cred:o.credibility,family:o.family,pressure:o.pressure}); s.doneCP.push(cp.id);
      if(s.family<=0) stop='家'; else if(s.pressure>=100) stop='压'; }
  }
  if(!stop){ const f=D.final_choices.options, keys=Object.keys(f);
    const k = policy==='硬'?keys[0]:policy==='软'?keys[1]:keys[2]; const o=f[k];
    apply({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.folk_bonus});
    if(s.family<=0) stop='家'; else if(s.pressure>=100) stop='压'; }
  const E=D.endings;
  let end = stop ? E[0] : s.counts['隐去']>=4 ? E[1] : s.cred<=20 ? E[2]
    : s.cred>=70&&s.truth>=8 ? E[4] : s.family>=70&&s.cred<=50 ? E[5] : E[6];
  return {end:end.name,stop,s};
}

function run(D, policy, expectOverride, n=8000){
  const tally={}; const avg={cred:0,family:0,pressure:0,truth:0};
  for(let i=0;i<n;i++){
    const {end,s}=simulate(D,policy,Math.random,expectOverride);
    tally[end]=(tally[end]||0)+1; for(const k in avg) avg[k]+=s[k];
  }
  for(const k in avg) avg[k]=Math.round(avg[k]/n);
  const top = Object.entries(tally).sort((a,b)=>b[1]-a[1]).slice(0,4)
    .map(([k,v])=>k+' '+(v/n*100).toFixed(0)+'%').join('　');
  return top+'　｜压'+avg.pressure+' 家'+avg.family+' 信'+avg.cred;
}

const candidates = {
  'A 当前': {},
  'B 轻调': {init:{family:70,pressure:25}, straight:{family:-4,pressure:4}, twist:{credibility:-6,family:6,pressure:-8}, hide:{credibility:-5,family:1}, conflict:{pressure:6,family:-5}, match:{pressure:-6,family:3}, neutral:{pressure:1}},
  'C 中调': {init:{family:72,pressure:25}, straight:{family:-4,pressure:3}, twist:{credibility:-6,family:6,pressure:-8}, hide:{credibility:-5,family:1}, conflict:{pressure:5,family:-5}, match:{pressure:-6,family:3}, neutral:{pressure:1}},
  'D 再软': {init:{family:75,pressure:25}, straight:{family:-3,pressure:3}, twist:{credibility:-6,family:6,pressure:-8}, hide:{credibility:-5,family:1}, conflict:{pressure:5,family:-4}, match:{pressure:-6,family:3}, neutral:{pressure:1}},
};
for(const [name,patch] of Object.entries(candidates)){
  const D=variant(patch);
  console.log('\n【'+name+'】固定起居注');
  for(const p of ['直书优先','五五开','曲笔求全','random']) console.log('  '+p+'：'+run(D,p));
  console.log('  主循环炀厉灵（期望全隐去）');
  for(const p of ['直书优先','五五开','顺势']) console.log('  '+p+'：'+run(D,p,'隐去'));
}
