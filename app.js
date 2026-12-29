'use strict';
// Café Gulmohar. One small state object drives both sides: what the customer sees and what the owner sees.
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),rs=n=>'₹'+Math.round(n).toLocaleString('en-IN'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let seeing=false,tray={};
// name, price, note, tags, what one serving uses, words that match it
const MENU=[
['Filter coffee',90,'Strong, frothy, in a steel tumbler',['veg','jain'],{milk:.12,beans:.015},/filter\s*(coffee|kaapi)|\bkaapi/],
['Cold coffee',180,'Blended with ice cream',['veg','jain'],{milk:.2,beans:.018},/cold\s*coff?ee/],
['Masala chai',60,'Ginger, cardamom, two biscuits',['veg'],{milk:.1},/\bchai\b|\btea\b/],
['Kokum cooler',140,'Kokum, mint, soda',['veg','vegan','jain'],{},/kokum/],
['Bun maska',90,'Soft bun, far too much butter',['veg','jain'],{buns:1},/bun\s*mask/],
['Paneer roll',220,'Charred paneer, onion, green chutney',['veg'],{paneer:.12},/paneer/],
['Mushroom toast',240,'Garlic mushrooms on sourdough',['veg','vegan'],{},/mushroom/],
['Poha bowl',130,'Peanuts, lime, crisp sev',['veg','vegan'],{},/\bpoha/],
['Banana walnut cake',160,'Baked every morning',['veg'],{},/banana|walnut/],
['Butter croissant',170,'Out of the oven at 6, usually gone by 11',['veg'],{},/croissant/],
['Cinnamon roll',190,'Sticky middle, cream cheese icing',['veg'],{},/cinnamon/],
['Choc chip cookie',90,'Crisp edge, soft centre',['veg'],{},/cookie/]];
const NUM={one:1,a:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,ek:1,do:2,teen:3,char:4,chaar:4,paanch:5,panch:5,chhe:6,saat:7,aath:8};
const NW='\\d{1,2}|'+Object.keys(NUM).join('|'),num=s=>+s||NUM[s];
const FAQ=[
[/wi-?fi|internet|password/,'Yes, free Wi-Fi. The password is on the board by the counter.','Haan, Wi-Fi free hai. Password counter ke board par likha hai.'],
[/park/,'There is two-wheeler parking right outside. For cars, the pay-and-park is a short walk away.','Two-wheeler parking bilkul bahar hai. Car ke liye pay-and-park paas mein hai.'],
[/\b(dog|cat|pet|kutt)/,'Yes, pets are welcome on the porch.','Haan, porch par pets welcome hain.'],
[/(where|address|location|kahan|kaha\b|direction)/,'14 Gulmohar Lane, Bandra West. Look for the big red tree.','14 Gulmohar Lane, Bandra West. Bada laal ped dikhega, wahi hai.'],
[/(open|close|timing|hours|kab tak|khula|band)/,'We are open every day, 8 am to 11 pm.','Hum roz subah 8 se raat 11 tak khule hain.'],
[/(upi|card|cash|payment|gpay|paytm)/,'UPI, cards and cash all work.','UPI, card, cash, sab chalta hai.']];
const STOP=new Set('a an the is are do you have can i we my for to of in on it at and or with hai kya ka ki ke mein please there any your be me us will ho sakta sakti'.split(' '));
const words=s=>s.toLowerCase().replace(/[^a-z0-9\s]/g,'').split(/\s+/).filter(w=>w&&!STOP.has(w));
const hm=t=>{const h=Math.floor(t/60),m=t%60;return (h%12||12)+(m?':'+String(m).padStart(2,'0'):'')+(h>=12?' pm':' am')};
const BILLS=[
{by:'Sahyadri Dairy',items:[['Milk',40,'L',67],['Paneer',5,'kg',380],['Butter',3,'kg',560]],total:6260,old:{Milk:60,Paneer:380,Butter:560},add:{milk:40,paneer:5}},
{by:'Hill Road Bakers',items:[['Buns',60,'pc',12],['Sourdough',8,'pc',140]],total:2040,old:{Buns:12,Sourdough:140},add:{buns:60}}];
const fresh=()=>({now:970,chat:[],bk:[{n:'Rhea',s:3,t:1140,note:''},{n:'Office group',s:8,t:1260,note:'Birthday, wants the long table'}],tb:{17:2,18:3,19:5,20:4,21:8,22:1},nt:{},ord:[{id:1,it:{1:2,4:1},done:1},{id:2,it:{2:3,5:2},done:0}],q:[],learn:[],bill:[0,0],stock:{milk:6.2,beans:1.4,buns:9,paneer:1.1},auto:11,passed:0,pend:null,closed:false,hr:20,base:{sales:18240,sold:[14,31,38,9,22,17,11,12,8,26,13,19]},seen:0});
let S=fresh();
const hindi=t=>/\b(hai|kya|chahiye|baje|log|logon|ke|liye|kitne|kitna|mujhe|hum|kal|aaj|kahan|dena|bhai|ek|teen|char|milega|karo|kar do|nahi|haan)\b/.test(t);
const total=it=>Object.entries(it).reduce((s,[i,n])=>s+MENU[i][1]*n,0),items=it=>Object.entries(it).map(([i,n])=>n+' '+MENU[i][0]).join(', ');
function order(it){const o={id:S.ord.length+1,it,done:0,fresh:1};S.ord.push(o);for(const [i,n] of Object.entries(it))for(const [k,v] of Object.entries(MENU[i][4]))S.stock[k]=Math.max(0,S.stock[k]-v*n);S.seen++;return o}
function pass(text,H,why){S.q.push({id:Date.now()+Math.random(),t:text});S.passed++;S.seen++;return [why?why+(H?'Maine unse pooch liya hai. Jawab yahin aayega.':"I've asked them, and the answer will show up here."):H?'Yeh mujhe pakka nahi pata, isliye owner se pooch raha hoon. Jawab yahin aayega.':"I don't know that one for sure, so I've asked the owner. The answer will show up here."]}
function book(p,H){
 if(!p.s){S.pend=p;return [H?'Zaroor! Kitne log honge?':'Happy to. How many of you?']}
 if(!p.t){S.pend=p;return [H?`${p.s} logon ke liye. Kitne baje?`:`A table for ${p.s}. What time?`]}
 S.pend=null;
 const h=Math.floor(p.t/60);
 if(p.s>12)return pass(`Table for ${p.s} at ${hm(p.t)}${p.d?' tomorrow':''}?`,H,H?'Itne bade group ke liye owner confirm karenge. ':'Groups that big need the owner. ');
 if(h<8||p.t>1320){S.pend={...p,t:0};return [H?'Hum 8 am se 11 pm tak khule hain, aakhri booking 10 baje. Kaunsa time theek rahega?':'We are open 8 am to 11 pm, with the last booking at 10. What time suits you?']}
 if(!p.d&&p.t<=S.now){S.pend={...p,t:0};return [H?`Abhi ${hm(S.now)} ho gaye hain. Baad ka time batayein?`:`It's already ${hm(S.now)} here. Could you pick a later time?`]}
 const need=Math.ceil(p.s/4);
 if(!p.d&&h>=17&&S.tb[h]+need>8){
  const alt=[h-1,h+1,h-2].filter(x=>S.tb[x]!=null&&x*60>S.now&&S.tb[x]+need<=8);S.pend={...p,t:0};
  return [H?`${hm(p.t)} par sab tables full hain. ${alt.slice(0,2).map(x=>hm(x*60)).join(' ya ')} chalega?`:`We're full at ${hm(p.t)}. Would ${alt.slice(0,2).map(x=>hm(x*60)).join(' or ')} work?`]}
 if(!p.d&&h>=17){S.tb[h]+=need;S.nt[h]=(S.nt[h]||0)+need}
 S.bk.push({n:'You',s:p.s,t:p.t,d:p.d,note:p.note,need,fresh:1});S.seen++;
 const out=[H?`Ho gaya! ${p.s} logon ki table, ${p.d?'kal':'aaj'} ${hm(p.t)}.`:`Done. A table for ${p.s}, ${p.d?'tomorrow':'today'} at ${hm(p.t)}.`];
 if(p.diet)out.push(diet(p.diet,H));return out}
function diet(k,H){const l=MENU.filter(m=>m[3].includes(k)).map(m=>m[0]);const n=l.slice(0,-1).join(', ')+(H?' aur ':' and ')+l.at(-1);return H?`${k==='jain'?'Jain':'Vegan'} mein: ${n}.`:`For ${k==='jain'?'Jain':'vegan'} guests we have ${n}.`}
function reply(raw){
 const t=raw.toLowerCase().replace(/[’']/g,"'"),H=hindi(t),P=S.pend;
 if(/\b(allerg\w*|coeliac|celiac|anaphyla\w*)/.test(t)){const out=pass(raw,H,H?'Allergy ke baare mein main andaza nahi lagata; kitchen shared hai, aur owner behtar batayenge. ':"I won't guess about allergies, and our kitchen is shared, so the owner should answer this. ");return out}
 if(/\bcancel\b/.test(t)){S.pend=null;const i=S.bk.findLastIndex(b=>b.n==='You');if(i<0)return [H?'Aapki koi booking nahi mili.':"I can't find a booking from you."];const b=S.bk.splice(i,1)[0],h=Math.floor(b.t/60);if(!b.d&&h>=17){S.tb[h]-=b.need;S.nt[h]-=b.need}S.seen++;return [H?`${hm(b.t)} ki booking cancel ho gayi.`:`Your ${hm(b.t)} booking is cancelled.`]}
 for(const l of S.learn){const a=words(t),hit=a.filter(w=>l.w.includes(w)).length;if(hit&&hit/Math.max(1,Math.min(a.length,l.w.length))>=.6)return [l.a]}
 const dt=/\bvegan\b/.test(t)?'vegan':/\bjain\b/.test(t)?'jain':'';
 let tm=0,rest=t;const m=t.match(/\b(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm|baje|o'?clock)\b/)||t.match(/\b(?:at|by|around)\s+(\d{1,2})(?:[:.](\d{2}))?\b/);
 if(m){let h=+m[1];if(m[3]==='pm'&&h<12)h+=12;else if(m[3]!=='am'&&h<12&&!/morning|subah/.test(t))h+=12;if(m[3]==='am'&&h===12)h=0;tm=h*60+(+m[2]||0);rest=t.replace(m[0],' ')}
 const sm=rest.match(new RegExp(`(?:\\bfor|\\bof|we are|we're|\\bhum)\\s+(${NW})\\b`))||rest.match(new RegExp(`\\b(${NW})\\s*(?:people|persons?|log|logon|logo|pax|guests?|of us|friends|seats?)\\b`));
 let sz=sm?num(sm[1]):0;const tmr=/\b(tomorrow|kal)\b/.test(t);
 const wantsT=/\b(table|book|booking|reserve|reservation|seat)\b/.test(t);
 const got=MENU.map((x,i)=>[i,t.match(x[5])]).filter(x=>x[1]);
 if(P&&!got.length&&(sz||tm||/^\D*\d{1,2}\D*$/.test(t)||wantsT)){const n=t.match(/\d{1,2}/);if(!P.s&&!sz&&n&&!tm)sz=+n[0];else if(P.s&&!P.t&&!tm&&n){let h=+n[0];if(h<12)h+=12;tm=h*60}
  return book({...P,s:P.s||sz,t:tm||P.t,d:P.d||tmr,diet:P.diet||dt},H)}
 if(wantsT&&!got.length)return book({s:sz,t:tm,d:tmr,diet:dt,note:dt?`One guest is ${dt==='jain'?'Jain':'vegan'}`:/birthday/.test(t)?'Birthday':''},H);
 if(got.length){
  if(/how much|price|cost|kitne ka|kitna|kitne/.test(t))return [got.map(([i])=>`${MENU[i][0]} ${H?'':'is '}${rs(MENU[i][1])}`).join(', ')+'.'];
  const it={};let q=/\b(want|order|get|give|send|chahiye|dena|de do|bhej|please|i'll|have a|can i)\b/.test(t);
  for(const [i,mm] of got){const b=t.slice(0,mm.index).match(new RegExp(`(?:^|\\b)(${NW})\\s*(?:x|plates? of|cups? of|glass(?:es)? of)?\\s*$`));if(b)q=true;it[i]=Math.min(20,b?num(b[1]):1)}
  if(q&&!/do you (have|sell|do)|milega|\b(is|are) there\b|got any|\bhai kya\b/.test(t)){const o=order(it);return [H?`Order ${o.id} ho gaya: ${items(it)}. Total ${rs(total(it))}, counter par pay karein.`:`Order ${o.id} is in: ${items(it)}. That's ${rs(total(it))}, pay at the counter.`]}
  return [got.map(([i])=>`${MENU[i][0]}: ${MENU[i][2].toLowerCase()}, ${rs(MENU[i][1])}.`).join('\n')+(H?'\nKitne chahiye?':'\nTell me how many and I will put it in.')]}
 if(dt)return [diet(dt,H)];
 for(const f of FAQ)if(f[0].test(t))return [H?f[2]:f[1]];
 if(/menu|recommend|suggest|what.*(good|eat)|khane/.test(t))return [H?'Sabse zyada Masala chai aur Cold coffee chalti hai. Saath mein Bun maska lijiye. Poora menu neeche hai.':'People come for the Masala chai and Cold coffee. Get a Bun maska with either. The full menu is just below.'];
 if(/^\W*(hi|hello|hey|namaste|good (morning|evening|afternoon))\b/.test(t)&&words(t).length<4)return [H||/namaste/.test(t)?'Namaste! Table, order, ya koi sawaal?':'Hello! Want a table, an order, or an answer?'];
 if(/^\W*(thanks|thank you|shukriya|dhanyavaad|ok|okay|great)\b/.test(t))return [H?'Milte hain!':'See you soon.'];
 return pass(raw,H)}
function send(raw){raw=raw.trim().slice(0,240);if(!raw)return;S.chat.push(['me',raw]);
 if(S.closed)S.chat.push(['ai',"We've closed for the day. Press Start the day again to reopen."]);
 else{S.now=Math.min(1320,S.now+4);const p=S.passed;reply(raw).forEach(x=>S.chat.push(['ai',x]));if(S.passed===p)S.auto++}
 draw()}
const sales=()=>S.base.sales+S.ord.reduce((s,o)=>s+total(o.it),0);
const sold=()=>{const a=[...S.base.sold];S.ord.forEach(o=>Object.entries(o.it).forEach(([i,n])=>a[i]+=n));return a};
const low=()=>[['Milk',S.stock.milk,'L',8],['Coffee beans',S.stock.beans,'kg',1.5],['Buns',S.stock.buns,'pc',20],['Paneer',S.stock.paneer,'kg',1.5]].filter(x=>x[1]<x[3]);
function readBill(i){const b=BILLS[i],sum=b.items.reduce((s,x)=>s+x[1]*x[3],0),up=b.items.filter(x=>x[3]>b.old[x[0]]);let h='';
 up.forEach(x=>{const o=b.old[x[0]];h+=`${x[0]} went from ${rs(o)} to ${rs(x[3])} a litre, up ${Math.round((x[3]-o)/o*100)}%. A Cold coffee now costs you ${'₹'+((x[3]-o)*.2).toFixed(2)} more to make. `});
 h+=sum===b.total?`The total of ${rs(b.total)} adds up.`:`The lines add up to ${rs(sum)}, but the bill says ${rs(b.total)}. You would overpay by ${rs(b.total-sum)}. Call before paying.`;return h}
function draw(){
 $('clk').textContent=hm(S.now);
 $('log').innerHTML=S.chat.map(([w,x])=>`<div class="m ${w}">${w==='ow'?'<small>From the owner</small>':''}${esc(x)}</div>`).join('');$('log').scrollTop=1e6;
 $('nums').innerHTML=[[rs(sales()),'sales so far'],[S.auto,'messages it handled'],[S.passed,'passed to you']].map(x=>`<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('');
 const keep={};document.querySelectorAll('#askl input').forEach(e=>keep[e.id]=e.value);const foc=document.activeElement?.id;
 $('asks').hidden=!S.q.length;$('askl').innerHTML=S.q.map(q=>`<div class="ask">A customer asked<q>${esc(q.t)}</q><form data-q="${q.id}"><input id="a${q.id}" aria-label="Your answer" placeholder="Type your answer" autocomplete="off"><button>Send answer</button></form></div>`).join('');
 for(const k in keep){const e=$(k);if(e)e.value=keep[k]}if(foc&&keep[foc]!=null)$(foc)?.focus({preventScroll:true});
 const nb=S.bk.findLast(b=>b.fresh&&!b.d&&b.t>=1020);if(nb)S.hr=Math.floor(nb.t/60);const h=S.hr,n=S.tb[h],mine=S.nt[h]||0;
 $('hrs').innerHTML=Object.keys(S.tb).map(x=>`<button data-h="${x}" aria-pressed="${+x===h}">${hm(x*60)}</button>`).join('');
 $('flo').innerHTML=Array.from({length:8},(_,i)=>{const s=i<n-mine?'on':i<n?'on mine':'';return `<div class="tbl ${s}"><i></i><i></i><i></i><i></i><b>${i+1}</b></div>`}).join('');$('flt').textContent=`${hm(h*60)}: ${n>7?'every table is taken':`${8-n} of 8 tables free`}${mine?`, ${mine} booked from the chat`:''}`;
 $('bks').innerHTML=[...S.bk].sort((a,b)=>(a.d||0)-(b.d||0)||a.t-b.t).map(b=>`<div class="row ${b.fresh?'new':''}"><p>${b.n==='You'?'Chat customer':b.n}, ${b.s} people${b.note?`<small>${b.note}</small>`:''}</p><strong>${b.d?'Tomorrow ':''}${hm(b.t)}</strong></div>`).join('');
 $('ords').innerHTML=[...S.ord].reverse().map(o=>`<div class="tick ${o.fresh?'new':''} ${o.done?'done':''}"><b>Order ${o.id}</b><ul>${Object.entries(o.it).map(([i,n])=>`<li>${n} ${MENU[i][0]}</li>`).join('')}</ul><p>${rs(total(o.it))}</p>${o.done?'<span>Served</span>':`<button data-o="${o.id}">Mark served</button>`}</div>`).join('');
 $('bills').innerHTML=BILLS.map((b,i)=>{const s=b.items.reduce((s,x)=>s+x[1]*x[3],0),r=S.bill[i];return `<div class="bill"><b>${b.by}</b><table>${b.items.map(x=>`<tr class="${r&&x[3]>b.old[x[0]]?'ok':''}"><td>${x[0]}, ${x[1]} ${x[2]}</td><td>@${x[3]}</td><td>${rs(x[1]*x[3])}</td></tr>`).join('')}<tr class="${r?(s===b.total?'':'bad'):''}"><td><b>Total</b></td><td></td><td><b>${rs(b.total)}</b></td></tr></table>${r?`<div class="find">${readBill(i)}</div>`:`<button data-b="${i}">Check this bill</button>`}</div>`}).join('');
 $('know').hidden=!S.learn.length;$('knowl').innerHTML=S.learn.map(l=>`<div class="row"><p>${esc(l.q)}<small>${esc(l.a)}</small></p></div>`).join('');
 document.body.classList.toggle('closed',S.closed);$('close').hidden=S.closed;$('sum').hidden=!S.closed;
 $('st').textContent=S.closed?'Closed for the night. Back at 8 am.':'Open till 11 tonight';badge();
 S.bk.forEach(b=>b.fresh=0);S.ord.forEach(o=>o.fresh=0)}
const badge=()=>{if(seeing)S.seen=0;$('bdg').hidden=!S.seen;$('bdg').textContent=`${S.seen} new on the owner's screen`};
function shut(){S.closed=true;S.now=1380;S.pend=null;S.ord.forEach(o=>o.done=1);const a=sold(),i=a.indexOf(Math.max(...a)),l=low(),bad=S.bill[1],ppl=S.bk.filter(b=>!b.d).reduce((s,b)=>s+b.s,0);
 $('sum').innerHTML=`<h3>Tonight in five lines</h3><p class="big">${rs(sales())} in sales. ${MENU[i][0]} sold most: ${a[i]} of them.</p><p>${S.bk.filter(b=>!b.d).length} named bookings for ${ppl} people${S.bk.some(b=>b.d)?', and '+S.bk.filter(b=>b.d).length+' already in for tomorrow':''}.</p><p>${l.length?'Order before 8 am: '+l.map(x=>`${x[0].toLowerCase()} (${+x[1].toFixed(1)} ${x[2]} left)`).join(', ')+'.':'Stock is fine for the morning.'}</p><p>${bad?'Call Hill Road Bakers: their bill is ₹200 too high.':S.bill[0]?'One supplier bill is still unchecked.':'Two supplier bills are still unchecked.'}</p><p>It handled ${S.auto} messages and passed ${S.passed} to you${S.q.length?`. ${S.q.length} still ${S.q.length>1?'need':'needs'} an answer`:''}.</p><button id="again">Open for a new day</button>`;
 tray={};trayUp();draw();$('sum').focus({preventScroll:true});$('own').scrollIntoView({behavior:calm?'auto':'smooth'})}
function start(){S=fresh();tray={};S.chat.push(['ai','Hi! I can book a table, take an order or answer questions. English or Hinglish, both are fine.']);draw();trayUp()}

// ---------- the counter: every item is a 3D model filmed from 36 angles, so it can turn under your finger
const PIC=['fcoffee','cold','chai','kokum','bun','wrap','toast','poha','loaf','croissant','roll','cookie'],SHOW=[9,0,10,1,4,2,11,3,8,7,6,5],TINT=['#ffd0c4','#ffe3a6','#cfe8c9','#ffc3cf','#d9d4f5','#ffd7b0'];
$('menu').innerHTML=SHOW.map((i,j)=>{const m=MENU[i];return `<li style="--t:${TINT[j%6]}"><div class="spin" data-p="${PIC[i]}" role="img" aria-label="${m[0]}, turning slowly"></div><h3>${m[0]}</h3><p>${m[2]}${m[3].includes('vegan')?'. Vegan':''}</p><div class="buy"><b>${rs(m[1])}</b><span class="qt"><button data-d="${i}" aria-label="One less ${m[0]}">−</button><output id="q${i}">0</output><button data-a="${i}" aria-label="Add ${m[0]}">Add</button></span></div></li>`}).join('');
const spins=[...document.querySelectorAll('.spin')].map((el,i)=>({el,a:i*5,v:.13+.02*(i%3),h:0,on:false,x:0}));
const io=new IntersectionObserver(es=>es.forEach(e=>{const s=spins.find(q=>q.el===e.target);s.on=e.isIntersecting;if(s.on&&!s.el.style.backgroundImage)s.el.style.backgroundImage=`url(media/${s.el.dataset.p}.webp)`}),{rootMargin:'300px'});
const face=s=>{const f=((Math.round(s.a)%36)+36)%36;if(f!==s.f){s.f=f;s.el.style.backgroundPosition=`${f%6*20}% ${Math.floor(f/6)*20}%`}};
spins.forEach(s=>{io.observe(s.el);face(s);s.el.onpointerdown=e=>{s.h=1;s.x=e.clientX;s.el.setPointerCapture(e.pointerId)};s.el.onpointermove=e=>{if(s.h||e.pointerType==='mouse'){if(!s.h){s.w=1;const q=e.clientX-(s.x||e.clientX);s.a+=q*.09}else s.a+=(e.clientX-s.x)*.12;s.x=e.clientX;face(s)}};s.el.onpointerup=s.el.onpointercancel=()=>s.h=0;s.el.onpointerleave=()=>{s.h=0;s.w=0;s.x=0}});
let lt=0;if(!calm)requestAnimationFrame(function go(t){requestAnimationFrame(go);if(t-lt<33)return;const d=Math.min(3,(t-lt)/33);lt=t;for(const s of spins)if(s.on&&!s.h&&!s.w){s.a+=s.v*d;face(s)}});
function trayUp(){const n=Object.values(tray).reduce((a,b)=>a+b,0);SHOW.forEach(i=>{$('q'+i).textContent=tray[i]||0;$('q'+i).parentElement.classList.toggle('has',!!tray[i])});$('tray').hidden=!n||S.closed;$('trt').textContent=n?`${n} on your tray, ${rs(total(tray))}`:''}
$('menu').onclick=e=>{const a=e.target.closest('[data-a]'),d=e.target.closest('[data-d]');if(!a&&!d)return;if(S.closed)start();if(a){const i=a.dataset.a;tray[i]=Math.min(20,(tray[i]||0)+1);const s=spins.find(q=>q.el===a.closest('li').querySelector('.spin'));if(!calm){let k=0;const j=()=>{s.a+=2*(1-k/18);face(s);if(k++<18)requestAnimationFrame(j)};j()}}else{const i=d.dataset.d;if(tray[i])tray[i]--;if(!tray[i])delete tray[i]}trayUp()};
$('place').onclick=()=>{const o=order({...tray});S.now=Math.min(1320,S.now+4);S.auto++;S.chat.push(['me',items(o.it)+', please'],['ai',`Order ${o.id} is in: ${items(o.it)}. That's ${rs(total(o.it))}, pay at the counter.`]);tray={};trayUp();draw();$('both').scrollIntoView({behavior:calm?'auto':'smooth'})};

// ---------- the chat and the owner's screen
$('sug').innerHTML=['Table for 4 at 8, one of us is vegan','Aaj 9 baje 2 logon ki table chahiye','2 cold coffee and a bun maska please','Can I bring my own birthday cake?','Is there parking?'].map(x=>`<button type="button">${x}</button>`).join('');
$('sug').onclick=e=>{if(e.target.tagName==='BUTTON')send(e.target.textContent)};
$('say').onsubmit=e=>{e.preventDefault();send($('msg').value);$('msg').value=''};
$('own').addEventListener('submit',e=>{e.preventDefault();const f=e.target,q=S.q.find(x=>x.id==f.dataset.q),a=f.querySelector('input').value.trim();if(!q||!a)return;S.q=S.q.filter(x=>x!==q);S.chat.push(['ow',a]);
 if(!/allerg|table for \d+/i.test(q.t))S.learn.push({q:q.t,a,w:words(q.t)});draw()});
$('own').onclick=e=>{const o=e.target.closest('[data-o]'),b=e.target.closest('[data-b]'),h=e.target.closest('[data-h]');
 if(h){S.hr=+h.dataset.h;draw()}
 if(o){S.ord.find(x=>x.id==o.dataset.o).done=1;draw()}
 if(b){const c=b.closest('.bill'),s=S;c.classList.add('scan');b.disabled=true;b.textContent='Checking';setTimeout(()=>{if(s!==S)return;const i=+b.dataset.b;S.bill[i]=1;for(const k in BILLS[i].add)S.stock[k]+=BILLS[i].add[k];draw()},1100)}
 if(e.target.id==='again')start()};
$('close').onclick=shut;$('reset').onclick=()=>{start();scrollTo({top:0,behavior:calm?'auto':'smooth'})};$('bdg').onclick=()=>$('own').scrollIntoView({behavior:calm?'auto':'smooth'});
new IntersectionObserver(e=>{seeing=e[0].isIntersecting;badge()},{rootMargin:'-45% 0px -20%'}).observe($('own'));

// ---------- the hero film. Phones get their own upright cut.
const vid=$('film'),tall=matchMedia('(max-aspect-ratio:1/1)'),cut=()=>{const k=tall.matches?'hero-tall':'hero';vid.poster=`media/${k}.jpg`;if(!calm){vid.src=`media/${k}.mp4`;vid.play().catch(()=>{})}};cut();tall.onchange=cut;
document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>$(b.dataset.go).scrollIntoView({behavior:calm?'auto':'smooth'}));
start();window.__t={send,get S(){return S}};
