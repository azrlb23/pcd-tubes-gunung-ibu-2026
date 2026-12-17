(function(){
const PH=1123,M=44;
document.querySelectorAll('section,dl').forEach(e=>e.replaceWith(...e.childNodes));
const body=document.body; let page=0;
const top=()=>page*PH+M, limit=()=>(page+1)*PH-M;
const aT=e=>e.getBoundingClientRect().top+scrollY, aB=e=>e.getBoundingClientRect().bottom+scrollY;
function brk(el){page++;const sp=document.createElement('div');el.parentNode.insertBefore(sp,el);sp.style.height=Math.max(0,top()-aT(el))+'px';}
let units=[...body.children];
for(let i=0;i<units.length;i++){
  const el=units[i]; let guard=0;
  if(el.matches('h2.baru') && aT(el)>top()+1) brk(el);
  if(/^H[23]$/.test(el.tagName)){
    const nx=units[i+1];
    if(nx){ const need=nx.matches('table.code')?70:Math.min(aB(nx)-aT(nx),44);
      if(aB(el)+need>limit() && aT(el)>top()+1) brk(el); }
    continue;
  }
  if(el.matches('table.code') && el.nextElementSibling && el.nextElementSibling.classList.contains('blk')){
    const nx=el.nextElementSibling; if(aB(el)+Math.min(aB(nx)-aT(nx),70)>limit() && aB(el)<=limit() && aT(el)>top()+1) brk(el);
  }
  while(aB(el)>limit() && guard++<6){
    if(el.matches('table.code')){
      const rows=[...el.querySelectorAll('tr')]; const j=rows.findIndex(r=>aB(r)>limit());
      if(j>=3){const nt=el.cloneNode(false);const tb=document.createElement('tbody');nt.appendChild(tb);rows.slice(j).forEach(r=>tb.appendChild(r));el.after(nt);units.splice(i+1,0,nt);break;}
    }
    if(aT(el)<=top()+1) break;
    brk(el);
  }
}
const total=Math.ceil((Math.max(aB(body.lastElementChild)))/PH);
for(let p=0;p<total;p++){const f=document.createElement('div');f.textContent=document.title+'   —   hal '+(p+1);f.style.cssText='position:absolute;left:48px;top:'+(p*PH+PH-30)+'px;font:10px -apple-system,sans-serif;color:#8a94a6';document.body.appendChild(f);}
document.documentElement.style.height=(total*PH)+'px';
return total;
})()
