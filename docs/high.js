for(const f of document.querySelectorAll('.ans'))f.onsubmit=e=>{e.preventDefault();const r=f.nextElementSibling,v=f.querySelector('input').value.trim().replace(/[−–]/g,'-');
if(!/^-?\d+$/.test(v)){r.textContent='정수로 입력해 주세요.';return}const ok=+v===+f.dataset.v,c=f.closest('.q').classList;c.toggle('good',ok);c.toggle('bad',!ok);r.textContent=ok?'맞았어요':'틀렸어요. 풀이를 보기 전에 한 번 더 풀어보세요.'}
