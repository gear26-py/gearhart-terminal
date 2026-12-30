/* SEC financial statement viewer. Reads a normalized, pre-published JSON file. */
(function(){'use strict';
 const $=id=>document.getElementById(id);
 const USD_BILLION=1e9;
 const fmtBillions=v=>v===null||v===undefined||!Number.isFinite(Number(v))?'—':'$'+(Number(v)/USD_BILLION).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+'B';
 const fmtPct=v=>v===null||v===undefined||!Number.isFinite(Number(v))?'—':Number(v).toFixed(1)+'%';
 const text=(tag,value,cls)=>{const e=document.createElement(tag);e.textContent=value??'—';if(cls)e.className=cls;return e;};
 function table(headers,rows){const t=text('table','', 'gt-table gt-financial-table');const h=document.createElement('thead'),hr=document.createElement('tr');headers.forEach(x=>hr.append(text('th',x)));h.append(hr);const b=document.createElement('tbody');rows.forEach(row=>{const r=document.createElement('tr');row.forEach((v,i)=>r.append(text('td',v,i===0?'':'gt-num')));b.append(r);});t.append(h,b);return t;}
 function annualRows(data){return (data.annual||[]).slice(-6).reverse().map(r=>[
   r.period_end,fmtBillions(r.revenue),fmtBillions(r.gross_profit),fmtPct(r.gross_margin_pct),fmtBillions(r.operating_income),fmtBillions(r.net_income),fmtBillions(r.operating_cash_flow),fmtBillions(r.capital_expenditures),fmtBillions(r.free_cash_flow)
 ]);}
 function quarterlyRows(data){return (data.quarterly||[]).slice(-8).reverse().map(r=>[
   r.period_end,fmtBillions(r.revenue),fmtPct(r.gross_margin_pct),fmtBillions(r.operating_income),fmtBillions(r.net_income),fmtBillions(r.operating_cash_flow),fmtBillions(r.capital_expenditures),fmtBillions(r.free_cash_flow),r.filed||'—'
 ]);}
 function renderBalance(data){const b=data.latest_balance_sheet||{};const rows=[
  ['Assets',fmtBillions(b.assets)],['Liabilities',fmtBillions(b.liabilities)],['Shareholders equity',fmtBillions(b.equity)],['Cash and equivalents',fmtBillions(b.cash)],['Inventory',fmtBillions(b.inventory)],['Current debt',fmtBillions(b.current_debt)],['Long-term debt',fmtBillions(b.long_term_debt)],['Total mapped debt',fmtBillions(b.total_debt)],['Net debt (debt less cash)',fmtBillions(b.net_debt)]
 ];return table(['Metric','Latest value'],rows);}
 function status(message,kind){const box=$('gt-financial-status');box.className='gt-block gt-financial-status '+(kind||'warn');box.textContent=message;}
 async function load(ticker){
   status('Loading normalized SEC financial data for '+ticker+'…','');
   $('gt-financial-kpis').replaceChildren();$('gt-financial-annual').replaceChildren();$('gt-financial-quarterly').replaceChildren();$('gt-financial-balance').replaceChildren();
   try{
     const response=await fetch('data/financials/'+encodeURIComponent(ticker)+'.json',{cache:'no-store'});
     if(!response.ok)throw new Error(response.status===404?'No published financial dataset exists yet. The SEC refresh workflow must run successfully first.':'Dataset request failed (HTTP '+response.status+').');
     const data=await response.json();
     if(data.ticker!==ticker)throw new Error('Ticker in dataset does not match selected company.');
     const latest=(data.quarterly||[]).slice(-1)[0]||(data.annual||[]).slice(-1)[0]||{};
     const balance=data.latest_balance_sheet||{};
     const kpis=[['Latest revenue',fmtBillions(latest.revenue)],['Gross margin',fmtPct(latest.gross_margin_pct)],['Operating income',fmtBillions(latest.operating_income)],['Free cash flow',fmtBillions(latest.free_cash_flow)]];
     kpis.forEach(([a,b])=>{const k=text('div','','gt-kpi');k.append(text('span',a),text('strong',b));$('gt-financial-kpis').append(k);});
     $('gt-financial-annual').append(table(['Period end','Revenue','Gross profit','Gross margin','Operating income','Net income','Operating cash flow','Capex','FCF'],annualRows(data)));
     $('gt-financial-quarterly').append(table(['Period end','Revenue','Gross margin','Operating income','Net income','Operating cash flow','Capex','FCF','Filed'],quarterlyRows(data)));
     $('gt-financial-balance').append(renderBalance(data));
     const coverage=(data.annual||[]).length+' annual periods; '+(data.quarterly||[]).length+' reported quarters';
     status('Loaded '+data.company_name+' ('+ticker+'). '+coverage+'. SEC data retrieved '+(data.retrieved_at_utc||'date unavailable')+'. Last balance-sheet date: '+(balance.period_end||'unavailable')+'.','ok');
   }catch(err){status(err.message+' Data is not fabricated or filled with zeroes.','warn');}
 }
 function init(){const select=$('gt-financial-company');if(!select)return;select.addEventListener('change',()=>load(select.value));load(select.value||'MU');}
 globalThis.GTFinancials={init,load};
})();
