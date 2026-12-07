// 终选参数 P1 的全策略验证
const fs=require('fs');
const BASE=JSON.parse(fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-史官书写分支树.json','utf8'));
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const pick=(a,r)=>a[Math.floor(r()*a.length)];
const P=JSON.parse(JSON.stringify(BASE));
Object.assign(P.initial_resources,{family:65,pressure:28});
Object.assign(P.record_options['直书'],{family:-5,pressure:5});
Object.assign(P.record_options['曲笔'],{credibility:-6,family:6,pressure:-8});
Object.assign(P.record_options['隐去'],{credibility:-5,family:1});
Object.assign(P.expect_rules.conflict,{pressure:8,family:-6});
Object.assign(P.expect_rules.match,{pressure:-6,family:3});
Object.assign(P.expect_rules.neutral,{pressure:1});
function sim(pol,rnd,ex){
  const r=P.initial_resources;
  const s={cred:r.credibility,family:r.family,pressure:r.pressure,truth:r.truth,used:r.used_quota,
    counts:{'直书':0,'曲笔':0,'隐去':0,'移祸':0},idx:0,doneCP:[]};
  let stop=null;
  const ap=d=>{for(const k in d)if(k in s)s[k]=clamp(s[k]+d[k],0,100);};
  function rec(){
    const e=P.entries[s.idx],want=ex||e.expect_action;
    const keys=Object.keys(P.record_options).filter(k=>s.used+P.record_options[k].cost<=P.quota);
    let k;
    if(pol==='直书优先')k=keys.includes('直书')?'直书':'隐去';
    else if(pol==='四直一隐')k=s.counts['直书']<4?'直书':'隐去';
    else if(pol==='曲笔求全')k=keys.includes('曲笔')?'曲笔':'隐去';
    else if(pol==='顺势')k=keys.includes(want)?want:(keys.includes('直书')?'直书':keys[0]);
    else if(pol==='五五开'){const pool=[];keys.forEach(k2=>{const w=k2==='直书'?5:k2==='曲笔'?3:k2==='隐去'?2:1;for(let i=0;i<w;i++)pool.push(k2);});k=pick(pool,rnd);}
    else k=pick(keys,rnd);
    const o=P.record_options[k];
    ap({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.truth,used:o.cost});
    const rr=P.expect_rules;
    if(k===want)ap(rr.match);else if(rr.conflict_pairs.some(p=>p[0]===k&&p[1]===want))ap(rr.conflict);else ap(rr.neutral);
    s.counts[k]++;s.idx++;
    if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';
  }
  for(let i=0;i<P.entries.length;i++){
    if(stop)break;rec();if(stop)break;
    const cp=P.checkpoints.find(c=>c.after_entry===s.idx&&!s.doneCP.includes(c.id));
    if(cp){const keys=Object.keys(cp.options),k=pick(keys,rnd),o=cp.options[k];
      ap({cred:o.credibility,family:o.family,pressure:o.pressure});s.doneCP.push(cp.id);
      if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';}
  }
  if(!stop){const f=P.final_choices.options,keys=Object.keys(f),o=f[pick(keys,rnd)];
    ap({cred:o.credibility,family:o.family,pressure:o.pressure,truth:o.folk_bonus});
    if(s.family<=0)stop='家';else if(s.pressure>=100)stop='压';}
  const E=P.endings;
  const end=stop?E[0]:s.counts['隐去']>=4?E[1]:s.cred<=20?E[2]:s.cred>=70&&s.truth>=8?E[4]:s.family>=70&&s.cred<=50?E[5]:E[6];
  return {end:end.name,stop,s};
}
function run(pol,ex){
  const n=10000,tally={},trig={},avg={cred:0,family:0,pressure:0,truth:0};
  for(let i=0;i<n;i++){const o=sim(pol,Math.random,ex);tally[o.end]=(tally[o.end]||0)+1;if(o.stop)trig[o.stop]=(trig[o.stop]||0)+1;for(const k in avg)avg[k]+=o.s[k];}
  for(const k in avg)avg[k]=Math.round(avg[k]/n);
  const pct=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+(v/n*100).toFixed(0)+'%').join('　');
  return pct(tally)+'　｜中止：'+(pct(trig)||'无')+'　｜压'+avg.pressure+' 家'+avg.family+' 信'+avg.cred+' 真'+avg.truth;
}
for(const [label,ex] of [['固定起居注',null],['炀厉灵局（期望全隐去）','隐去']]){
  console.log('\n=== '+label+' ===');
  for(const pol of ['直书优先','四直一隐','五五开','random','曲笔求全','顺势']) console.log(pol+'：'+run(pol,ex));
}
