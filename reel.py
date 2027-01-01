"""인스타 릴스: 10초 타이머 → 흔한 오답 → 짧은 풀이 → 프로필 링크.
사용: python3 reel.py t (장면 확인용 그림) | python3 reel.py r [번호 ...] (reels/<번호>.mp4와 queue.json)"""
import itertools,json,math,os,pathlib,subprocess,sys,tempfile,wave,numpy as np
from build import M,CSS
from playwright.sync_api import sync_playwright
W,H,F,T=1080,1920,30,19.5
R=pathlib.Path(__file__).parent/'reels';TMP=pathlib.Path(tempfile.gettempdir())
near=lambda a,b:abs(a-b)<1e-6
def c1():
    f=lambda x:(x-1)*(x-2)*(x-3)*(x-4)+x*x
    return [f(i) for i in range(1,5)]==[1,4,9,16] and f(5)==49
def c2(): return near(math.log(2,100)+math.log(5,100),.5)
def c3():
    S=lambda n:2**n+1
    return S(1)+S(5)-S(4)==19
def c4():
    # sin x(tan x-1)=0. 부호 변화로 해의 개수를 센다(tan이 정의되지 않는 점은 뺀다).
    g=lambda x:math.sin(x)*math.tan(x)-math.sin(x);N=200003;n=0;d=2*math.pi/N
    for k in range(N):
        a,b=(k-.5)*d,(k+.5)*d
        if math.cos(a)*math.cos(b)>0 and g(a)*g(b)<0:n+=1
    return n==4
def c5():
    p=np.poly(range(1,8));return near(np.polyval(np.polyder(p),4),-36)
def c6():
    x=(np.arange(400000)+.5)/1e5-2;return abs(np.sum(x**7-5*x**3+abs(x)+1)/1e5-8)<1e-4
def c7(): return sum(a+b+c==7 and a*b*c==0 for a,b,c in itertools.product(range(8),repeat=3))==21
def c8():
    t=(3+5**.5)/2;return near(t+1/t,3) and near(t**3+1/t**3,18)
INT=lambda a,b:f'<span class=mx style="font-size:1.35em;line-height:1;vertical-align:-.1em">∫</span><span class=mx style="display:inline-flex;flex-direction:column;font-size:.55em;line-height:1.15;vertical-align:middle;margin-right:.2em"><span>{b}</span><span>{str(a).replace("-","−")}</span></span>'
# (검산, 조건, 큰 식들, 물음, 흔한 오답, 풀이 두 줄, 마지막 식, 정답, 캡션 첫 줄, 해시태그)
Q=[(c1,'최고차항의 계수가 1인 사차함수 $f(x)$',['$f(1)=1$, $f(2)=4$','$f(3)=9$, $f(4)=16$'],'$f(5)=$','25',['$f(x)−x^2$은 $x=1, 2, 3, 4$에서 0','$f(x)=(x−1)(x−2)(x−3)(x−4)+x^2$'],'$24+25=$','49','25라고 답했다면 다시 보세요 👀','#고등수학 #인수정리'),
(c2,'두 실수 $a$, $b$에 대하여',['$2^a=100$, $5^b=100$'],'$f{1}{a}+f{1}{b}=$','1',['$a=log_2 100$이므로 $a$의 역수는 $log_{100} 2$','$log_{100} 2+log_{100} 5=log_{100} 10$'],'$log_{100} 10=$','0.5','1이라고 답했다면 다시 보세요 👀','#대수 #지수'),
(c3,'수열 ${a_n}$의 첫 $n$개 항의 합 $S_n$',['$S_n=2^n+1$'],'$a_1+a_5=$','17',['$a_1=S_1=3$ (여기만 따로!)','$a_5=S_5−S_4=33−17=16$'],'$3+16=$','19','17이라고 답했다면 다시 보세요 👀','#대수 #수열'),
(c4,'$0≤x<2π$에서 다음 방정식의',['sin $x$ tan $x$ = sin $x$'],'해의 개수','2',['sin $x=0$ → $x=0$, $π$','tan $x=1$ → $x=π/4$, $5π/4$'],'$2+2=$','4','2개라고 답했다면 다시 보세요 👀','#대수 #삼각함수'),
(c5,'다음 함수의 미분계수는?',['$f(x)=(x−1)(x−2)$','$×(x−3)×…×(x−7)$'],"$f'(4)=$",'36',["$x−4$만 빼고 $x=4$를 대입",'$3×2×1×(−1)×(−2)×(−3)$'],"$f'(4)=$",'$−36$','36이라고 답했다면 다시 보세요 👀','#미적분 #미분'),
(c6,'다음 정적분의 값은?',[INT(-2,2)+'$(x^7−5x^3$','$+|x|+1)dx$'],'값은','4',['$x^7$, $−5x^3$만 0이 되어 사라진다','$2$'+INT(0,2)+'$(x+1)dx=2×(2+2)$'],'$2×4=$','8','4라고 답했다면 다시 보세요 👀','#미적분 #정적분'),
(c7,'음이 아닌 정수 $a$, $b$, $c$에 대하여',['$a+b+c=7$','$abc=0$'],'순서쌍의 개수','24',['0도 되는 순서쌍은 모두 36개','모두 1 이상인 $15$개를 뺀다'],'$36−15=$','21','24개라고 답했다면 다시 보세요 👀','#확률과통계 #경우의수'),
(c8,'실수 $x$에 대하여',['$2^x+2^{−x}=3$'],'$8^x+8^{−x}=$','27',['두 수 $2^x$, $2^{−x}$의 곱은 1','세제곱하면 $27=8^x+8^{−x}+3×1×3$'],'$27−9=$','18','27이라고 답했다면 다시 보세요 👀','#대수 #지수함수')]
SIG=lambda a,b:f'<span class=mx style="display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;line-height:1;margin-right:.15em"><span style="font-size:.4em">{b}</span><span style="font-size:1.15em">∑</span><span style="font-size:.4em">{a}</span></span>'
P=itertools.product;ig=lambda f,a,b,n=200000:float(np.mean(f(a+(np.arange(n)+.5)*(b-a)/n))*(b-a))
def d11():
    a=1
    for n in range(1,10):a+=2*n
    return a==91
def d15():
    from decimal import Decimal as D,getcontext
    getcontext().prec=60;x=-D(10)**15;return abs((x*x+4*x).sqrt()+x+2)<D('1e-9')
def d17():
    d=lambda x:4*x**3-12*x*x;return [x for x in(0,3) if d(x-.01)*d(x+.01)<0]==[3]
def d20(): return near(ig(lambda t:2*t-4,0,2),-4)
def d27():
    d=lambda t:math.hypot(5*math.cos(t)-6,5*math.sin(t)-8);t0=math.atan2(8,6);n=0
    assert near(d(t0),5) and near(d(t0+math.pi),15)
    for k in range(6,15):
        v=[d(t0+(i+.5)*2*math.pi/9999)-k for i in range(10000)];n+=sum(x*y<0 for x,y in zip(v,v[1:]))
    return n+2==20
def rts(k):
    z=np.roots([1,0,-3,k]);return len({round(w.real,4) for w in z if abs(w.imag)<1e-5})
Q+=[(lambda:[x for x in range(-99,100) if x and near(math.log2(x*x),4)]==[-4,4],'다음 방정식의 모든 해의 곱은?',['$log_2 x^2=4$'],'해의 곱은','4',['$x^2=16$에서 $x=4$ 또는 $x=−4$','$2log_2 x$로 바꾸면 음수 해를 놓친다'],'$4×(−4)=$','−16','로그 앞으로 2를 내렸다면 함정이에요 👀','#대수 #로그'),
(lambda:sum(math.log2(x-1)<=3+1e-9 for x in range(2,99))==8,'다음 부등식을 만족시키는',['$log_2(x−1)≤3$'],'정수 $x$의 개수','9',['진수 조건에서 $x−1>0$','$x−1≤2^3$이므로 $1<x≤9$'],'$9−1=$','8','로그 부등식, 이것부터 안 쓰면 틀려요 👀','#대수 #로그부등식'),
(d11,'수열 ${a_n}$이 모든 자연수 $n$에 대하여',['$a_1=1$','$a_{n+1}=a_n+2n$'],'$a_{10}=$','111',['$a_{10}=a_1+2(1+2+…+9)$','10이 아니라 9까지 더한다'],'$1+90=$','91','어디까지 더해야 할까요? 헷갈리기 쉬워요 👀','#대수 #귀납적정의'),
(lambda:near(2*2,4) and all(near(2*q**4,8) and near(2*q**2,4) for q in(2**.5,-2**.5)),'모든 항이 실수인 등비수열 ${a_n}$에서',['$a_3=2$, $a_7=8$'],'$a_5=$','±4',['$a_5$를 제곱하면 $a_3a_7=16$','$a_5$는 $a_3$에 공비의 제곱을 곱한 수'],'양수이므로','4','±를 붙일까, 말까? 10초 안에 골라보세요 👀','#대수 #등비수열'),
(lambda:near(max(math.cos(t/1e4)**2+4*math.sin(t/1e4) for t in range(62832)),4),'실수 $x$에 대하여 다음 함수의 최댓값은?',['$y=$ cos<sup>2</sup> $x$ + 4 sin $x$'],'최댓값은','5',['sin $x=t$라 하면 $y=−(t−2)^2+5$','$−1≤t≤1$이라 $t=2$는 안 된다'],'$t=1$일 때','4','꼭짓점만 보고 답하면 틀리는 문제 👀','#대수 #삼각함수'),
(lambda:all(near(abs(math.sin(2*(x+math.pi/2))),abs(math.sin(2*x))) for x in(.1,.7,2)) and not near(abs(math.sin(2*(.1+math.pi/4))),abs(math.sin(.2))),'다음 함수의 주기는?',['$y=$ |sin 2$x$|'],'주기는','π',['sin 2$x$의 주기는 $π$','절댓값이 음수 부분을 접어 올린다'],'$π÷2=$','π/2','절댓값 하나로 주기가 달라져요 👀','#대수 #주기'),
(d15,'$x→−∞$일 때, 다음 식의 극한값은?',['$r{x^2+4x}+x$'],'극한값은','2',['$x=−t$로 바꾸면 $r{t^2−4t}−t$','유리화하면 분자 $−4t$, 분모는 $2t$에 가깝다'],'$−4÷2=$','−2','−∞에서 부호를 놓치면 끝나는 문제 👀','#미적분 #극한'),
(lambda:sum(rts(k)==3 for k in range(-9,10))==3,'서로 다른 세 실근을 갖도록 하는',['$x^3−3x+k=0$'],'정수 $k$의 개수','5',['$y=x^3−3x$의 극댓값 2, 극솟값 −2','$−2<k<2$ (끝에서는 실근이 2개)'],'−1, 0, 1 →','3','끝값을 넣을까, 뺄까? 10초 드릴게요 👀','#미적분 #방정식'),
(d17,'다음 함수가 갖는 극값의 개수는?',['$f(x)=x^4−4x^3$'],'극값의 개수','2',["$f'(x)=4x^2(x−3)$",'$x=0$에서는 부호가 바뀌지 않는다'],'$x=3$뿐 →','1','미분해서 0이면 무조건 극값일까요? 👀','#미적분 #극값'),
(lambda:sum(all(3*x*x+2*a*x+3>=-1e-9 for x in np.linspace(-9,9,3601)) for a in range(-9,10))==7,'실수 전체에서 증가하도록 하는',['$f(x)=x^3+ax^2+3x$'],'정수 $a$의 개수','5',["$f'(x)=3x^2+2ax+3≥0$",'$a^2−9≤0$에서 $−3≤a≤3$'],'$3+1+3=$','7','등호를 넣어야 할까요? 헷갈리면 저장 👀','#미적분 #증가함수'),
(lambda:abs(ig(lambda x:abs(x*x-2*x),0,3)-8/3)<1e-6 and abs(ig(lambda x:x*x-2*x,0,3))<1e-6,'다음 정적분의 값은?',[INT(0,3)+'$|x^2−2x|dx$'],'값은','0',['$0≤x≤2$에서 $x^2−2x≤0$','구간을 나누면 두 넓이가 모두 $4/3$'],'$4/3+4/3=$','8/3','0이 나왔다면 절댓값을 다시 보세요 👀','#미적분 #넓이'),
(d20,'다음을 만족시키는 함수 $f(x)$에 대하여',['$f(x)=2x+$'+INT(0,2)+'$f(t)dt$'],'$f(0)=$','4',['정적분을 $c$라 하면 $f(x)=2x+c$','$c=4+2c$에서 $c=−4$'],'$f(0)=c=$','−4','정적분이 들어 있는 함수, 10초 컷 되나요? 👀','#미적분 #정적분으로정의된함수'),
(lambda:sum(max(t)==5 for t in P(range(1,7),repeat=3))==61,'주사위 3개를 동시에 던질 때',['나온 눈의 최댓값이 5'],'확률은','125/216',['모두 5 이하: $5^3=125$가지','모두 4 이하: $4^3=64$가지는 뺀다'],'확률은','61/216','5 이하와 최댓값 5는 달라요 👀','#확률과통계 #확률'),
(lambda:len({p for p in itertools.permutations('aabbc') if 'aa' not in ''.join(p)})==18,'$a$, $a$, $b$, $b$, $c$를 일렬로 나열할 때',['$a$끼리 이웃하지 않게'],'경우의 수','12',['전체: $5!÷(2!×2!)=30$','$a$끼리 이웃: $4!÷2!=12$'],'$30−12=$','18','구한 게 답이 맞나요? 문제를 다시 보세요 👀','#확률과통계 #순열'),
(lambda:near(1/2+1/3-1/6,2/3),'두 사건 $A$, $B$가 서로 독립이고',['$P(A)=1/2$','$P(B)=1/3$'],'$P(A∪B)=$','5/6',['독립이므로 $P(A∩B)=1/6$','$P(A∪B)=1/2+1/3−1/6$'],'$5/6−1/6=$','2/3','그냥 더하면 틀려요. 독립과 배반은 달라요 👀','#확률과통계 #독립사건'),
(lambda:near(sum((np.poly1d([2,-1])**6).coeffs),1),'다음 식을 전개했을 때',['$(2x−1)^6$'],'모든 계수의 합','64',['$x=1$을 대입하면 계수의 합이 남는다','$(2×1−1)^6=1^6$'],'계수의 합','1','전개하지 마세요. 1초면 끝나요 👀','#확률과통계 #이항정리'),
(lambda:abs((w:=complex(-.5,3**.5/2))**100+w**50+1)<1e-6,'$x^2+x+1=0$의 한 허근 $ω$에 대하여',['$ω^{100}+ω^{50}$'],'값은','2',['$ω^3=1$이므로 지수를 3으로 나눈다','$ω^{100}=ω$, $ω^{50}=ω^2$'],'$ω+ω^2=$','−1','100제곱을 10초 안에? 고1이면 가능해요 👀','#공통수학1 #허근'),
(lambda:sum(abs(x-1)+abs(x-4)==3 for x in range(-99,99))==4,'다음 방정식을 만족시키는',['$|x−1|+|x−4|=3$'],'정수 $x$의 개수','2',['왼쪽은 $x$에서 1, 4까지 거리의 합','$1≤x≤4$이면 항상 3'],'1, 2, 3, 4 →','4','계산 말고 수직선을 떠올려 보세요 👀','#공통수학1 #절댓값'),
(d27,'원 $x^2+y^2=25$ 위의 점 $P$와 $A(6, 8)$',['$PA$의 길이가 정수'],'점 $P$의 개수','22',['$PA$의 길이는 5부터 15까지','5와 15는 1개씩, 6~14는 2개씩'],'$2+9×2=$','20','양 끝까지 확인했나요? 빠뜨리기 쉬워요 👀','#공통수학2 #원의방정식'),
(lambda:near(sum(1/(k**.5+(k+1)**.5) for k in range(1,100)),9),'다음을 계산하면?',[SIG('$k=1$','99')+'$f{1}{r{k}+r{k+1}}$'],'값은','10',['유리화하면 $r{k+1}−r{k}$','차례로 더하면 $r{100}−r{1}$'],'$10−1=$','9','99개를 더하는데 10초면 충분해요 👀','#대수 #수열의합')]
HOOK=['10초 안에 풀 수 있어?','함정 피할 수 있어?','10초 컷 가능?','답이 바로 보여?']
assert len({q[8] for q in Q})==len(Q),'캡션 첫 줄이 겹침'
for n,q in enumerate(Q,1):assert q[0](),('검산 실패',n)
caption=lambda q:f"""{q[8]}
10초 안에 풀었으면 댓글에 답 남기기!

고등 수학 문제 더 풀기 → 프로필 링크 (무료, 가입 없음)
AI를 활용해 만든 문제예요.

#수학 #수능수학 #모의고사 {q[9]}"""
css=CSS[CSS.index('.mx{'):]+'''*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;background:#fff;color:#17181c;font-family:"Noto Sans CJK KR",sans-serif;word-break:keep-all;position:relative;overflow:hidden}
.fr1{position:absolute;inset:30px;border:4px solid #17181c}.fr2{position:absolute;inset:44px;border:1.5px solid #b9bcc6}.a{position:absolute;left:90px;right:90px}
.hook{top:150px;font-size:76px;font-weight:900;line-height:1.2;text-align:center}.tm{top:285px;height:270px;display:flex;justify-content:center}.tm svg{width:270px;height:270px}
.pr{top:585px;font-size:55px;line-height:1.5}.big{font-size:86px;line-height:1.35;margin-top:14px;white-space:nowrap}.red{color:#cf1f2e}
.st{top:1105px}.x{position:relative;display:inline-block}.x>i{position:absolute;left:-18px;top:62%;height:14px;margin-top:-7px;width:calc(100% + 36px);background:#cf1f2e;border-radius:14px;transform-origin:0 50%}
.k{font-size:50px;line-height:1.55}.ans{font-size:118px;line-height:1.2;margin-top:22px}.circ{position:relative;display:inline-block;margin-left:62px}.circ svg{position:absolute;left:-56px;top:-20px;width:calc(100% + 112px);height:calc(100% + 40px);overflow:visible}
.cta{top:640px;text-align:center}.cta h1{font-size:112px;line-height:1.25;margin:0;font-weight:900}.cta p{font-size:54px;line-height:1.5;margin:44px 0 0}.pill{display:inline-block;background:#cf1f2e;color:#fff;border-radius:99px;font-size:60px;font-weight:900;padding:26px 60px;margin-top:70px}.ft{top:1560px;font-size:34px;text-align:center}'''
# 비교 실험(2027-01-02부터): 아래 번호는 첫 1.5초에 흔한 오답을 크게 보여 준 뒤 문제로 넘어간다(B). 나머지는 예전 시작(A).
# 낮과 저녁에 고르게 섞이도록 A/B를 번갈아 놓았다. queue.json의 "open"으로 구별한다.
OPEN_B={4,21,6,14,8,19,10,26,11,18,24};LEAD=1.5
def body(q):
    _,intro,eqs,ask,trap,st,last,an,_,_=q
    return f'''<div class=fr1></div><div class=fr2></div>
<div id=main><div class="a hook" id=hook></div><div class="a tm"><svg viewBox="0 0 100 100"><circle cx=50 cy=50 r=43 fill=none stroke="#e3e4e8" stroke-width=9 /><circle id=ring cx=50 cy=50 r=43 fill=none stroke="#cf1f2e" stroke-width=9 pathLength=1 stroke-dasharray="1 1" transform="rotate(-90 50 50)"/><text id=num x=50 y=65 text-anchor=middle font-size=42 font-weight=900 font-family="Noto Sans CJK KR"></text></svg></div>
<div class="a pr">{M(intro)}<div class=big>{"<br>".join(M(e) for e in eqs)}</div><div class="big">{M(ask)} <b class=red>?</b></div></div>
<div class="a st" id=s0 style="font-size:58px;text-align:center;top:1190px"><b>펜 없이 도전!</b><br><span style="font-size:46px">답은 댓글로</span></div>
<div class="a st" id=s1 style="text-align:center"><div style="font-size:58px">이렇게 답했다면?</div><div style="font-size:170px;line-height:1.25" class=x>{M("$"+trap+"$")}<i id=sl></i></div></div>
<div class="a st k" id=s2><div id=l1>{M(st[0])}</div><div id=l2 style="white-space:nowrap">{M(st[1])}</div><div id=l3 class=ans>{M(last)}<span class=circ>{M(an if "$" in an else "$"+an+"$")}<svg viewBox="0 0 100 100" preserveAspectRatio=none><ellipse id=el cx=50 cy=50 rx=46 ry=44 fill=none stroke="#cf1f2e" stroke-width=5 pathLength=1 stroke-dasharray="1 1"/></svg></span></div></div>
<div class="a ft">왜 틀렸을까 수학 · AI를 활용해 만든 문제</div></div>
<div id=op style="display:none;position:absolute;inset:0;background:#cf1f2e;color:#fff;text-align:center"><div class=a style="top:470px;font-size:84px;font-weight:900;line-height:1.3">다음 문제에서</div><div class=a style="top:640px;font-size:{300 if len(trap)<4 else 200}px;line-height:420px"><span class=x>{M("$"+trap+"$")}<i id=os style="background:#fff;height:22px;top:50%;transform-origin:50% 50%"></i></span></div><div class=a id=ow style="top:1110px;font-size:128px;font-weight:900;line-height:1.3">이 답은 함정!</div></div>
<div id=end><div class="a cta"><h1>이런 문제<br><span class=red>더 풀고 싶다면?</span></h1><p>고등 수학 문제를 난이도별로<br>무료 · 가입 없음</p><div class=pill id=pill>프로필 링크로 오세요</div></div><div class="a ft">왜 틀렸을까 수학 · whymath1023.github.io</div></div>'''
js='''var $=i=>document.getElementById(i);var cl=v=>Math.max(0,Math.min(1,v)),e=v=>1-(1-cl(v))**3;window.opening=t=>{draw(0);$('op').style.display='';$('os').style.transform='rotate(-14deg) scaleX('+e((t-.25)/.25)+')';$('ow').style.opacity=t<.5?0:1;$('ow').style.transform='scale('+(1.25-.25*e((t-.5)/.2))+')'};window.draw=t=>{
$('main').style.display=t<16.3?'':'none';$('end').style.display=t<16.3?'none':'';
const left=Math.max(0,10-t),n=Math.ceil(left-1e-6);$('num').textContent=n;$('ring').style.strokeDashoffset=1-left/10;$('ring').style.visibility=left>0?'':'hidden';$('num').setAttribute('fill',n<=3?'#cf1f2e':'#17181c');
const b=t<10?1+.10*(1-e((t%1)/.35)):1;document.querySelector('.tm svg').style.transform='scale('+b+')';
$('hook').innerHTML=t<10?window.HK:'<span class=red>시간 끝!</span>';
$('s0').style.display=t<10?'':'none';$('s1').style.display=t>=10&&t<12.3?'':'none';$('sl').style.transform='rotate(-14deg) scaleX('+e((t-11)/.3)+')';
$('s2').style.display=t>=12.3?'':'none';for(const[i,a]of[['l1',12.3],['l2',13.1],['l3',14.1]]){$(i).style.opacity=cl((t-a)/.2)}$('el').style.strokeDashoffset=1-e((t-14.6)/.45);
$('op').style.display='none';$('pill').style.transform='scale('+(1+.035*Math.sin(Math.max(0,t-16.8)*5))+')'}'''
def audio():
    r=44100;a=np.zeros(int(T*r));rng=np.random.default_rng(1)
    def add(t,s,g):
        i=int(t*r);s=s[:len(a)-i];a[i:i+len(s)]+=s*g
    d=lambda n:np.arange(int(n*r))/r
    tone=lambda f,n,k:np.sin(2*np.pi*f*d(n))*np.exp(-d(n)*k)
    kick=np.sin(2*np.pi*(50*d(.3)+9*(1-np.exp(-d(.3)*28))))*np.exp(-d(.3)*13)
    hat=np.diff(rng.normal(size=int(.05*r)+1))*np.exp(-d(.05)*90)
    bass=[55,55,65.4,49]
    for k in range(int(T*2)):
        t=k/2
        if 10<=t<10.5:continue
        add(t,kick,.55);add(t+.25,hat,.10)
        f=bass[(k//4)%4];b=np.tanh(2*np.sin(2*np.pi*f*d(.4)))*np.exp(-d(.4)*7);add(t+.25,b,.16)
    for s in range(10):
        add(s,tone(1500 if s<7 else 2000,.06,70),.5)
        if s>=7:add(s+.5,tone(2000,.06,70),.35)
    add(10,tone(660,.9,5)+.5*tone(1320,.9,6),.35)
    sw=rng.normal(size=int(.2*r))*np.sin(np.linspace(0,np.pi,int(.2*r)));add(11,sw,.12)
    for q,fr in enumerate([784,988,1319]):add(14.6+q*.09,tone(fr,.8,5),.28)
    add(16.3,tone(523,.6,6)+tone(784,.6,6),.18)
    lead=np.zeros(int(LEAD*r));z=a;a=lead;add(.0,kick,.6);add(.25,sw,.35);add(.5,kick,.9);add(.5,tone(196,.7,5)+tone(185,.7,5),.4);add(1.0,kick,.5);lead=a;a=z
    a*=np.minimum(1,(T-np.arange(len(a))/r)/.25);m=np.abs(a).max()
    for name,v in(('a',a),('b',np.concatenate([lead,a]))):
        w=wave.open(str(TMP/f'{name}.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(r);w.writeframes((np.clip(v/m*.8,-1,1)*32767).astype('<i2').tobytes());w.close()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':W,'height':H})
    load=lambda q:g.set_content(f'<!DOCTYPE html><meta charset=utf-8><style>{css}</style>{body(q)}<script>window.HK={json.dumps(HOOK[(Q.index(q)>7)*(Q.index(q)%4)],ensure_ascii=False)}</script><script>{js}</script>')
    def fit(q):
        """글이 오른쪽 테두리를 넘거나 위아래 글이 겹치면 멈춘다."""
        for t in(5,11.6,15.6):
            g.evaluate(f'draw({t})')
            bad=g.evaluate("(()=>{const B=e=>e.getBoundingClientRect(),v=e=>B(e).height>0;for(const e of document.querySelectorAll('#main .pr>div,#main .k>div,#main .pr')){const w=document.createRange();w.selectNodeContents(e);if(v(e)&&w.getBoundingClientRect().right>1015)return '넘침 '+e.textContent}const p=B(document.querySelector('.pr')).bottom;for(const e of document.querySelectorAll('.st'))if(v(e)&&(B(e).top<p-12||B(e).bottom>1535))return '겹침 '+e.id+' '+p+' '+B(e).top+' '+B(e).bottom;return ''})()")
            assert not bad or os.environ.get("SHOW"),(q[8],t,bad)
            if bad: print(Q.index(q)+1,t,bad)
    if sys.argv[1]=='t':
        from PIL import Image
        ts=[3.5,11.6,15.6];S=[int(x) for x in sys.argv[2:]] or range(1,9);o=Image.new('RGB',(310*len(S),540*3),'#888')
        for k,q in enumerate(Q[n-1] for n in S):
            load(q);fit(q)
            for i,t in enumerate(ts):
                g.evaluate(f'draw({t})');g.screenshot(path=str(TMP/'t.png'));o.paste(Image.open(TMP/'t.png').convert('RGB').resize((300,533)),(310*k,540*i))
        o.save(TMP/'reels.png')
    else:
        audio();n=int(T*F);R.mkdir(exist_ok=True)
        for k in [int(x) for x in sys.argv[2:]] or range(1,len(Q)+1):
            load(Q[k-1]);fit(Q[k-1]);tmp=TMP/f'{k}.mp4'
            x=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -framerate {F} -c:v mjpeg -i - -i {TMP}/{"b" if k in OPEN_B else "a"}.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -vf scale=out_range=tv:out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -shortest -movflags +faststart {tmp}'.split(),stdin=subprocess.PIPE)
            for f in [f'opening({i/F})' for i in range(int(LEAD*F))]*(k in OPEN_B)+[f'draw({i/F})' for i in range(n)]:g.evaluate(f);x.stdin.write(g.screenshot(type='jpeg',quality=92))
            x.stdin.close();assert x.wait()==0;(R/f'{k}.mp4').write_bytes(tmp.read_bytes());print('완성',k)
        C={x['n']:x['caption'] for x in json.loads((R/'queue.json').read_text(encoding='utf-8'))} if (R/'queue.json').exists() else {}  # 이미 정한 글은 그대로 둔다
        (R/'queue.json').write_text(json.dumps([{'n':k,'video_url':f'https://whymath1023.github.io/reels/{k}.mp4','caption':C.get(k) or caption(q),'open':'B' if k in OPEN_B else 'A'} for k,q in enumerate(Q,1)],ensure_ascii=False,indent=1),encoding='utf-8')
