'use strict';
let selected=null,csrf=null,data=null;
const $=id=>document.getElementById(id);
async function refresh(){try{let r=await fetch('/api/staff');if(!r.ok)throw Error();data=await r.json();csrf=data.csrf;$('stats').textContent='FAQ enquiries: '+data.stats.total+' · Matched: '+data.stats.matched;$('tickets').replaceChildren();for(let t of data.tickets){let b=document.createElement('button');b.type='button';b.className='secondary';b.textContent='Ticket '+t.id;b.onclick=()=>{selected=t.id;display()};$('tickets').append(b)}display()}catch{$('stats').textContent='Unable to load staff data. Check your session.'}}
function display(){$('thread').replaceChildren();if(!selected){$('thread').textContent='Select a ticket to see its messages.';return}for(let m of data.threads[selected]||[]){let p=document.createElement('p');p.textContent=m.role+': '+m.message;$('thread').append(p)}}
$('reply').onsubmit=async e=>{e.preventDefault();if(!selected){alert('Select a ticket first');return}let r=await fetch('/api/staff',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':csrf},body:JSON.stringify({ticket:selected,message:$('message').value})});if(r.ok){$('message').value='';refresh()}else alert('Reply failed')};
$('logout').onclick=async()=>{await fetch('/api/staff',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':csrf},body:JSON.stringify({logout:true})});location.reload()};
refresh();setInterval(refresh,2500);
