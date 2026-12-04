
{
const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,6);
const pad=n=>String(n).padStart(2,'0');
const dkey=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const pk=k=>{const[y,m,d]=k.split('-').map(Number);return new Date(y,m-1,d)};
const HARI=['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'];
const BULAN=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
const BLN=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
const now=new Date(),TODAY=dkey(now);
const addDays=(k,n)=>{const d=pk(k);d.setDate(d.getDate()+n);return dkey(d)};

/* ---------- simpanan ---------- */
const KEY='papankerja.v1';
const GDEF='';
const seed=()=>({
  todos:[{id:uid(),t:'Periksa dan balas email penting',d:true},{id:uid(),t:'Siapkan laporan mingguan',d:false},{id:uid(),t:'Rencanakan tugas minggu depan',d:false}],
  notes:[{id:uid(),t:'Jangan lupa: rapat Senin 09.00',c:0,x:430,y:420,r:-3},{id:uid(),t:'Ide: daftar periksa sebelum cuti',c:1,x:620,y:450,r:4},{id:uid(),t:'',c:3,x:520,y:600,r:-2}],
  agenda:[{id:uid(),d:addDays(TODAY,1),t:'Pengarahan mingguan',tm:''},{id:uid(),d:addDays(TODAY,2),t:'Kirim laporan',tm:'09:00'},{id:uid(),d:addDays(TODAY,5),t:'Pelatihan bulanan',tm:''}],
  journal:{},pomo:{},snd:{st:0,vol:60},yt:[{v:'jfKfPfyJRdk',l:'',n:'lofi untuk fokus'}],ytI:0,sample:true});
let S=null,ref=null,saving=false,again=false,tm=null;
try{const j=localStorage.getItem(KEY);if(j)S=JSON.parse(j)}catch(e){}
if(!S)S=seed();
function norm(){S.todos=S.todos||[];S.notes=S.notes||[];S.agenda=S.agenda||[];S.journal=S.journal||{};S.pomo=S.pomo||{};S.tdone=S.tdone||{};S.fsec=S.fsec||{};S.snd=S.snd||{st:0,vol:60};if(!S.yt){S.yt=[{v:'jfKfPfyJRdk',l:'',n:'lofi untuk fokus'}];S.ytI=0}if(!S.gcal&&!S.gcalOff&&GDEF)S.gcal={url:GDEF,ev:[],at:0}}
norm();
const status=t=>{$('#st').textContent=t};
function save(){
  if(S.sample){S.sample=false;$('#sample').textContent=''}
  try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}
  status('menyimpan…');clearTimeout(tm);tm=setTimeout(flush,800);
}
async function flush(){
  if(!ref){status('tersimpan');return}
  if(saving){again=true;return}
  saving=true;
  try{await ref.set(JSON.parse(JSON.stringify(S)));status('tersimpan')}catch(e){status('gagal menyimpan')}
  saving=false;if(again){again=false;flush()}
}

/* ---------- skala pentas ---------- */
const WALL=document.body.classList.contains('wall');
function fit(){
  const flow=innerWidth<820||innerWidth/innerHeight<1.1;
  document.body.classList.toggle('flow',flow);
  const st=$('#stage');if(flow){st.style.transform='';return}
  const bot=WALL?48:0,W=innerWidth,H=innerHeight-bot;
  let s=W/1600,h=H/s;if(h<900){s=H/900;h=900}
  const ex=Math.round(Math.min(h-900,360));
  st.style.height=(900+ex)+'px';st.style.setProperty('--ex',ex+'px');st.dataset.h=900+ex;
  st.style.transform='translate('+((W-1600*s)/2)+'px,'+((H-(900+ex)*s)/2)+'px) scale('+s+')';st.dataset.s=s;
}
addEventListener('resize',fit);fit();

/* ---------- Lively: hapus ketukan kekunci berganda ---------- */
if(WALL){let lk={k:'',t:-1e9},li={d:'',t:-1e9};
  document.addEventListener('keydown',e=>{const n=performance.now();if(!e.repeat&&e.key===lk.k&&n-lk.t<18){e.preventDefault();e.stopImmediatePropagation();return}lk={k:e.key,t:n}},true);
  document.addEventListener('beforeinput',e=>{if(e.inputType!=='insertText'&&e.inputType!=='insertLineBreak')return;const n=performance.now(),d=e.data||'\n';if(d===li.d&&n-li.t<18){e.preventDefault();e.stopImmediatePropagation();return}li={d,t:n}},true);
}

/* ---------- tarikh & jam ---------- */
function clockTick(){const n=new Date();$('#pclock').textContent=pad(n.getHours())+':'+pad(n.getMinutes());$('#pdate').textContent=HARI[n.getDay()]+', '+n.getDate()+' '+BULAN[n.getMonth()]}
clockTick();setInterval(clockTick,15000);

/* ---------- kucing piksel ---------- */
{const C={K:'#2a1d14',W:'#fffaf0',O:'#f29a3a',P:'#f5a6bf'};
 const body=['...........K..K.','..........KOKKWK','..........KOWWWK','K.........KWKWKK','KK.......KWWPWK.','.KKKKKKKKOWWWK..','.KWWOOOKKWWWK...','.KWWOOOKKWWWK...','.KWWWWWWWWWWK...'];
 const l1='..KK..KK..KK.KK.',l2='.KK..KK..KK..KK.';
 const px=(rows,y0)=>rows.map((r,y)=>[...r].map((c,x)=>C[c]?'<rect x="'+x+'" y="'+(y+y0)+'" width="1" height="1" fill="'+C[c]+'"/>':'').join('')).join('');
 $('#cat').innerHTML=px(body,0)+'<g class="legs">'+px([l1],9)+'</g><g class="f2">'+px([l2],9)+'</g>';}

/* ---------- tugas ---------- */
function drawTodos(){
  const all=S.todos,done=all.filter(t=>t.d).length;
  $('#tcount').textContent=all.length?done+' dari '+all.length+' selesai':'Belum ada tugas';
  $('#tlist').innerHTML=all.map(t=>'<li data-id="'+esc(t.id)+'" class="'+(t.d?'done':'')+'"><input type="checkbox" '+(t.d?'checked':'')+' aria-label="Tandai selesai"><textarea class="tx" rows="1" aria-label="Teks tugas">'+esc(t.t)+'</textarea><button class="x" aria-label="Hapus">×</button></li>').join('');
  drawProg();
}
$('#tform').onsubmit=e=>{e.preventDefault();const v=$('#tin').value.trim();if(!v)return;S.todos.push({id:uid(),t:v,d:false});$('#tin').value='';save();drawTodos();const l=$('#tlist');l.scrollTop=l.scrollHeight};
$('#tlist').addEventListener('change',e=>{const li=e.target.closest('li');const t=li&&S.todos.find(x=>x.id===li.dataset.id);if(!t)return;
  if(e.target.type==='checkbox'){t.d=e.target.checked;if(t.d){t.dd=TODAY;S.tdone[TODAY]=(S.tdone[TODAY]||0)+1}else if(t.dd===TODAY){S.tdone[TODAY]=Math.max(0,(S.tdone[TODAY]||0)-1);t.dd=''}save();drawTodos()}else{const v=e.target.value.trim();if(v){t.t=v;save()}else e.target.value=t.t}});
$('#tlist').addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.classList.contains('tx')){e.preventDefault();e.target.blur()}});
$('#tlist').addEventListener('click',e=>{if(!e.target.closest('.x'))return;const id=e.target.closest('li').dataset.id;S.todos=S.todos.filter(t=>t.id!==id);save();drawTodos()});

/* ---------- catatan lekat ---------- */
const NC=['#ffe27a','#fbb8cc','#bfe3f5','#c9ecc4','#ffd0a6'];
function drawNotes(){
  $('#board').innerHTML=S.notes.map(n=>'<div class="note" data-id="'+esc(n.id)+'" style="left:'+(+n.x||0)+'px;top:'+(+n.y||0)+'px;background:'+NC[(+n.c||0)%NC.length]+';transform:rotate('+(+n.r||0)+'deg)">'+
    '<span class="tape" title="Seret untuk geser"></span><textarea placeholder="Tulis sesuatu…" aria-label="Catatan">'+esc(n.t)+'</textarea>'+
    '<div class="nb"><button class="sw" data-a="c" style="background:'+NC[((+n.c||0)+1)%NC.length]+'" aria-label="Ganti warna"></button><button class="x" data-a="x" aria-label="Hapus catatan">×</button></div></div>').join('');
}
$('#nadd').onclick=()=>{S.notes.push({id:uid(),t:'',c:S.notes.length%NC.length,x:400+Math.round(Math.random()*330),y:330+Math.round(Math.random()*240),r:Math.round(Math.random()*8-4)});save();drawNotes();
  const t=$('#board .note:last-child textarea');if(t){t.focus();if(document.body.classList.contains('flow'))t.scrollIntoView({block:'center'})}};
$('#board').addEventListener('input',e=>{const el=e.target.closest('.note');const n=el&&S.notes.find(x=>x.id===el.dataset.id);if(n){n.t=e.target.value;save()}});
$('#board').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b)return;const id=b.closest('.note').dataset.id,n=S.notes.find(x=>x.id===id);
  if(b.dataset.a==='x')S.notes=S.notes.filter(x=>x.id!==id);else if(n)n.c=((+n.c||0)+1)%NC.length;save();drawNotes()});
$('#board').addEventListener('pointerdown',e=>{const tp=e.target.closest('.tape');if(!tp||document.body.classList.contains('flow'))return;
  const el=tp.closest('.note'),n=S.notes.find(x=>x.id===el.dataset.id);if(!n)return;e.preventDefault();
  const s=+$('#stage').dataset.s||1,sx=e.clientX,sy=e.clientY,ox=+n.x||0,oy=+n.y||0;el.classList.add('drag');$('#board').appendChild(el);
  const mv=ev=>{n.x=Math.round(Math.max(0,Math.min(1600-170,ox+(ev.clientX-sx)/s)));n.y=Math.round(Math.max(0,Math.min((+$('#stage').dataset.h||900)-160,oy+(ev.clientY-sy)/s)));el.style.left=n.x+'px';el.style.top=n.y+'px'};
  const up=()=>{removeEventListener('pointermove',mv);removeEventListener('pointerup',up);removeEventListener('pointercancel',up);el.classList.remove('drag');
    S.notes=S.notes.filter(x=>x!==n).concat(n);save()};
  addEventListener('pointermove',mv);addEventListener('pointerup',up);addEventListener('pointercancel',up)});

/* ---------- kalender & agenda ---------- */
let cy=now.getFullYear(),cm=now.getMonth(),csel=TODAY;
function monthCells(y,m){const first=new Date(y,m,1),off=(first.getDay()+6)%7,start=new Date(y,m,1-off);
  return Array.from({length:42},(_,i)=>{const d=new Date(start);d.setDate(start.getDate()+i);return{k:dkey(d),n:d.getDate(),o:d.getMonth()!==m}})}
const HDR=['SN','SL','RB','KM','JM','SB','MG'].map(h=>'<b>'+h+'</b>').join('');
function drawCal(){
  $('#cmon').textContent=BULAN[cm];$('#cyr').textContent=cy;
  const gev=(S.gcal&&S.gcal.url&&S.gcal.ev)||[];
  const allEv=S.agenda.concat(gev.map((e,i)=>({id:'g'+i,d:e.d,t:e.t,tm:e.tm,g:1})));
  const has=new Set(allEv.map(a=>a.d));
  let cells=monthCells(cy,cm);if(cells.slice(35).every(c=>c.o))cells=cells.slice(0,35);
  $('#cgrid').innerHTML=HDR+cells.map(c=>'<button data-k="'+c.k+'" class="'+[c.o?'o':'',c.k===TODAY?'t':'',c.k===csel&&c.k!==TODAY?'sel':'',has.has(c.k)?'has':''].join(' ')+'" aria-label="'+c.k+'">'+c.n+'</button>').join('');
  const up=allEv.filter(a=>a.d>=TODAY).sort((a,b)=>(a.d+(a.tm||'')).localeCompare(b.d+(b.tm||''))).slice(0,12);
  let last='';
  $('#alist').innerHTML=up.length?up.map(a=>{const lbl=a.d===TODAY?'HARI INI':a.d===addDays(TODAY,1)?'ESOK':(HARI[pk(a.d).getDay()]+', '+pk(a.d).getDate()+' '+BLN[pk(a.d).getMonth()]).toUpperCase();
    const h=lbl!==last?'<div class="agd">'+lbl+'</div>':'';last=lbl;
    return h+'<div class="ag" data-id="'+esc(a.id)+'"><span class="tag'+(a.g?' g':'')+'">'+esc(a.tm||'SEHARIAN')+'</span><span class="t">'+esc(a.t)+'</span>'+(a.g?'':'<button class="x" aria-label="Hapus acara">×</button>')+'</div>'}).join('')
    :'<p class="empty">Belum ada acara mendatang. Tambahkan di bawah.</p>';
  $('#adate').value=csel;
}
$('#cprev').onclick=()=>{cm--;if(cm<0){cm=11;cy--}drawCal()};
$('#cnext').onclick=()=>{cm++;if(cm>11){cm=0;cy++}drawCal()};
$('#cgrid').onclick=e=>{const b=e.target.closest('[data-k]');if(!b)return;csel=b.dataset.k;drawCal();$('#atext').focus()};
$('#aform').onsubmit=e=>{e.preventDefault();const t=$('#atext').value.trim(),d=$('#adate').value;if(!t||!/^\d{4}-\d\d-\d\d$/.test(d))return;
  let txt=t,tmv='';const m=t.match(/^(\d{1,2})[:.](\d\d)\s+(.+)$/);if(m){tmv=pad(+m[1])+':'+m[2];txt=m[3]}
  S.agenda.push({id:uid(),d,t:txt,tm:tmv});$('#atext').value='';save();drawCal()};
$('#alist').onclick=e=>{if(!e.target.closest('.x'))return;const id=e.target.closest('.ag').dataset.id;S.agenda=S.agenda.filter(a=>a.id!==id);save();drawCal()};
$('#atext').placeholder='acara… (mis. 14:30 rapat)';

/* ---------- radio fokus: pengatur waktu ---------- */
const MODE={fokus:{m:25,l:'FOKUS'},rehat:{m:5,l:'ISTIRAHAT'},panjang:{m:15,l:'ISTIRAHAT PANJANG'}};
let mode='fokus',left=1500,endAt=0,run=false;
const TK='papankerja.timer';
try{const t=JSON.parse(localStorage.getItem(TK)||'null');if(t&&MODE[t.mode]){mode=t.mode;if(t.run&&t.endAt>Date.now()){run=true;endAt=t.endAt;left=(endAt-Date.now())/1000}else left=t.run?MODE[mode].m*60:Math.max(1,+t.left||MODE[mode].m*60)}}catch(e){}
function drawTimer(){
  const s=Math.max(0,Math.ceil(left)),txt=pad(Math.floor(s/60))+':'+pad(s%60);
  $('#clock').textContent=txt;$('#mlabel').textContent=MODE[mode].l;
  $('#goic').innerHTML=run?'<path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/>':'<path d="M7 4l13 8-13 8z" fill="currentColor"/>';
  $('#go').setAttribute('aria-label',run?'Jeda':'Mulai');
  document.querySelectorAll('#modes button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===mode));
  const n=S.pomo[TODAY]||0;$('#pcount').textContent=n+' sesi hari ini';
  $('#dots').innerHTML=[0,1,2,3].map(i=>'<i class="'+(i<n%4||(n>0&&n%4===0)?'on':'')+'"></i>').join('');
  document.title=run?txt+' · Papan Kerja':'Papan Kerja';
  try{localStorage.setItem(TK,JSON.stringify({mode,left,run,endAt}))}catch(e){}
  drawProg();
}
function setMode(m){mode=m;run=false;left=MODE[m].m*60;drawTimer()}
function finish(){run=false;beep();
  if(mode==='fokus'){S.pomo[TODAY]=(S.pomo[TODAY]||0)+1;save();setMode(S.pomo[TODAY]%4===0?'panjang':'rehat')}else setMode('fokus')}
let lastF=0,lastSave=0;
setInterval(()=>{const nw=Date.now();if(run&&mode==='fokus'){if(lastF){S.fsec[TODAY]=(S.fsec[TODAY]||0)+Math.min(2,(nw-lastF)/1000)}lastF=nw;if(nw-lastSave>20000){lastSave=nw;save()}}else lastF=0;
  if(!run)return;left=(endAt-nw)/1000;if(left<=0){left=0;finish()}drawTimer()},250);
$('#go').onclick=()=>{ctx();if(run){run=false;left=(endAt-Date.now())/1000;save()}else{run=true;endAt=Date.now()+left*1000}drawTimer()};
$('#reset').onclick=()=>setMode(mode);
$('#skip').onclick=()=>setMode(mode==='fokus'?'rehat':'fokus');
$('#modes').onclick=e=>{const b=e.target.closest('[data-m]');if(b)setMode(b.dataset.m)};

/* ---------- radio fokus: suara alam ---------- */
let A=null,master=null,cur=null;const bufs={};
function ctx(){try{if(!A){A=new (window.AudioContext||window.webkitAudioContext)();master=A.createGain();master.gain.value=S.snd.vol/100*.8;master.connect(A.destination)}A.resume()}catch(e){}return A}
function beep(){try{if(!A)return;[0,.35,.7].forEach(o=>{const g=A.createGain(),os=A.createOscillator();os.frequency.value=880;os.connect(g);g.connect(A.destination);g.gain.setValueAtTime(.0001,A.currentTime+o);g.gain.exponentialRampToValueAtTime(.3,A.currentTime+o+.02);g.gain.exponentialRampToValueAtTime(.0001,A.currentTime+o+.28);os.start(A.currentTime+o);os.stop(A.currentTime+o+.3)})}catch(e){}}
function noise(type){if(bufs[type])return bufs[type];const n=A.sampleRate*4,b=A.createBuffer(1,n,A.sampleRate),d=b.getChannelData(0);let l=0;
  for(let i=0;i<n;i++){const w=Math.random()*2-1;if(type==='brown'){l=(l+.02*w)/1.02;d[i]=l*3.5}else d[i]=w}return bufs[type]=b}
function src(type){const s=A.createBufferSource();s.buffer=noise(type);s.loop=true;s.start(0,Math.random()*3);return s}
function filt(type,f,q){const x=A.createBiquadFilter();x.type=type;x.frequency.value=f;if(q)x.Q.value=q;return x}
function outNode(){const g=A.createGain();g.gain.setValueAtTime(0,A.currentTime);g.gain.linearRampToValueAtTime(1,A.currentTime+1.5);g.connect(master);return g}
function ender(out,parts,timers){return{stop(){const t=A.currentTime;out.gain.cancelScheduledValues(t);out.gain.setValueAtTime(out.gain.value,t);out.gain.linearRampToValueAtTime(0,t+.8);
  timers.forEach(x=>{clearInterval(x[0]);clearTimeout(x[0])});setTimeout(()=>{parts.forEach(p=>{try{p.stop()}catch(e){}});out.disconnect()},900)}}}
const STN=[
 {n:'HENING'},
 {n:'AIR SUNGAI',f(){const out=outNode(),a=src('brown'),b=src('white'),g1=A.createGain();g1.gain.value=.55;a.connect(filt('lowpass',800)).connect(g1).connect(out);
   const bp=filt('bandpass',1200,5),g2=A.createGain();g2.gain.value=.16;b.connect(bp).connect(g2).connect(out);
   const iv=[setInterval(()=>bp.frequency.setTargetAtTime(500+Math.random()*1600,A.currentTime,.04),110)];return ender(out,[a,b],[iv])}},
 {n:'KICAUAN BURUNG',f(){const out=outNode(),h=[0];
   const phrase=()=>{const t0=A.currentTime+.05,n=2+Math.floor(Math.random()*5),base=2300+Math.random()*2200,up=Math.random()<.5;let dest=out;
     if(A.createStereoPanner){const p=A.createStereoPanner();p.pan.value=Math.random()*1.6-.8;p.connect(out);dest=p}
     for(let i=0;i<n;i++){const t=t0+i*(.08+Math.random()*.07),d=.05+Math.random()*.08,o=A.createOscillator(),g=A.createGain(),f=base*(.9+Math.random()*.25);
       o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*(up?1.45:.7),t+d);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.13,t+.012);g.gain.exponentialRampToValueAtTime(.0001,t+d);
       o.connect(g);g.connect(dest);o.start(t);o.stop(t+d+.03)}
     h[0]=setTimeout(phrase,700+Math.random()*3800)};phrase();return ender(out,[],[h])}},
 {n:'HUJAN',f(){const out=outNode(),a=src('white'),b=src('brown'),g1=A.createGain();g1.gain.value=.22;a.connect(filt('highpass',900)).connect(filt('lowpass',7000)).connect(g1).connect(out);
   const g2=A.createGain();g2.gain.value=.35;b.connect(filt('lowpass',500)).connect(g2).connect(out);return ender(out,[a,b],[])}},
 {n:'ANGIN',f(){const out=outNode(),a=src('brown'),bp=filt('bandpass',380,.8),g=A.createGain();g.gain.value=.5;a.connect(bp).connect(g).connect(out);
   const l1=A.createOscillator(),lg=A.createGain();l1.frequency.value=.07;lg.gain.value=.35;l1.connect(lg).connect(g.gain);
   const l2=A.createOscillator(),lg2=A.createGain();l2.frequency.value=.05;lg2.gain.value=180;l2.connect(lg2).connect(bp.frequency);l1.start();l2.start();return ender(out,[a,l1,l2],[])}}
];
let stn=0;
function drawFm(){$('#fmlabel').textContent='FM · '+STN[stn].n;$('#vol').value=S.snd.vol}
$('#fm').onclick=()=>{ctx();stn=(stn+1)%STN.length;if(cur){cur.stop();cur=null}if(A&&STN[stn].f)cur=STN[stn].f();S.snd.st=stn;save();drawFm()};
$('#vol').oninput=e=>{S.snd.vol=+e.target.value;if(master)master.gain.setTargetAtTime(S.snd.vol/100*.8,A.currentTime,.05)};
$('#vol').onchange=()=>save();

/* ---------- kemajuan ---------- */
function drawProg(){const n=S.pomo[TODAY]||0,m=Math.floor((S.fsec[TODAY]||0)/60),d=Math.max(S.tdone[TODAY]||0,S.todos.filter(t=>t.d&&t.dd===TODAY).length);$('#g1').textContent=n+' sesi fokus';$('#g2').textContent=m+' menit fokus';$('#g3').textContent=d+' tugas selesai'}

/* ---------- jurnal ---------- */
const FACES=[['Gembira','#ffd84a','M30 58 q20 22 40 0'],['Baik','#ffe27a','M32 60 q18 12 36 0'],['Biasa','#f2e6c8','M32 64 h36'],['Sedih','#bfe3f5','M32 68 q18 -12 36 0'],['Tertekan','#fbb8cc','M30 66 q5 -6 10 0 t10 0 t10 0 t10 0']];
const faceSvg=(c,m)=>'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="'+c+'" stroke="#2a1d14" stroke-width="5"/><circle cx="36" cy="42" r="5" fill="#2a1d14"/><circle cx="64" cy="42" r="5" fill="#2a1d14"/><path d="'+m+'" fill="none" stroke="#2a1d14" stroke-width="5" stroke-linecap="round"/></svg>';
let jd=TODAY;
const je=k=>S.journal[k]||{mood:-1,g:['','',''],t:''};
function setJ(f){const e=Object.assign({},je(jd),f);if(!e.t.trim()&&e.mood<0&&!e.g.some(x=>x.trim()))delete S.journal[jd];else S.journal[jd]=e;save()}
function drawJ(){
  const d=pk(jd),e=je(jd);
  $('#jdate').textContent=d.getDate()+' '+BULAN[d.getMonth()];$('#jwk').textContent=HARI[d.getDay()]+' · '+d.getFullYear()+(jd===TODAY?' · hari ini':'');
  $('#faces').innerHTML=FACES.map((f,i)=>'<button data-i="'+i+'" aria-pressed="'+(e.mood===i)+'">'+faceSvg(f[1],f[2])+f[0]+'</button>').join('');
  const g=e.g||['','',''];
  if(!$('#grat').children.length)$('#grat').innerHTML=[0,1,2].map(i=>'<label>'+(i+1)+'.<input data-i="'+i+'" aria-label="Syukur '+(i+1)+'"></label>').join('');
  document.querySelectorAll('#grat input').forEach((inp,i)=>{if(document.activeElement!==inp)inp.value=g[i]||''});
  if(document.activeElement!==$('#jtext'))$('#jtext').value=e.t||'';
  const w=(e.t||'').trim()?(e.t||'').trim().split(/\s+/).length:0;$('#jwc').textContent=w?w+' kata':'';
  $('#jnext').disabled=jd>=TODAY;$('#jnext').style.opacity=jd>=TODAY?.4:1;
  $('#jmh').textContent=BULAN[d.getMonth()]+' '+d.getFullYear();
  const cells=monthCells(d.getFullYear(),d.getMonth()).filter((c,i)=>i<35||!c.o);
  $('#jcal').innerHTML=HDR+cells.map(c=>'<button data-k="'+c.k+'" class="'+[c.o?'o':'',c.k===jd?'t':'',S.journal[c.k]?'has':''].join(' ')+'" '+(c.k>TODAY?'disabled':'')+'>'+c.n+'</button>').join('');
}
$('#faces').onclick=e=>{const b=e.target.closest('[data-i]');if(!b)return;const i=+b.dataset.i;setJ({mood:je(jd).mood===i?-1:i});drawJ();drawCal()};
$('#grat').addEventListener('input',e=>{const i=+e.target.dataset.i,g=(je(jd).g||['','','']).slice();g[i]=e.target.value;setJ({g})});
$('#jtext').addEventListener('input',e=>{setJ({t:e.target.value});const t=e.target.value.trim();$('#jwc').textContent=t?t.split(/\s+/).length+' kata':''});
$('#jcal').onclick=e=>{const b=e.target.closest('[data-k]');if(!b||b.disabled)return;jd=b.dataset.k;drawJ()};
$('#jprev').onclick=()=>{jd=addDays(jd,-1);drawJ()};
$('#jnext').onclick=()=>{if(jd<TODAY){jd=addDays(jd,1);drawJ()}};
$('#jopen').onclick=()=>{jd=TODAY;drawJ();$('#jov').classList.add('open');setTimeout(()=>$('#jtext').focus(),50)};
const jclose=()=>$('#jov').classList.remove('open');
$('#jclose').onclick=jclose;$('#jov').onclick=e=>{if(e.target.id==='jov')jclose()};
document.addEventListener('keydown',e=>{if(e.key==='Escape')jclose()});


/* ---------- Google Calendar (melalui skrip Web app pengguna) ---------- */
const LOCALFILE=WALL||location.protocol==='file:';
const gstat=t=>{$('#gstat').textContent=t};
function drawG(){const on=!!(S.gcal&&S.gcal.url);$('#gbtn').classList.toggle('on',on);$('#gurl').value=on?S.gcal.url:'';
  if(!LOCALFILE)gstat('Sinkronisasi hanya berfungsi di versi wallpaper (Lively).');
  else if(on&&S.gcal.at){const d=new Date(S.gcal.at);gstat('Terakhir: '+pad(d.getHours())+':'+pad(d.getMinutes()))}else if(!on)gstat('Belum terhubung.')}
async function gsync(){
  if(!S.gcal||!S.gcal.url||!LOCALFILE)return;
  gstat('Menyinkronkan…');
  try{const r=await fetch(S.gcal.url+(S.gcal.url.includes('?')?'&':'?')+'t='+Date.now());const j=await r.json();
    if(!j||!Array.isArray(j.events))throw new Error('format');
    S.gcal.ev=j.events.filter(e=>e&&/^\d{4}-\d\d-\d\d$/.test(String(e.d))).slice(0,400).map(e=>({d:String(e.d),t:String(e.t||'(tanpa judul)').slice(0,120),tm:/^\d\d:\d\d$/.test(String(e.tm))?String(e.tm):''}));
    S.gcal.at=Date.now();save();drawCal();drawG();
  }catch(e){gstat('Gagal terhubung. Periksa tautan dan akses "Anyone".')}
}
$('#gbtn').onclick=()=>{$('#gpanel').hidden=!$('#gpanel').hidden;drawG()};
$('#gon').onclick=()=>{const m=$('#gurl').value.match(/https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec/);if(!m){gstat('Tautan tidak dikenali. Pastikan berakhir dengan /exec');return}const u=m[0];$('#gurl').value=u;
  S.gcal={url:u,ev:[],at:0};S.gcalOff=false;save();drawG();gsync()};
$('#goff').onclick=()=>{S.gcal=null;S.gcalOff=true;save();drawG();drawCal();gstat('Terputus.')};
setInterval(gsync,15*60*1000);

/* ---------- TV YouTube ---------- */
function parseYT(u){u=String(u).trim();let m,id='',list='';
  try{const x=new URL(u);if(!/(^|\.)youtube\.com$|(^|\.)youtu\.be$|youtube-nocookie\.com$/.test(x.hostname))return null;
    list=x.searchParams.get('list')||'';
    if(x.hostname.endsWith('youtu.be'))id=x.pathname.slice(1,12);
    else if(x.searchParams.get('v'))id=x.searchParams.get('v');
    else if(m=x.pathname.match(/\/(?:shorts|live|embed)\/([\w-]{11})/))id=m[1];
  }catch(e){return null}
  if(id&&!/^[\w-]{11}$/.test(id))id='';if(list&&!/^[\w-]{10,64}$/.test(list))list='';
  if(!id&&!list)return null;return{v:id,l:list}}
let tvOn=false,tvMuted=false;
const ytCur=()=>{const a=S.yt||[];if(!a.length)return null;S.ytI=((+S.ytI||0)%a.length+a.length)%a.length;return a[S.ytI]};
function drawTV(){const c=ytCur(),scr=$('#scr');
  $('#tvauto').setAttribute('aria-pressed',!!S.ytAuto);$('#tvname').textContent=c?(c.n||'SALURAN '+(S.ytI+1)).toUpperCase():'TIDAK ADA SALURAN';$('#tvdel').hidden=!c;$('#tvstop').hidden=!tvOn;
  if(!c){scr.innerHTML='<div class="msg">Tekan <b>+ saluran</b> dan tempel tautan video atau playlist YouTube.</div>';return}
  const watch='https://www.youtube.com/'+(c.v?'watch?v='+c.v+(c.l?'&list='+c.l:''):'playlist?list='+c.l);
  if(tvOn&&LOCALFILE){const src='https://www.youtube-nocookie.com/embed/'+(c.v?c.v+'?':'videoseries?list='+c.l+'&')+(c.v&&c.l?'list='+c.l+'&':'')+'autoplay=1&rel=0&playsinline=1'+(tvMuted?'&mute=1':'');
    scr.innerHTML='<iframe src="'+esc(src)+'" title="YouTube" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>';return}
  const thumb=c.v&&LOCALFILE?'<img alt="" onerror="this.remove()" src="https://i.ytimg.com/vi/'+esc(c.v)+'/hqdefault.jpg">':'';
  scr.innerHTML=LOCALFILE?thumb+'<button class="play" id="tvplay" aria-label="Putar"><svg viewBox="0 0 24 24"><path d="M6 4l14 8-14 8z" fill="currentColor"/></svg></button>'
    :'<div class="msg">Video dapat diputar langsung di versi wallpaper.<br><a href="'+esc(watch)+'" target="_blank" rel="noopener">Buka di YouTube ↗</a></div>';
}
$('#scr').addEventListener('click',e=>{if(e.target.closest('#tvplay')){tvOn=true;tvMuted=false;drawTV()}});
$('#tvauto').onclick=()=>{S.ytAuto=!S.ytAuto;save();if(S.ytAuto&&LOCALFILE&&!tvOn){tvOn=true;tvMuted=true}drawTV()};
$('#tvstop').onclick=()=>{tvOn=false;drawTV()};
$('#tvprev').onclick=()=>{if(!(S.yt||[]).length)return;S.ytI=(+S.ytI||0)-1;tvOn=false;ytCur();save();drawTV()};
$('#tvnext').onclick=()=>{if(!(S.yt||[]).length)return;S.ytI=(+S.ytI||0)+1;tvOn=false;ytCur();save();drawTV()};
$('#tvadd').onclick=()=>{$('#tvform').hidden=!$('#tvform').hidden;if(!$('#tvform').hidden)$('#tvurl').focus()};
$('#tvform').onsubmit=e=>{e.preventDefault();const p=parseYT($('#tvurl').value);if(!p){$('#tvurl').value='';$('#tvurl').placeholder='tautan YouTube tidak valid — coba lagi';return}
  S.yt=(S.yt||[]).concat({v:p.v,l:p.l,n:$('#tvlbl').value.trim().slice(0,40)});S.ytI=S.yt.length-1;$('#tvurl').value='';$('#tvlbl').value='';$('#tvform').hidden=true;tvOn=false;save();drawTV()};
$('#tvdel').onclick=()=>{const c=ytCur();if(!c)return;S.yt.splice(S.ytI,1);tvOn=false;save();drawTV()};


/* ---------- polaroid: gambar sendiri ---------- */
const POLDEF=[...document.querySelectorAll('.pol .ph')].map(p=>p.innerHTML);
let picSlot=0;
function drawPics(){document.querySelectorAll('.pol').forEach(el=>{const i=+el.dataset.i,src=(S.pics||[])[i],ph=el.querySelector('.ph');
  const ok=typeof src==='string'&&/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(src);
  ph.innerHTML=ok?'<img alt="Gambar '+(i+1)+'" src="'+src+'">':POLDEF[i];el.querySelector('.px').hidden=!ok})}
function pickPic(i){picSlot=i;$('#picin').value='';$('#picin').click()}
document.querySelectorAll('.pol').forEach(el=>{
  el.addEventListener('click',e=>{const i=+el.dataset.i;if(e.target.closest('.px')){(S.pics=S.pics||[])[i]=null;save();drawPics();return}pickPic(i)});
  el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pickPic(+el.dataset.i)}});
});
$('#picin').onchange=async()=>{const f=$('#picin').files[0];if(!f||!/^image\//.test(f.type))return;
  try{const bmp=await createImageBitmap(f),c=document.createElement('canvas'),N=360;c.width=c.height=N;const x=c.getContext('2d'),m=Math.min(bmp.width,bmp.height);
    x.drawImage(bmp,(bmp.width-m)/2,(bmp.height-m)/2,m,m,0,0,N,N);
    (S.pics=S.pics||[])[picSlot]=c.toDataURL('image/jpeg',.82);save();drawPics();
  }catch(e){status('Gambar tidak dapat dibaca')}};


/* ---------- kartu kata semangat ---------- */
const MOTTOS=[['sedikit-sedikit,','lama-lama menjadi bukit'],['di mana ada kemauan,','di situ ada jalan'],['berakit-rakit ke hulu,','berenang-renang ke tepian'],
  ['belakang parang,','kalau diasah pun tajam'],['satu langkah kecil,','tetap sebuah kemajuan'],['istirahat bila lelah,','bukan berhenti'],
  ['lakukan yang terbaik,','sisanya serahkan pada Allah'],['hari ini lelah,','besok bangga']];
function drawMotto(){const m=S.motto&&S.motto.a!==undefined?S.motto:{a:MOTTOS[0][0],b:MOTTOS[0][1]};
  if(document.activeElement!==$('#mta'))$('#mta').textContent=m.a;if(document.activeElement!==$('#mtb'))$('#mtb').textContent=m.b}
$('#mnext').onclick=e=>{e.stopPropagation();const i=((+S.mottoI||0)+1)%MOTTOS.length;S.mottoI=i;S.motto={a:MOTTOS[i][0],b:MOTTOS[i][1]};save();drawMotto()};
$('#medit').onclick=e=>{e.stopPropagation();const card=$('#mta').closest('.motto'),on=!card.classList.contains('editing');
  card.classList.toggle('editing',on);['#mta','#mtb'].forEach(q=>{if(on)$(q).setAttribute('contenteditable','plaintext-only');else $(q).removeAttribute('contenteditable')});
  $('#medit').textContent=on?'✓':'✎';if(on){$('#mta').focus()}else saveMotto()};
function saveMotto(){S.motto={a:$('#mta').textContent.trim().slice(0,40)||' ',b:$('#mtb').textContent.trim().slice(0,60)};save()}
['#mta','#mtb'].forEach(q=>{$(q).addEventListener('input',saveMotto);$(q).addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();if(q==='#mta')$('#mtb').focus();else $('#medit').click()}})});

/* ---------- mulai ---------- */
function all(){drawMotto();drawPics();drawTodos();drawNotes();drawCal();drawG();drawTV();drawTimer();drawFm();drawProg();$('#sample').textContent=S.sample?'Tugas, catatan, dan agenda adalah contoh — ubah atau hapus sesuka hati.':''}
if(S.ytAuto&&LOCALFILE&&(S.yt||[]).length){tvOn=true;tvMuted=true}
all();
if(LOCALFILE)gsync();
status(WALL?'tersimpan di komputer ini':'tersimpan');
(async()=>{
  try{
    if(!window.claude||!window.claude.use)return;
    const [db,user]=await Promise.all([claude.use('db'),claude.use('user')]);
    if(db&&user){const id=await user.id();if(id){const r=db.collection('data/users/'+id).doc('papan');
      const snap=await r.get();const v=snap&&(typeof snap.data==='function'?snap.data():snap);ref=r;
      if(v&&v.todos){S=v;S.sample=false;norm();try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}all();status('tersimpan')}else if(!S.sample)flush();}}
    const D=await claude.use('desktop');
    if(D&&D.install&&!D.fs&&(await D.install.state())==='available'){$('#install').hidden=false;$('#install').onclick=()=>D.install.request().catch(()=>{})}
  }catch(e){}
})();
}

