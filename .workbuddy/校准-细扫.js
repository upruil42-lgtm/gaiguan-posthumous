// 细扫：以「直书优先」的史祸率与「五五开」的多样性为目标，寻找保留张力的参数
const fs=require('fs');
const BASE=JSON.parse(fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-史官书写分支树.json','utf8'));
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const pick=(a,r)=>a[Math.floor(r()*a.length)];
function variant(p){
  const D=JSON.parse(JSON.stringify(BASE));
  Object.assign(D.initial_resources,p.init||{});
  Object.assign(D.record_options['直书'],p.straight||{});
  Object.assign(D.record_options['曲笔'],p.twist||{});
  Object.assign(D.record_options['隐去'],p.hide||{});
  Object.assign(D.expect_rules.conflict,p.conflict||{});
  Object.assign(D.expect_rules.match,p.match||{});
  Object.assign(D.expect_rules.neutral,p.neutral||{});
  return D;
}
function sim(D,pol,rnd,expectOverride){
  const r=D.initial_resources;
  const s={cred:r.credibility,family:r.family,pressure:r.pressure,truth:r.truth,used:r.used_quota,
    counts:{'直书':0,'曲笔':0,'隐去':0,'移祸':0},idx:0,doneCP:[]};
  let stop=null;
  const ap=d=>{for(const k in d)if(k in s)s[k]=clamp(s[k]+d[k],0,100);};
  function rec(){
    const e=D.entries[s.idx],ex=expectOverride||e.expect_action;
    const keys=Object.keys(D.record_options).filter(k=>s.used+D.record_options[k].cost<=D.quota);
    let k;
    if(pol==='random')k=pick(keys,rnd);
    else if(pol==='直书优先')k=keys.includes('直书')?'直书':(keys.includes('隐去')?'隐去':keys[0]);
    else if(pol==='曲笔求全')k=keys.includes('曲笔')?'曲笔':(keys.includes('隐去')?'隐去':keys[0]);
    else if(pol==='顺势')k=keys.includes(ex)?ex:(keys.includes('直书')?'直书':keys[0]);
    else if(pol==='五五开'){const pool=[];keys.forEach(k2=>{const w=k2==='直书'?5:k2==='曲笔'?3:k2==='隐去'?2:1;for(let i=0;i<w;i++)pool.push(k2);});k=pick(pool,rnd);}
    const o=D.record_options[k];
    ap({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.truth,used:o.cost});
    const rr=D.expect_rules;
    if(k===ex)ap(rr.match); else if(rr.conflict_pairs.some(p=>p[0]===k&&p[1]===ex))ap(rr.conflict); else ap(rr.neutral);
    s.counts[k]++;s.idx++;
    if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';
  }
  for(let i=0;i<D.entries.length;i++){
    if(stop)break; rec(); if(stop)break;
    const cp=D.checkpoints.find(c=>c.after_entry===s.idx&&!s.doneCP.includes(c.id));
    if(cp){const keys=Object.keys(cp.options),k=pick(keys,rnd),o=cp.options[k];
      ap({cred:o.credibility,family:o.family,pressure:o.pressure});s.doneCP.push(cp.id);
      if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';}
  }
  if(!stop){const f=D.final_choices.options,keys=Object.keys(f),o=f[pick(keys,rnd)];
    ap({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.folk_bonus});
    if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';}
  const E=D.endings;
  const end=stop?E[0]:s.counts['隐去']>=4?E[1]:s.cred<=20?E[2]:s.cred>=70&&s.truth>=8?E[4]:s.family>=70&&s.cred<=50?E[5]:E[6];
  return {end:end.name,stop,s};
}
function rate(D,pol,ex,n=4000,target){
  let hit=0,ends={};
  for(let i=0;i<n;i++){const o=sim(D,pol,Math.random,ex);ends[o.end]=(ends[o.end]||0)+1;if(o.end===target)hit++;}
  return {p:(hit/n*100).toFixed(0),ends};
}
const base={init:{family:65,pressure:28},straight:{family:-5,pressure:5},twist:{credibility:-6,family:6,pressure:-8},hide:{credibility:-5,family:1},conflict:{pressure:9,family:-6},match:{pressure:-6,family:3},neutral:{pressure:1}};
const grid=[];
for(const cp of [7,9,11]) for(const sf of [-4,-5,-6]) for(const initF of [60,65,70])
  grid.push({name:`冲突压+${cp} 直书家${sf} 初家${initF}`,patch:{...base,init:{...base.init,family:initF},straight:{...base.straight,family:sf},conflict:{...base.conflict,pressure:cp}}});
for(const g of grid){
  const D=variant(g.patch);
  const a=rate(D,'直书优先',null,3000,'史祸');
  const b=rate(D,'直书优先','隐去',3000,'史祸');
  const c=rate(D,'五五开',null,3000,'史祸');
  const d=rate(D,'五五开','隐去',3000,'史祸');
  const e=rate(D,'曲笔求全',null,2000,'曲笔求全');
  console.log(g.name.padEnd(24)+` 固定直书死 ${a.p}% · 炀局直书死 ${b.p}% · 五五开死 ${c.p}/${d.p}% · 曲笔求全 ${e.p}%`);
}
