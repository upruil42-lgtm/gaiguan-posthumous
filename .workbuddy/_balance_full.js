// 端到端：从主循环开局随机决策，统计史官阶段结局分布
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html','utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const POL=process.env.POL||'random';
const els={};
function El(id){const e={id,textContent:'',style:{},children:[],disabled:false,onclick:null,
  classList:{_s:new Set(id&&id.startsWith('s-')?['screen']:[]),add(x){this._s.add(x)},remove(x){this._s.delete(x)},contains(x){return this._s.has(x)}},appendChild(c){this.children.push(c)}};
  let h='';Object.defineProperty(e,'innerHTML',{get(){return h},set(v){h=v;if(v==='')e.children=[];}});return e;}
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result','s-ending','s-endlist'].forEach(id=>els[id]=El(id));
const doc={querySelector(s){const id=s.replace('#','');if(!els[id])els[id]=El(id);return els[id]},
  querySelectorAll(s){return s==='.screen'?Object.values(els).filter(e=>e.classList.contains('screen')):[]},createElement(){return El('button')}};
global.document=doc;
const ctx={document:doc,Math,Object,Array,String,Number,JSON,console};
vm.createContext(ctx);vm.runInContext(script,ctx);
const active=()=>Object.values(els).find(e=>e.classList.contains('active')&&e.classList.contains('screen'));
function click(id){
  const box=els[id],opts=box.children.filter(c=>!c.disabled&&c.onclick);
  if(!opts.length)throw new Error('no option '+id);
  let b=opts[0];
  if(POL==='random'||POL==='scribe-straight'||POL==='straight-rest-random')b=opts[Math.floor(Math.random()*opts.length)];
  if((POL==='scribe-straight'||POL==='straight-rest-random')&&id==='s-options')
    b=opts.find(x=>x.innerHTML.indexOf('<b>直书</b>')>=0)||b;
  b.onclick();
}
const N=+(process.env.N||300),tally={};
for(let g=0;g<N;g++){
  vm.runInContext("G={dynasty:1,target:'"+(process.env.TARGET||'孝武')+"',legacy:{},legacyName:'无'}; newDynasty();",ctx);
  for(let step=0;step<400;step++){
    const a=active();if(!a)throw new Error('no screen');
    const id=a.id;
    if(id==='s-ending')break;
    if(id==='s-intro')doc.querySelector('#btn-start').onclick();
    else if(id==='s-play')click('play-options');
    else if(id==='s-yearend')doc.querySelector('#btn-nextyear').onclick();
    else if(id==='s-death')doc.querySelector('#btn-scribe').onclick();
    else if(id==='s-entry')click('s-options');
    else if(id==='s-cp')click('cp-options');
    else if(id==='s-final')click('fin-options');
    else if(id==='s-scribe-result')doc.querySelector('#btn-showending').onclick();
    else throw new Error('unexpected '+id);
  }
  const name=els['end-scribe'].textContent||'无';
  tally[name]=(tally[name]||0)+1;
  if(process.env.DEBUG)console.log('  本局:',name,'｜ 笔法:',vm.runInContext('JSON.stringify(S.scribe&&S.scribe.counts)',ctx),'｜ 可信度:',vm.runInContext('S.scribe&&S.scribe.cred',ctx),'｜ 真相:',vm.runInContext('S.scribe&&S.scribe.truth',ctx),'｜ 篇幅:',vm.runInContext('S.scribe&&S.scribe.used',ctx));
  if(process.env.DEBUG&&g<5){const sb=vm.runInContext('S.scribe',ctx);console.log('DEBUG',g,name,vm.runInContext('G.target',ctx),sb&&{cred:sb.cred,family:sb.family,pressure:sb.pressure,counts:sb.counts});}
}
console.log(POL,'共',N,'局：',Object.entries(tally).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+(v/N*100).toFixed(1)+'%').join('　'));
