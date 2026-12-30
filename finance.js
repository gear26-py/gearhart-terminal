/* Gearhart Terminal: pure financial calculations, no network or storage. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.GTFinance=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
const finite=(x)=>typeof x==='number'&&Number.isFinite(x);
function portfolio(rows){
 if(!Array.isArray(rows))throw Error('Holdings must be an array.');
 let cost=0,value=0,markedCost=0,unpriced=0,active=0;
 const positions=rows.map(r=>{const q=r.shares,b=r.basis,p=r.price;
 if(!finite(q)||q<0||!finite(b)||b<0||(p!==null&&(!finite(p)||p<0)))throw Error('Invalid holding.');
 const c=q*b,v=p===null&&q>0?null:q*(p??0);cost+=c;if(q>0)active++;if(v===null)unpriced++;else{value+=v;markedCost+=c;}
 return {...r,cost:c,value:v,pnl:v===null?null:v-c};});
 const complete=unpriced===0;return {positions:positions.map(r=>({...r,weight:complete&&value>0?r.value/value*100:null})),cost,value:complete?value:null,pnl:complete?value-cost:null,returnPct:complete&&cost>0?(value/cost-1)*100:null,markedValue:value,markedCost,unpriced,active};
}
function dcf(a){
 const {fcf,growth,wacc,terminal,cash,debt,shares,years}=a;
 if(![fcf,growth,wacc,terminal,cash,debt,shares,years].every(finite)||fcf<=0||growth<=-1||terminal<=-1||wacc<=0||wacc<=terminal||cash<0||debt<0||shares<=0||!Number.isInteger(years)||years<1||years>20)throw Error('Use positive base FCFF, WACC above terminal growth, positive shares and 1–20 years.');
 let flow=fcf,pv=0;const forecast=[];for(let y=1;y<=years;y++){flow*=1+growth;const discounted=flow/(1+wacc)**y;pv+=discounted;forecast.push({year:y,flow,pv:discounted});}
 const terminalValue=flow*(1+terminal)/(wacc-terminal),terminalPV=terminalValue/(1+wacc)**years,enterprise=pv+terminalPV,equity=enterprise+cash-debt,perShare=equity/shares;
 if(![enterprise,equity,perShare].every(finite))throw Error('Inputs exceed calculation limits.');return {forecast,terminalValue,terminalPV,enterprise,equity,perShare,terminalShare:terminalPV/enterprise};
}
function score(values,weights){if(values.length!==weights.length||!weights.length||weights.some(w=>!finite(w)||w<0)||values.some(v=>v!==null&&(!Number.isInteger(v)||v<1||v>5)))throw Error('Use ratings 1–5 or blank and nonnegative weights.');const total=weights.reduce((a,b)=>a+b,0);if(total<=0)throw Error('At least one weight must be positive.');const covered=weights.reduce((a,w,i)=>a+(values[i]===null?0:w),0);return {coverage:covered/total*100,score:covered===total?weights.reduce((a,w,i)=>a+w*(values[i]??0)/5,0)/total*100:null};}
return {portfolio,dcf,score};});
