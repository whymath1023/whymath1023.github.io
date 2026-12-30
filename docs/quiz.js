{const qs=[...document.querySelectorAll('.q')],A=new Map,$=i=>document.getElementById(i);
const sum=()=>{const bad=qs.filter(q=>A.get(q)===false);$('sc').textContent=[...A.values()].filter(Boolean).length;const w=$('weak');w.textContent='';
if(!A.size)w.textContent='문제를 풀면 다시 볼 유형이 여기에 모여요.';else if(!bad.length)w.textContent=A.size===qs.length?'모두 맞았어요!':'아직 틀린 문제가 없어요.';
else{w.append('다시 볼 유형');const u=document.createElement('ul');for(const q of bad){const l=document.createElement('li'),a=document.createElement('a');a.className='l';a.href='#'+q.id;a.textContent=q.querySelector('h3').textContent;l.append(a);u.append(l)}w.append(u)}};
for(const q of qs)q.querySelector('.ch').onclick=e=>{const b=e.target.closest('button');if(!b||A.has(q))return;const ok=b.dataset.ok==='1',bs=[...q.querySelectorAll('.ch button')];A.set(q,ok);q.classList.add(ok?'good':'bad');
for(const x of bs){x.disabled=true;if(x.dataset.ok==='1')x.classList.add('ok')}if(!ok){b.classList.add('no');q.querySelector(`[data-c="${bs.indexOf(b)}"]`).hidden=false}
const r=q.querySelector('.r');r.hidden=false;r.textContent=ok?'맞았어요':'틀렸어요';q.querySelector('details').open=true;sum()};
$('again').onclick=()=>{A.clear();for(const q of qs){q.classList.remove('good','bad');for(const b of q.querySelectorAll('.ch button')){b.disabled=false;b.className=''}for(const p of q.querySelectorAll('.r,.w'))p.hidden=true;q.querySelector('details').open=false}sum();qs[0].scrollIntoView()}}
