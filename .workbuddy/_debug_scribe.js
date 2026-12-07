const fs=require('fs'),vm=require('vm');
let script=fs.readFileSync('C:/Users/18531/Desktop/朝代/盖棺-主循环原型.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
script=script.replace('function sChoose(k){',"function sChoose(k){ console.log('  落笔',k,'期望',S.scribe.entries[S.scribe.idx].expect_action,'前压',S.scribe.pressure,'前家',S.scribe.family);");
script=script.replace('function sApply(d){',"function sApply(d){ console.log('    delta',JSON.stringify(d));");
const els={};
function El(id){return{id,textContent:'',innerHTML:'',style:{},children:[],disabled:false,onclick:null,classList:{_s:new Set(id.startsWith('s-')?['screen']:[]),add(x){this._s.add(x)},remove(x){this._s.delete(x)},contains(x){return this._s.has(x)}},appendChild(c){this.children.push(c)}};}
['s-intro','s-play','s-yearend','s-death','s-entry','s-cp','s-final','s-scribe-result','s-ending','s-endlist'].forEach(id=>els[id]=El(id));
const doc={querySelector(s){const id=s.replace('#','');if(!els[id])els[id]=El(id);return els[id]},querySelectorAll(s){return s==='.screen'?Object.values(els).filter(e=>e.classList.contains('screen')):[]},createElement(){return El('button')}};
const ctx={document:doc,Math,Object,Array,String,Number,JSON,console};vm.createContext(ctx);vm.runInContext(script,ctx);
global.document=doc;
const active=()=>Object.values(els).find(e=>e.classList.contains('active')&&e.classList.contains('screen'));
for(let step=0;step<400;step++){
  const id=active().id;if(id==='s-ending')break;
  if(id==='s-intro')doc.querySelector('#btn-start').onclick();
  else if(id==='s-play')els['play-options'].children[0].onclick();
  else if(id==='s-yearend')doc.querySelector('#btn-nextyear').onclick();
  else if(id==='s-death')doc.querySelector('#btn-scribe').onclick();
  else if(id==='s-entry')els['s-options'].children.find(c=>!c.disabled&&c.onclick).onclick();
  else if(id==='s-cp')els['cp-options'].children[0].onclick();
  else if(id==='s-final')els['fin-options'].children[0].onclick();
  else if(id==='s-scribe-result')doc.querySelector('#btn-showending').onclick();
}
