"""units/*.py -> docs/cards/ (문제 카드 이미지, 게시 목록 cards.json). 내용이 바뀐 카드만 다시 그린다.
사용: python3 build.py && python3 ads/cards.py"""
import hashlib,importlib,json,pathlib,sys
from itertools import zip_longest
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT))
from build import BASE,CSS,M
OUT=ROOT/'docs/cards'
HOOK=['틀린 답을 골라도 괜찮아요. 왜 틀렸는지 바로 알려줘요.','답을 고르면 바로 채점하고, 틀린 이유까지 알려줘요.','내가 고른 답이 왜 틀렸는지 확인해 보세요.']
STYLE='''html,body{width:1080px;height:1080px}body{background:#fff;color:#1a2140;color-scheme:light;font-size:38px;line-height:1.55;display:flex;flex-direction:column}
.hd{background:#1f3f8f;color:#fff;padding:44px 64px 40px;font-size:34px}.hd b{display:block;font-size:56px;font-weight:900;line-height:1.25}
.bd{flex:1;padding:0 64px;display:flex;flex-direction:column;justify-content:center;gap:40px}.bd .m{font-size:46px;margin:0}
ol{list-style:none;margin:0;padding:0;display:grid;gap:18px}li{border:3px solid #c5cbdf;border-radius:12px;padding:14px 28px}
.ft{padding:0 64px 44px;font-size:28px;display:flex;justify-content:space-between}.ft b{color:#1f3f8f}.o{white-space:nowrap}'''
html=lambda head,body,extra='':f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><style>{CSS}{STYLE}{extra}</style><body><div class="hd">{head}</div><div class="bd">{body}</div><div class="ft"><b>왜 틀렸을까 수학</b><span>AI를 활용해 만든 무료 문제</span></div>'
def cards(u):
    for n,q in enumerate(u.Q,1):
        if hasattr(u,'G'):
            kind,ty,ask,hint=f'중{u.G}',q[0],q[1],q[4]
            body=f'<p class="m">{M(ask)}</p><ol>'+''.join(f'<li>{M(c)}</li>' for c,_ in q[2])+'</ol>'
            head=f'{kind} {u.NAME}<b>{ty}</b>';hook=HOOK[n%3]
            if '$' in hint: hint='' # 수식은 글로 옮기지 않는다
        else:
            lv,ty,ask,_,v,_=q
            if v is None or len(ask)>130 or 'class="box"' in ask: continue # 논술형과 긴 문제는 카드에 담지 않는다
            kind,hint=u.KIND,'';body=f'<p class="m">{M(ask)}</p>';head=f'{kind} · 난이도 {lv}<b>{ty}</b>';hook='답을 넣으면 바로 채점하고, 짧은 풀이도 볼 수 있어요.'
        url=f'{BASE}{u.SLUG}/#q{n}'
        text=f'[{kind}] {ty}\n\n{hook}\n'+(f'힌트: {hint}\n' if hint else '')+f'\n{url}\n\nAI를 활용해 만든 무료 문제예요. 가입은 필요 없어요.'
        assert len(text)<=500,url
        yield {'id':f'{u.SLUG}-{n}','url':url,'text':text,'alt':f'{kind} 수학 문제 카드: {ty}','html':html(head,body)}
def main():
    us=[importlib.import_module('units.'+p.stem) for g in('m*.py','h*.py') for p in sorted((ROOT/'units').glob(g))]
    q=[c for row in zip_longest(*map(cards,us)) for c in row if c] # 학년이 번갈아 나오게
    og={'id':'og','html':html('틀린 답을 고르면<b>왜 틀렸을까?</b>','<p class="m">틀린 이유를 알려주는<br>중·고등 수학 문제</p>','html,body{width:1200px;height:630px}.hd b{font-size:96px}.bd .m{font-size:60px;line-height:1.35}')}
    OUT.mkdir(parents=True,exist_ok=True);f=OUT/'cards.json'
    old=json.loads(f.read_text(encoding='utf-8'))['hash'] if f.exists() else {}
    new={c['id']:hashlib.sha256(c['html'].encode()).hexdigest()[:12] for c in q+[og]}
    todo=[c for c in q+[og] if old.get(c['id'])!=new[c['id']] or not (OUT/f"{c['id']}.png").exists()]
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page()
        for c in todo:
            g.set_viewport_size({'width':1200,'height':630} if c is og else {'width':1080,'height':1080})
            g.set_content(c['html'])
            assert g.evaluate("document.fonts.ready.then(()=>[...document.fonts].some(f=>f.family.includes('Noto Sans KR')&&f.status=='loaded'))"),'글꼴을 불러오지 못함'
            for z in(1,.9,.8,.7): # 긴 문제는 본문을 줄여 맞춘다
                g.evaluate('z=>{document.querySelector(".bd").style.zoom=z}',z)
                over=g.evaluate("(()=>{const b=document.querySelector('.bd').getBoundingClientRect(),f=document.querySelector('.ft').getBoundingClientRect();return f.bottom>innerHeight+1||[...document.querySelectorAll('.bd *')].some(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth-40||r.top<b.top+8||r.bottom>f.top-8})})()")
                if not over: break
            assert not over,('카드에 넘침',c['id'])
            if z<1: print('글자 줄임',c['id'],z)
            g.screenshot(path=str(OUT/f"{c['id']}.png"))
    for x in OUT.glob('*.png'):
        if x.stem not in new: x.unlink()
    f.write_text(json.dumps({'hash':new,'cards':[{k:c[k] for k in('id','url','text','alt')} for c in q]},ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print(f'카드 {len(q)}장, 새로 그린 이미지 {len(todo)}장')
if __name__=='__main__': main()
