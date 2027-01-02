"""units/*.py -> docs/ (GitHub Pages). 정답 검산이 하나라도 실패하면 아무것도 쓰지 않는다."""
import json,re,sys,html,importlib,pathlib,datetime
ROOT=pathlib.Path(__file__).parent;OUT=ROOT/'docs'
BASE='https://whymath1023.github.io/'
INDEXNOW='22e7cab15271931ea752d19047aaffeb' # 검색엔진에 새 글을 알릴 때 쓰는 공개 확인용 값. 비밀이 아니다.
PLAN={1:['소인수분해','정수와 유리수','문자와 식','일차방정식','좌표평면과 그래프'],2:['유리수와 순환소수','식의 계산','일차부등식','연립방정식','일차함수'],3:['제곱근과 실수','다항식의 곱셈과 인수분해','이차방정식','이차함수']}
# 고등 단원 순서. 새 단원은 HORDER대로 과목을 돌아가며, 과목 안에서는 앞에서부터 하나씩 만든다.
HPLAN={'공통수학1':['다항식의 연산','나머지정리와 인수분해','복소수와 이차방정식','이차방정식과 이차함수','여러 가지 방정식과 부등식','순열과 조합','행렬과 그 연산'],
 '공통수학2':['평면좌표와 직선의 방정식','원의 방정식','도형의 이동','집합','명제','함수','유리함수와 무리함수'],
 '대수':['지수와 로그','지수함수와 로그함수','삼각함수','사인법칙과 코사인법칙','등차수열과 등비수열','수열의 합과 수학적 귀납법'],
 '미적분Ⅰ':['함수의 극한','함수의 연속','미분계수와 도함수','도함수의 활용','부정적분과 정적분','정적분의 활용'],
 '확률과 통계':['여러 가지 순열과 중복조합','이항정리','확률의 뜻과 활용','조건부확률','확률분포','통계적 추정']}
HORDER=[['공통수학1','공통수학2'],['대수'],['미적분Ⅰ'],['확률과 통계']] # 공통수학2는 공통수학1이 끝난 뒤
def next_high(done):
    """다음에 만들 고등 단원 (과목, 이름). 만든 수가 가장 적은 묶음이 먼저다. 모두 있으면 None"""
    G=[[(b,n) for b in g for n in HPLAN[b]] for g in HORDER]
    G=[(sum(x in done for x in g),i,next(x for x in g if x not in done)) for i,g in enumerate(G) if any(x not in done for x in g)]
    return min(G)[2] if G else None
SV='<svg viewBox="0 0 10 20" preserveAspectRatio="none" aria-hidden="true"><path d="M.3 12.5 2.6 11 5.6 19.2 10 .7"/></svg>'
def math(s):
    """$...$ 안의 문법: r{x} 루트, f{a}{b} 분수, d{3} 순환소수 점, ^2 또는 ^{12} 지수"""
    out=[];i=0;prev='o'
    def grp(i):
        assert s[i]=='{',s;d=1;j=i+1
        while d: d+={'{':1,'}':-1}.get(s[j],0);j+=1
        return s[i+1:j-1],j
    while i<len(s):
        c=s[i]
        if s.startswith(('r{','f{','d{'),i):
            a,i=grp(i+1)
            if c=='r': out.append(f'<span class="rt" role="img" aria-label="루트 {html.escape(re.sub(r"[{}]"," ",a))}">{SV}<span class="sr">√</span><span class="rb">{math(a)}</span></span>')
            elif c=='d': out.append(f'<span class="dt">{a}</span>')
            else: b,i=grp(i);out.append(f'<span class="fr"><span>{math(a)}</span><span>{math(b)}</span></span>')
            prev='v';continue
        if s.startswith('log',i): out.append('<span>log</span>');i+=3;prev='o';continue
        if c=='_':
            if s[i+1]=='{': a,i=grp(i+1)
            else: a=s[i+1];i+=2
            out.append(f'<sub>{math(a)}</sub>');prev='v';continue
        if c=='^':
            if s[i+1]=='{': a,i=grp(i+1)
            else: a=s[i+1];i+=2
            out.append(f'<sup>{math(a)}</sup>');prev='v';continue
        if c in '+−×÷=<>≤≥≠':
            e=html.escape(c)
            out.append(e+'&#8288;' if c=='−' and prev=='o' else f'<span class="o">{e}</span>');prev='o'
        elif c=='±': out.append('±&#8288;');prev='o'
        elif c in '(,|' and (c!='|' or prev=='o'): out.append(c+(' ' if c==',' else ''));prev='o'
        elif c==' ': pass
        elif c.isascii() and c.isalpha() or c in 'πα': out.append(f'<i>{c}</i>');prev='v'
        else: out.append(html.escape(c));prev='v'
        i+=1
    return ''.join(out)
def M(t):
    assert t.count('$')%2==0,t
    return re.sub(r'\$(.+?)\$',lambda m:f'<span class="mx">{math(m[1])}</span>',t)
plain=lambda t:re.sub(r'<[^>]+>','',t).replace('$','')
def ld(**k): return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**k},ensure_ascii=False).replace('</','<\\/')+'</script>'
SITE={'@type':'Organization','name':'왜 틀렸을까 수학','url':BASE}
def page(path,title,desc,body,depth,day=None,h1=None,extra=''):
    """day가 있으면 블로그 글로 보고 제목과 날짜를 검색엔진용 정보로도 넣는다."""
    if day: extra+=f'<meta property="article:published_time" content="{day}">'+ld(**{'@type':'BlogPosting','headline':h1,'description':desc,'datePublished':str(day),'inLanguage':'ko','image':BASE+'blog/og.png','mainEntityOfPage':BASE+path,'author':SITE,'publisher':SITE,'isAccessibleForFree':True})
    up='../'*depth
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>{title}</title><meta name="description" content="{html.escape(desc)}"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="google-site-verification" content="AmO_fB2Vdtj6MsqUxRJvRIEspNm5RPhr2lLK418Mt1Q">
<meta name="google-site-verification" content="h-6Idn_4oPC2HS6bXIvs9THONOThYiX6Czvnk90rQpY">
<meta name="naver-site-verification" content="fe33139ffab2b71b2fc44eff137e6f742bb3c2b1">
<link rel="canonical" href="{BASE}{path}"><meta property="og:title" content="{title}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:site_name" content="왜 틀렸을까 수학"><meta property="og:type" content="{'article' if day else 'website'}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}blog/og.png">
<link rel="alternate" type="application/rss+xml" title="왜 틀렸을까 수학 블로그" href="{BASE}blog/rss.xml"><link rel="icon" href="{up}icon.svg"><link rel="stylesheet" href="{up}style.css">{extra}</head><body>
<nav><a href="{up or './'}"><b>왜 틀렸을까 수학</b></a><span><a href="{up}blog/">블로그</a><a href="{up}about/">소개</a></span></nav>
{body}
<footer>AI를 활용해 만든 학습 자료예요. 정답은 프로그램으로 검산해요. <a href="{up}about/">잘못된 곳 알리기</a></footer></body></html>
'''
def reads(u):
    return '<section><h2>헷갈리는 점 읽기</h2><ul class="pl">'+''.join(f'<li><a href="../blog/{b[0]}/">{b[1]}</a></li>' for b in u.BLOG)+'</ul></section>' if hasattr(u,'BLOG') else ''
def unit(u):
    qs=''
    for n,(t,q,ch,s,k) in enumerate(u.Q,1):
        cs=''.join(f'<button type="button" id="q{n}c{j}" data-ok="{int(w is None)}">{M(c)}</button>' for j,(c,w) in enumerate(ch))
        ws=''.join(f'<p class="w" data-c="{j}" hidden><b>왜 틀렸을까?</b> {M(w)}</p>' for j,(c,w) in enumerate(ch) if w)
        qs+=f'''<section class="q" id="q{n}"><b class="n">{n}</b><div><h3>{t}</h3><p class="m">{M(q)}</p><div class="ch">{cs}</div><div class="fb" aria-live="polite"><p class="r" hidden></p>{ws}<details><summary>풀이 보기</summary><p>{M(s)}</p><p><b>기억할 것</b> {M(k)}</p></details></div></div></section>
'''
    body=f'''<header class="top"><p>중{u.G} 수학</p><h1>{u.NAME}</h1><p>{u.DESC}. 답을 고르면 바로 채점하고, 틀린 답마다 이유를 알려줘요.</p></header>
<main><h2>이 단원에서 자주 하는 실수</h2><ul class="mis">{''.join(f'<li>{M(x)}</li>' for x in u.MISTAKES)}</ul>
<h2>문제 {len(u.Q)}개</h2>{qs}
<section class="res"><h2>내 결과</h2><p class="sc"><span id="sc">0</span> / {len(u.Q)}</p><div id="weak" aria-live="polite">문제를 풀면 다시 볼 유형이 여기에 모여요.</div><button type="button" id="again">처음부터 다시 풀기</button> <a class="btn" href="../">다른 단원 보기</a></section>{reads(u)}</main><script src="../quiz.js"></script>'''
    return page(f'{u.SLUG}/',f'중{u.G} {u.NAME} 문제와 틀리는 이유 | 왜 틀렸을까 수학',f'중{u.G} 수학 {u.NAME} 문제 {len(u.Q)}개를 무료로 풀어보세요. 틀린 답을 고르면 왜 틀렸는지 바로 알려줍니다. {u.DESC}.',body,1)
def high(u):
    qs=''
    for n,(lv,t,q,a,v,s) in enumerate(u.Q,1):
        box=f'<form class="ans" data-v="{v}"><label for="h{n}">답</label><input id="h{n}" inputmode="text" autocomplete="off"><button>채점</button></form><p class="r" role="status"></p>' if v is not None else '<p class="t">논술형이에요. 종이에 끝까지 써 본 뒤 풀이를 확인하세요.</p>'
        qs+=f'''<section class="q h" id="q{n}"><b class="n">{n}</b><div><h3><span class="lv lv{'하중상도'.index(lv[0])}">{lv}</span> {t}</h3><div class="m">{M(q)}</div>{box}<details><summary>답과 풀이</summary><p><b>답</b> {M(a)}</p><div>{M(s)}</div></details></div></section>
'''
    body=f'''<header class="top"><p>{u.KIND} {getattr(u,'SUBJ','수학')}</p><h1>{u.NAME}</h1><p>{u.DESC}</p></header><main><p class="key"><b>하</b> 쉬운 3점 · <b>중</b> 어려운 3점~쉬운 4점 · <b>상</b> 어려운 4점 · <b>도전</b> 최고난도와 논술. 난이도는 추정이에요.</p>{qs}<a class="btn" href="../">다른 단원 보기</a>{reads(u)}</main><script src="../high.js"></script>'''
    return page(f'{u.SLUG}/',f'{u.KIND} {u.NAME} 문제'+(f' ({u.SUBJ})' if hasattr(u,'SUBJ') else '')+' | 왜 틀렸을까 수학',f'{u.KIND} 수학 {u.NAME}. {u.DESC}. 답을 넣으면 바로 채점하고 짧은 풀이를 볼 수 있습니다.',body,1)
def posts(us):
    """단원 파일의 BLOG를 글로 만든다. 최근 단원이 앞에 온다."""
    P=[]
    for u in us:
        if not hasattr(u,'BLOG'): print('블로그 글 없음:',u.SLUG);continue
        assert not hasattr(u,'G') or {n for b in u.BLOG for n in b[3]}==set(range(1,len(u.Q)+1)),('블로그에서 빠진 문제',u.SLUG)
        P+=[(u,datetime.date.fromisoformat(u.BLOG_DATE),*b) for b in u.BLOG]
    P.sort(key=lambda p:p[1],reverse=True);assert len({p[2] for p in P})==len(P),'주소가 겹침';return P
def lab(u): return f'중{u.G}' if hasattr(u,'G') else u.KIND
def lvs(qs): return ' · '.join(f'{v} {n}' for v in('하','중','상','도전') if (n:=sum(q[0]==v for q in qs)))
def hq(q,n,tip=''):
    """블로그에 싣는 고등 문제 하나"""
    lv,t,ask,a,_,s=q
    return f'<section class="h"><h2>{t}</h2><p class="t"><span class="lv lv{'하중상도'.index(lv[0])}">{lv}</span></p><div class="m">{M(ask)}</div>'+(f'<p class="w"><b>풀기 전에 생각할 것</b><br>{M(tip)}</p>' if tip else '')+f'<details><summary>답과 풀이</summary><p><b>답</b> {M(a)}</p><div>{M(s)}</div></details></section>'
def ad(hs): return f'<p>고등학생이라면 <a href="../high-school/">난이도별 고등 수학 문제 {sum(len(h.Q) for h in hs)}개</a>도 풀어보세요.</p>'
def highpost(p,P):
    u,day,slug,title,intro,ns=p;b=''.join(hq(u.Q[n-1],n,tip) for n,tip in ns);on={n for n,_ in ns}
    rest=''.join(f'<li><a href="../../{u.SLUG}/#q{n}">{q[1]}</a> ({q[0]})</li>' for n,q in enumerate(u.Q,1) if n not in on)
    more=''.join(f'<li><a href="../{x[2]}/">{x[3]}</a></li>' for x in P if not hasattr(x[0],'G') and x is not p)
    body=f'<main class="art"><p class="t">{u.KIND} 수학 · {u.NAME} · <time datetime="{day}">{day.year}년 {day.month}월 {day.day}일</time></p><h1>{title}</h1><p>{M(intro)}</p>{b}<h2>나머지 문제도 풀어보기</h2><p>같은 묶음의 다른 문제예요. 답을 넣으면 바로 채점하고 짧은 풀이를 볼 수 있어요. 무료이고 가입하지 않아도 돼요.</p><ul>{rest}</ul><p><a class="btn" href="../../{u.SLUG}/">{u.NAME} 풀러 가기</a></p><h2>이어서 읽기</h2><ul><li><a href="../high-school/">고등 수학 문제 전체 보기</a></li>{more}</ul></main>'
    return page(f'blog/{slug}/',f'{title} | {u.KIND} 수학',f'{u.KIND} {u.NAME}. '+text(intro),body,2,day,title)
def highad(hs,P):
    """고등 문제 소개 글. 단원이 늘면 개수와 목록이 저절로 바뀐다."""
    Q=[q for u in hs for q in u.Q];n=len(Q)
    li=''.join(f'<li><a href="../../{u.SLUG}/">{u.KIND} · {u.NAME}</a><span>{u.DESC}<br>{len(u.Q)}문제 ({lvs(u.Q)})</span></li>' for u in hs)
    more=''.join(f'<li><a href="../{x[2]}/">{x[3]}</a></li>' for x in P if not hasattr(x[0],'G'))
    k,q=next((k,q) for k,q in enumerate(hs[-1].Q,1) if q[4] is not None)
    body=f'''<main class="art"><h1>고등 수학 문제 {n}개, 난이도별로 무료로 풀어보세요</h1><p>왜 틀렸을까 수학에는 중학교 문제뿐 아니라 고등학교 문제도 있어요. 쉬운 3점 수준부터 논술 수준까지 섞여 있어서, 어디에서 막히는지 확인하기 좋아요. 가입하지 않아도 돼요.</p>
<h2>난이도는 네 단계예요</h2><ul><li><b>하</b> 모의고사와 수능의 쉬운 3점</li><li><b>중</b> 어려운 3점에서 쉬운 4점</li><li><b>상</b> 어려운 4점</li><li><b>도전</b> 최고난도와 대학 논술</li></ul><p>지금은 {lvs(Q)}문제가 있어요. 난이도는 추정이에요. 기출 문제를 옮긴 것이 아니라 새로 만든 문제예요.</p>
<h2>풀 수 있는 문제</h2><ul class="pl">{li}</ul><h2>한 문제 맛보기</h2>{hq(q,k).replace('<h2>','<h3><b>').replace('</h2>','</b></h3>')}<p><a class="btn" href="../../{hs[-1].SLUG}/">{hs[-1].NAME} 풀러 가기</a></p>
<h2>풀이 방법이 궁금하다면</h2><ul>{more}</ul></main>'''
    return page('blog/high-school/',f'고등 수학 난이도별 문제 {n}개 무료 | 왜 틀렸을까 수학',f'고등 수학 문제 {n}개를 쉬운 3점 수준부터 대학 논술 수준까지 난이도별로 무료로 풀어보세요. 답을 넣으면 바로 채점하고 풀이를 볼 수 있습니다.',body,2)
def post(p,P,hs):
    u,day,slug,title,intro,ns=p;b=''
    for n in ns:
        t,q,ch,s,k=u.Q[n-1]
        b+=f'<h2>{t}</h2><p class="m">{M(q)}</p><ul class="c">'+''.join(f'<li>{M(c)}</li>' for c,_ in ch)+'</ul>'
        b+='<h3><b>이 답을 골랐다면</b></h3>'+''.join(f'<p class="w"><b>{M(c.rstrip("."))}</b><br>{M(w)}</p>' for c,w in ch if w)
        b+=f'<p><b>정답</b> {next(M(c) for c,w in ch if w is None)}</p><p><b>풀이</b> {M(s)}</p><p><b>기억할 것</b> {M(k)}</p>'
    more=''.join(f'<li><a href="../{x[2]}/">{x[3]}</a></li>' for x in P if x[0] is u and x is not p)
    body=f'<main class="art"><p class="t">중{u.G} 수학 · {u.NAME} · <time datetime="{day}">{day.year}년 {day.month}월 {day.day}일</time></p><h1>{title}</h1><p>{M(intro)}</p>{b}<h2>직접 풀어보기</h2><p>같은 단원 문제 {len(u.Q)}개를 풀면 바로 채점하고, 틀린 답마다 이유를 알려줘요. 무료이고 가입하지 않아도 돼요.</p><p><a class="btn" href="../../{u.SLUG}/">{u.NAME} 문제 풀기</a></p><h2>이어서 읽기</h2><ul>{more}</ul>{ad(hs) if hs else ""}</main>'
    return page(f'blog/{slug}/',f'{title} | 중{u.G} 수학',f'중{u.G} {u.NAME}. '+text(intro),body,2,day,title)
def text(t):
    """검색 결과와 RSS에 쓸 글. 수식을 √9, 2³ 같은 일반 글자로 바꾼다."""
    t=t.replace('$','');t=re.sub(r'\^(?:\{(\d+)\}|(\d))',lambda m:(m[1] or m[2]).translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')),t)
    t=re.sub(r'r\{([^{}]*)\}',lambda m:'√'+(m[1] if m[1].isdecimal() else f'({m[1]})'),t)
    assert not re.search(r'[{}^]',t),('여는 글에는 간단한 수식만',t);return t
def blog(P,hs):
    li=lambda g:'<ul class="pl">'+''.join(f'<li><a href="{p[2]}/">{p[3]}</a><span>{lab(p[0])} · {p[0].NAME}</span></li>' for p in P if hasattr(p[0],'G')==g)+'</ul>'
    hi=f'<h2>고등 수학</h2><p><a class="btn" href="high-school/">고등 수학 문제 {sum(len(h.Q) for h in hs)}개 보기</a></p>{li(False)}' if hs else ''
    return page('blog/','중·고등 수학 자주 틀리는 문제와 푸는 법 | 왜 틀렸을까 수학 블로그','중학 수학에서 자주 하는 실수와 고등 수학 문제를 푸는 방법을 문제와 함께 설명합니다.',f'<main class="gr art"><section><h1>블로그</h1><p>자주 틀리는 이유와 푸는 방법을 문제와 함께 설명해요.</p>{hi}<h2>중학 수학</h2>{li(True)}</section></main>',1)
def reels():
    """인스타 릴스 문제의 풀이. reel.py가 만든 reels/solutions.json을 쓴다."""
    S=json.loads((ROOT/'reels/solutions.json').read_text(encoding='utf-8'));G={}
    for x in reversed(S): G.setdefault(x['subj'],[]).append(x)
    G={k:G[k] for k in ['공통수학1','공통수학2','대수','미적분','확률과통계'] if k in G}|G;nm=lambda k:k.replace('확률과통계','확률과 통계')
    nums=[x['n'] for x in reversed(S) if x['n']>=29] # 29번부터 영상에 번호가 나온다
    top=('<h2>번호로 찾기</h2><p class="jp">'+''.join(f'<a href="#n{n}">{n}번</a>' for n in nums)+'</p>' if nums else '')+('<h2>과목으로 찾기</h2><p class="jp">'+''.join(f'<a href="#s{i}">{nm(k)} {len(v)}</a>' for i,k in enumerate(G) for v in [G[k]])+'</p>')
    SP={'원의방정식':'원의 방정식','수열의합':'수열의 합','로그부등식':'로그 부등식','경우의수':'경우의 수','귀납적정의':'귀납적 정의','정적분으로정의된함수':'정적분으로 정의된 함수','독립사건':'독립사건'} # 해시태그라 붙여 쓴 말
    one=lambda x:f'<section class="rl" id="n{x["n"]}"><h3><b>{x["n"]}번</b> {SP.get(x["tag"],x["tag"])}</h3>{x["q"]}<details><summary>정답과 풀이 보기</summary><p class="w"><b>오답 {x["trap"]}</b><br>{x["why"]}</p><p><b>정답</b> {x["ans"]}</p><p><b>풀이</b> {x["sol"]}</p></details></section>'
    body=f'''<main class="art"><h1>릴스 문제 풀이</h1><p>인스타 릴스에 나온 10초 수학 문제 {len(S)}개예요. 정답과 함께 왜 틀렸는지도 적었어요.</p>{top}{''.join(f'<h2 id="s{i}">{nm(k)}</h2>'+''.join(map(one,v)) for i,(k,v) in enumerate(G.items()))}<h2>더 풀어보기</h2><p>난이도별로 나눈 고등 수학 문제도 있어요. 답을 넣으면 바로 채점해요.</p><p><a class="btn" href="../blog/high-school/">고등 수학 문제 고르기</a></p></main>'''
    return page('reels/',f'10초 수학 문제 {len(S)}개 정답과 풀이 | 왜 틀렸을까 수학',f'인스타 릴스에 나온 10초 수학 문제 {len(S)}개의 정답과 풀이. 자주 나오는 오답마다 왜 틀렸는지 설명합니다. 공통수학, 대수, 미적분, 확률과 통계.',body,1)
def rss(P):
    E=html.escape;D=lambda d:d.strftime('%a, %d %b %Y 09:00:00 +0900')
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>왜 틀렸을까 수학</title><link>{BASE}blog/</link><description>중·고등 수학에서 자주 틀리는 이유와 푸는 방법</description><language>ko</language>'+''.join(f'<item><title>{E(p[3])}</title><link>{BASE}blog/{p[2]}/</link><guid>{BASE}blog/{p[2]}/</guid><pubDate>{D(p[1])}</pubDate><description>{E(text(p[4]))}</description></item>\n' for p in P)+'</channel></rss>\n'
CSS='''@import url("https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&display=swap");
/* 채점한 시험지: 흰 종이, 검은 글씨, 빨간 펜 */
:root{color-scheme:light dark;--bg:#fff;--ink:#17181c;--red:#cf1f2e;--btn:#cf1f2e;--line:#b9bcc6;--dark:#17181c}
@media(prefers-color-scheme:dark){:root{--bg:#17181c;--ink:#f1f1ee;--red:#ff8088;--btn:#d42b3a;--line:#575a66;--dark:#282a32}}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "Noto Sans KR",sans-serif;word-break:keep-all}
main,footer{max-width:860px;margin-inline:auto}.top>*{max-width:824px;margin-inline:auto}nav{display:flex;justify-content:space-between;align-items:center;padding:6px max(18px,calc(50% - 412px));border-bottom:1px solid var(--ink)}nav a{color:inherit;text-decoration:none;padding:10px 0}nav span a{margin-left:20px}
a{color:inherit;text-decoration-color:var(--red);text-decoration-thickness:2px;text-underline-offset:4px}main{padding:12px 18px 40px}h1,h2{font-weight:900;line-height:1.2}h2{font-size:28px;margin:40px 0 14px}h3{font-size:15px;font-weight:400;margin:0}
.top{border-bottom:3px solid var(--ink);padding:38px 18px 40px}.top h1{font-size:clamp(36px,8vw,52px);margin-block:4px 12px}.top p{margin-block:0}
.mis li{margin-bottom:8px}.q{border-top:2px solid var(--ink);padding:22px 0 30px;display:grid;grid-template-columns:56px minmax(0,1fr)}.n{font-size:34px;font-weight:900;line-height:1.1;position:relative;height:38px;justify-self:start}.n:after{content:"";position:absolute;display:none}.good .n:after{display:block;left:50%;top:50%;width:46px;height:46px;margin:-24px 0 0 -23px;border:4px solid var(--red);border-radius:50%}.bad .n:after{display:block;left:50%;top:50%;width:54px;height:5px;margin:-3px 0 0 -27px;background:var(--red);border-radius:5px;transform:rotate(-48deg)}.m{font-size:19px;margin:4px 0 0}
.ch{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}button,.btn{font:inherit;min-height:48px;padding:9px 18px;border-radius:0;border:1.5px solid var(--ink);background:none;color:inherit;cursor:pointer;text-align:left}button:disabled{cursor:default;opacity:1;color:inherit}.ok{border:3px solid var(--ink)!important;font-weight:700}.no{border:3px solid var(--red)!important;color:var(--red)!important}:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.fb p{margin:12px 0 0}.r{font-weight:900;font-size:20px}.w{border:1.5px solid var(--red);padding:13px 15px}.w b{color:var(--red)}.art{max-width:680px}.art h1{font-size:clamp(28px,7vw,38px);margin:24px 0 8px}.art .m{margin:12px 0}.art .c{padding-left:1.2em}.art .w{padding:13px 15px;margin:10px 0}details{margin-top:12px}summary{cursor:pointer;padding:8px 0}
.res{background:var(--dark);color:#fff;padding:26px 24px 30px;margin-top:20px}.res h2{margin:0}.sc{font-size:56px;font-weight:900;margin:0;line-height:1.3}.res button,.btn{display:inline-block;background:var(--btn);color:#fff;border:0;border-radius:99px;padding:11px 22px;font-weight:700;text-decoration:none;margin-top:16px}.res a.l{color:#fff}
.pl{list-style:none;padding:0;margin:0 0 30px}.pl a{display:block;padding:12px 0;font-weight:700}.sj{font-size:20px;font-weight:900;margin:0 0 10px}.gr{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:30px}.gr ul{list-style:none;padding:0;margin:0}.gr li,.pl li{border-top:1px solid var(--line)}.gr li>*{display:block;padding:12px 0}.gr li a{font-weight:700}.gr span{opacity:.75}
footer{padding:24px 18px 40px;font-size:14px}.jp{display:flex;flex-wrap:wrap;gap:0 20px;margin:0}.jp a,.ig a{display:inline-block;padding:10px 0;font-weight:700}.ig{margin:0 0 14px}.rl{border-top:1.5px solid var(--ink);padding:18px 0 12px}.rl>p{margin:8px 0 0}
.mx{font-family:"Times New Roman",Georgia,serif;font-size:1.12em}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}.o{margin:0 .22em}.mx sup{font-size:.68em;line-height:0;margin-left:.05em}.rt{display:inline-block;position:relative;padding-left:.62em;white-space:nowrap;margin:0 .1em;line-height:1.2}.rt>svg{position:absolute;left:0;top:0;width:.62em;height:100%;overflow:visible}.rt path{fill:none;stroke:currentColor;stroke-width:1.5px;vector-effect:non-scaling-stroke;stroke-linejoin:round}.rb{display:inline-block;border-top:1.5px solid;padding:.08em .12em 0 .08em}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.25;margin:0 .15em}.fr>span+span{border-top:1.5px solid;padding-top:.08em}.dt{position:relative;display:inline-block}.dt:before{content:"";position:absolute;left:50%;top:.12em;width:.17em;height:.17em;margin-left:-.085em;border-radius:50%;background:currentColor}.mx sub{font-size:.68em;line-height:0}.lv{border:1.5px solid;border-radius:0;padding:1px 8px;font-weight:700}.lv2{background:var(--ink);color:var(--bg);border-color:var(--ink)}.lv3{background:var(--btn);color:#fff;border-color:var(--btn)}.ans{display:flex;gap:10px;align-items:center;margin-top:18px}.ans input{font:inherit;width:120px;min-height:48px;padding:8px 12px;border:1.5px solid var(--ink);border-radius:0;background:none;color:inherit}.h .r{margin:10px 0 0;min-height:1.6em}.t{font-size:15px}.key{font-size:15px;margin:24px 0}.box{display:block;border:1px solid var(--line);padding:12px;margin-top:10px;line-height:2.4}
.ex{border:1.5px solid var(--ink);outline:1px solid var(--line);outline-offset:-7px;padding:20px 22px;margin-top:26px!important}.ex p{margin:0}.my{display:flex;align-items:center;gap:16px;font-size:26px;margin-block:10px!important}.my small{font-size:15px}.x{position:relative;padding:0 6px}.x:after{content:"";position:absolute;left:-4px;right:-4px;top:50%;height:4px;background:var(--red);border-radius:4px;transform:rotate(-14deg)}.note{color:var(--red);font-weight:700}
.us{border-bottom:1.5px solid var(--ink)}.u{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 14px;align-items:center;padding:13px 0;border-top:1.5px solid var(--ink);text-decoration:none}.u small{grid-column:1/-1;font-size:15px;font-weight:700;color:var(--red)}.u b{font-size:20px;line-height:1.35}.u:hover b{text-decoration:underline;text-decoration-color:var(--red)}.wait{font-size:15px}.wait p{margin:4px 0 10px}
@media(min-width:760px){.us{display:grid;grid-template-columns:1fr 1fr;column-gap:36px}}
'''
JS='''{const qs=[...document.querySelectorAll('.q')],A=new Map,$=i=>document.getElementById(i);
const sum=()=>{const bad=qs.filter(q=>A.get(q)===false);$('sc').textContent=[...A.values()].filter(Boolean).length;const w=$('weak');w.textContent='';
if(!A.size)w.textContent='문제를 풀면 다시 볼 유형이 여기에 모여요.';else if(!bad.length)w.textContent=A.size===qs.length?'모두 맞았어요!':'아직 틀린 문제가 없어요.';
else{w.append('다시 볼 유형');const u=document.createElement('ul');for(const q of bad){const l=document.createElement('li'),a=document.createElement('a');a.className='l';a.href='#'+q.id;a.textContent=q.querySelector('h3').textContent;l.append(a);u.append(l)}w.append(u)}};
for(const q of qs)q.querySelector('.ch').onclick=e=>{const b=e.target.closest('button');if(!b||A.has(q))return;const ok=b.dataset.ok==='1',bs=[...q.querySelectorAll('.ch button')];A.set(q,ok);q.classList.add(ok?'good':'bad');
for(const x of bs){x.disabled=true;if(x.dataset.ok==='1')x.classList.add('ok')}if(!ok){b.classList.add('no');q.querySelector(`[data-c="${bs.indexOf(b)}"]`).hidden=false}
const r=q.querySelector('.r');r.hidden=false;r.textContent=ok?'맞았어요':'틀렸어요';q.querySelector('details').open=true;sum()};
$('again').onclick=()=>{A.clear();for(const q of qs){q.classList.remove('good','bad');for(const b of q.querySelectorAll('.ch button')){b.disabled=false;b.className=''}for(const p of q.querySelectorAll('.r,.w'))p.hidden=true;q.querySelector('details').open=false}sum();qs[0].scrollIntoView()}}
'''
HJS='''for(const f of document.querySelectorAll('.ans'))f.onsubmit=e=>{e.preventDefault();const r=f.nextElementSibling,v=f.querySelector('input').value.trim().replace(/[−–]/g,'-');
if(!/^-?\\d+$/.test(v)){r.textContent='정수로 입력해 주세요.';return}const ok=+v===+f.dataset.v,c=f.closest('.q').classList;c.toggle('good',ok);c.toggle('bad',!ok);r.textContent=ok?'맞았어요':'틀렸어요. 풀이를 보기 전에 한 번 더 풀어보세요.'}
'''
def main():
    us=[importlib.import_module('units.'+p.stem) for p in sorted((ROOT/'units').glob('m*.py'))]
    for u in us:
        assert u.NAME in PLAN[u.G],u.NAME
        for q in u.Q:
            assert sum(w is None for _,w in q[2])==1,('정답은 하나여야 함',u.SLUG,q[0]);assert len({c for c,_ in q[2]})==len(q[2])
        u.check()
    hs=[importlib.import_module('units.'+p.stem) for p in sorted((ROOT/'units').glob('h*.py'))]
    for u in hs:
        assert all(q[0] in('하','중','상','도전') and len(q)==6 for q in u.Q);u.check()
    F={u.SLUG+'/index.html':unit(u) for u in us}|{u.SLUG+'/index.html':high(u) for u in hs}
    P=posts(us+hs);F|={f'blog/{p[2]}/index.html':post(p,P,hs) if hasattr(p[0],'G') else highpost(p,P) for p in P}|{'blog/index.html':blog(P,hs),'blog/rss.xml':rss(P)}
    if hs: F['blog/high-school/index.html']=highad(hs,P)
    F['reels/index.html']=reels()
    done={u.NAME:u for u in us}
    hd={(u.SUBJ,u.NAME):u for u in hs if hasattr(u,'SUBJ')};assert all(n in HPLAN[b] for b,n in hd),'HPLAN에 없는 고등 단원'
    card=lambda u,k:f'<a class="u" href="{u.SLUG}/"><small>{k}</small><b>{u.NAME}</b><span>{len(u.Q)}문제</span></a>'
    def wait(G):
        G=[(k,v) for k,v in G if v];n=sum(len(v) for _,v in G)
        return f'<details class="wait"><summary>준비 중인 단원 {n}개</summary>'+''.join(f'<p><b>{k}</b> {", ".join(v)}</p>' for k,v in G)+'</details>' if n else ''
    ms=[(g,done[n]) for g,ns in PLAN.items() for n in ns if n in done]
    hl=[u for u in hs if not hasattr(u,'SUBJ')]+[hd[b,n] for b,ns in HPLAN.items() for n in ns if (b,n) in hd]
    ex=f'''<div class="ex"><p>{M('$a<5$일 때, $r{(a−5)^2}$을 간단히 하면?')}</p><p class="my"><small>학생의 답</small><span class="x">{M('$a−5$')}</span></p><p class="note">{M('$a−5$는 음수! 부호를 바꿔서 $5−a$')}</p></div>'''
    home=f'''<header class="top"><p class="ig"><a href="reels/">인스타 릴스 보고 왔나요? 문제 풀이 보기</a></p><h1>왜 틀렸을까?</h1><p>틀린 답을 고르면 왜 틀렸는지 알려주는 중·고등 수학 문제예요. 무료이고, 가입하지 않아도 돼요.</p>{ex}<p><a class="btn" href="#units">문제 고르기</a></p></header>
<main id="units"><h2>중학교</h2><div class="us">{''.join(card(u,f'중{g}') for g,u in ms)}</div>{wait([(f'중{g}',[n for n in ns if n not in done]) for g,ns in PLAN.items()])}
<h2>고등학교</h2><div class="us">{''.join(card(u,u.KIND+(' · '+u.SUBJ if hasattr(u,'SUBJ') else '')) for u in hl)}</div>{wait([(b,[n for n in ns if (b,n) not in hd]) for b,ns in HPLAN.items()])}
<h2>자주 틀리는 이유 읽기</h2><ul class="pl">{''.join(f'<li><a href="blog/{p[2]}/">{p[3]}</a></li>' for p in [next(p for p in P if p[0] is u) for u in us+hs if any(p[0] is u for p in P)])}</ul><p><a href="blog/">블로그 글 모두 보기</a></p></main>'''
    F['index.html']=page('','왜 틀렸을까 수학 | 틀린 이유를 알려주는 중·고등 수학 문제','중학교와 고등학교 수학 문제를 무료로 풀어보세요. 틀린 답을 고르면 왜 틀렸는지 바로 알려줍니다. 가입하지 않아도 됩니다.',home,0,extra=ld(**{'@type':'WebSite','name':'왜 틀렸을까 수학','url':BASE,'inLanguage':'ko'}))
    F['about/index.html']=page('about/','소개 | 왜 틀렸을까 수학','왜 틀렸을까 수학 사이트 소개와 오류 신고, 개인정보 안내','''<main><h1>소개</h1><p>해설을 읽어도 같은 문제를 또 틀릴 때가 있어요. 그래서 답마다 ‘왜 틀렸을까?’를 따로 적었어요.</p><h2>어떻게 만드나요</h2><p>AI를 활용해 문제와 해설을 만들고, 정답은 프로그램으로 검산해요. 그래도 설명이 틀리거나 어색할 수 있어요.</p><h2>잘못된 곳을 발견했다면</h2><p><a href="https://github.com/whymath1023/whymath1023.github.io/issues">GitHub 이슈</a>에 단원과 문제 번호를 남겨주세요. 글은 누구나 볼 수 있으니 이름이나 연락처는 적지 마세요.</p><h2>개인정보</h2><p>이름, 연락처, 문제를 푼 기록을 모으지 않아요. 점수는 화면에만 보이고 페이지를 닫으면 사라져요. 글꼴은 Google Fonts에서 불러와요.</p></main>''',1)
    EDIT=datetime.date(2027,1,1) # 모든 글과 단원의 틀을 마지막으로 크게 고친 날
    up=lambda u:max(EDIT,datetime.date.fromisoformat(getattr(u,'BLOG_DATE','2026-12-28')));new=max(map(up,us+hs))
    F.update({INDEXNOW+'.txt':INDEXNOW,'style.css':CSS,'quiz.js':JS,'high.js':HJS,'.nojekyll':'','robots.txt':f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n','icon.svg':'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#cf1f2e"/><path d="M6 17l4-2 5 10L21 7h6" fill="none" stroke="#fff" stroke-width="3"/></svg>\n',
     'sitemap.xml':'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{p}</loc>'+(f'<lastmod>{d}</lastmod>' if d else '')+'</url>' for p,d in [('',new),('about/',None),('blog/',new)]+[(u.SLUG+'/',up(u)) for u in us+hs]+[(f'blog/{p[2]}/',up(p[0])) for p in P]+[('blog/high-school/',new)]*bool(hs)+[('reels/',datetime.date(2027,1,2))])+'</urlset>\n'})
    for p,t in F.items(): (OUT/p).parent.mkdir(parents=True,exist_ok=True);(OUT/p).write_text(t,encoding='utf-8')
    (OUT/'blog/og.png').write_bytes((ROOT/'blog/og.png').read_bytes())
    (OUT/'reels').mkdir(exist_ok=True)
    for p in (ROOT/'reels').glob('*.mp4'): (OUT/'reels'/p.name).write_bytes(p.read_bytes())
    print('다음 고등 단원:',next_high(hd) or '없음');print(f'블로그 글 {len(P)}개');print('검산 통과:',', '.join(f'중{u.G} {u.NAME} {len(u.Q)}문제' for u in us),*(f'{u.KIND} {u.NAME}' for u in hs))
if __name__=='__main__': main()
