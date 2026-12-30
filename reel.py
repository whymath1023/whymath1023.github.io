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
assert all(q[0]() for q in Q),'검산 실패'
caption=lambda q:f"""{q[8]}
10초 안에 풀었으면 댓글에 답 남기기!

고등 수학 문제 더 풀기 → 프로필 링크 (무료, 가입 없음)
AI를 활용해 만든 문제예요.

#수학 #수능수학 #모의고사 {q[9]}"""
css=CSS[CSS.index('.mx{'):]+'''*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;background:#fff;color:#17181c;font-family:"Noto Sans CJK KR",sans-serif;word-break:keep-all;position:relative;overflow:hidden}
.fr1{position:absolute;inset:30px;border:4px solid #17181c}.fr2{position:absolute;inset:44px;border:1.5px solid #b9bcc6}.a{position:absolute;left:90px;right:90px}
.hook{top:150px;font-size:76px;font-weight:900;line-height:1.2;text-align:center}.tm{top:285px;height:270px;display:flex;justify-content:center}.tm svg{width:270px;height:270px}
.pr{top:585px;font-size:55px;line-height:1.5}.big{font-size:86px;line-height:1.35;margin-top:14px;white-space:nowrap}.red{color:#cf1f2e}
.st{top:1105px}.x{position:relative;display:inline-block}.x i{position:absolute;left:-18px;top:50%;height:14px;margin-top:-7px;width:calc(100% + 36px);background:#cf1f2e;border-radius:14px;transform-origin:0 50%}
.k{font-size:50px;line-height:1.55}.ans{font-size:118px;line-height:1.2;margin-top:22px}.circ{position:relative;display:inline-block;margin-left:52px}.circ svg{position:absolute;left:-46px;top:-20px;width:calc(100% + 92px);height:calc(100% + 40px);overflow:visible}
.cta{top:640px;text-align:center}.cta h1{font-size:112px;line-height:1.25;margin:0;font-weight:900}.cta p{font-size:54px;line-height:1.5;margin:44px 0 0}.pill{display:inline-block;background:#cf1f2e;color:#fff;border-radius:99px;font-size:60px;font-weight:900;padding:26px 60px;margin-top:70px}.ft{top:1560px;font-size:34px;text-align:center}'''
def body(q):
    _,intro,eqs,ask,trap,st,last,an,_,_=q
    return f'''<div class=fr1></div><div class=fr2></div>
<div id=main><div class="a hook" id=hook></div><div class="a tm"><svg viewBox="0 0 100 100"><circle cx=50 cy=50 r=43 fill=none stroke="#e3e4e8" stroke-width=9 /><circle id=ring cx=50 cy=50 r=43 fill=none stroke="#cf1f2e" stroke-width=9 pathLength=1 stroke-dasharray="1 1" transform="rotate(-90 50 50)"/><text id=num x=50 y=65 text-anchor=middle font-size=42 font-weight=900 font-family="Noto Sans CJK KR"></text></svg></div>
<div class="a pr">{M(intro)}<div class=big>{"<br>".join(M(e) for e in eqs)}</div><div class="big">{M(ask)} <b class=red>?</b></div></div>
<div class="a st" id=s0 style="font-size:58px;text-align:center;top:1190px"><b>펜 없이 도전!</b><br><span style="font-size:46px">답은 댓글로</span></div>
<div class="a st" id=s1 style="text-align:center"><div style="font-size:58px">이렇게 답했다면?</div><div style="font-size:170px;line-height:1.25" class=x>{M("$"+trap+"$")}<i id=sl></i></div></div>
<div class="a st k" id=s2><div id=l1>{M(st[0])}</div><div id=l2 style="white-space:nowrap">{M(st[1])}</div><div id=l3 class=ans>{M(last)}<span class=circ>{M(an if "$" in an else "$"+an+"$")}<svg viewBox="0 0 100 100" preserveAspectRatio=none><ellipse id=el cx=50 cy=50 rx=46 ry=44 fill=none stroke="#cf1f2e" stroke-width=5 pathLength=1 stroke-dasharray="1 1"/></svg></span></div></div>
<div class="a ft">왜 틀렸을까 수학 · AI를 활용해 만든 문제</div></div>
<div id=end><div class="a cta"><h1>이런 문제<br><span class=red>더 풀고 싶다면?</span></h1><p>고등 수학 문제를 난이도별로<br>무료 · 가입 없음</p><div class=pill id=pill>프로필 링크로 오세요</div></div><div class="a ft">왜 틀렸을까 수학 · whymath1023.github.io</div></div>'''
js='''const $=i=>document.getElementById(i),cl=v=>Math.max(0,Math.min(1,v)),e=v=>1-(1-cl(v))**3;window.draw=t=>{
$('main').style.display=t<16.3?'':'none';$('end').style.display=t<16.3?'none':'';
const left=Math.max(0,10-t),n=Math.ceil(left-1e-6);$('num').textContent=n;$('ring').style.strokeDashoffset=1-left/10;$('ring').style.visibility=left>0?'':'hidden';$('num').setAttribute('fill',n<=3?'#cf1f2e':'#17181c');
const b=t<10?1+.10*(1-e((t%1)/.35)):1;document.querySelector('.tm svg').style.transform='scale('+b+')';
$('hook').innerHTML=t<10?'10초 안에 풀 수 있어?':'<span class=red>시간 끝!</span>';
$('s0').style.display=t<10?'':'none';$('s1').style.display=t>=10&&t<12.3?'':'none';$('sl').style.transform='rotate(-14deg) scaleX('+e((t-11)/.3)+')';
$('s2').style.display=t>=12.3?'':'none';for(const[i,a]of[['l1',12.3],['l2',13.1],['l3',14.1]]){$(i).style.opacity=cl((t-a)/.2)}$('el').style.strokeDashoffset=1-e((t-14.6)/.45);
$('pill').style.transform='scale('+(1+.035*Math.sin(Math.max(0,t-16.8)*5))+')'}'''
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
    a*=np.minimum(1,(T-np.arange(len(a))/r)/.25);a=a/np.abs(a).max()*.8
    w=wave.open(str(TMP/'a.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(r);w.writeframes((a*32767).astype('<i2').tobytes());w.close()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':W,'height':H})
    load=lambda q:g.set_content(f'<!DOCTYPE html><meta charset=utf-8><style>{css}</style>{body(q)}<script>{js}</script>')
    def fit(q):
        """글이 오른쪽 테두리를 넘거나 위아래 글이 겹치면 멈춘다."""
        for t in(5,11.6,15.6):
            g.evaluate(f'draw({t})')
            bad=g.evaluate("(()=>{const B=e=>e.getBoundingClientRect(),v=e=>B(e).height>0;for(const e of document.querySelectorAll('#main .pr>div,#main .k>div,#main .pr')){const w=document.createRange();w.selectNodeContents(e);if(v(e)&&w.getBoundingClientRect().right>1015)return '넘침 '+e.textContent}const p=B(document.querySelector('.pr')).bottom;for(const e of document.querySelectorAll('.st'))if(v(e)&&(B(e).top<p-12||B(e).bottom>1535))return '겹침 '+e.id+' '+p+' '+B(e).top+' '+B(e).bottom;return ''})()")
            assert not bad,(q[8],t,bad)
    if sys.argv[1]=='t':
        from PIL import Image
        ts=[3.5,11.6,15.6];o=Image.new('RGB',(310*8,540*3),'#888')
        for k,q in enumerate(Q):
            load(q);fit(q)
            for i,t in enumerate(ts):
                g.evaluate(f'draw({t})');g.screenshot(path=str(TMP/'t.png'));o.paste(Image.open(TMP/'t.png').convert('RGB').resize((300,533)),(310*k,540*i))
        o.save(TMP/'reels.png')
    else:
        audio();n=int(T*F);R.mkdir(exist_ok=True)
        for k in [int(x) for x in sys.argv[2:]] or range(1,len(Q)+1):
            load(Q[k-1]);fit(Q[k-1]);tmp=TMP/f'{k}.mp4'
            x=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -framerate {F} -c:v mjpeg -i - -i {TMP}/a.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -vf scale=out_range=tv:out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -shortest -movflags +faststart {tmp}'.split(),stdin=subprocess.PIPE)
            for i in range(n):g.evaluate(f'draw({i/F})');x.stdin.write(g.screenshot(type='jpeg',quality=92))
            x.stdin.close();assert x.wait()==0;(R/f'{k}.mp4').write_bytes(tmp.read_bytes());print('완성',k)
        (R/'queue.json').write_text(json.dumps([{'n':k,'video_url':f'https://whymath1023.github.io/reels/{k}.mp4','caption':caption(q)} for k,q in enumerate(Q,1)],ensure_ascii=False,indent=1),encoding='utf-8')
