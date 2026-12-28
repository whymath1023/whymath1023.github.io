"""docs/cards/cards.json에서 아직 올리지 않은 카드 하나를 Threads에 올린다. 외부 라이브러리 없음.
무엇을 올렸는지는 계정의 글 목록에서 링크로 확인하므로 기록 파일이 없다.
  python3 ads/post.py --dry-run   올리지 않고 다음 글만 보기 (토큰 없이도 됨)
  python3 ads/post.py             올리기 (환경 변수 THREADS_TOKEN)
  python3 ads/post.py --refresh   토큰을 갱신해 저장소 시크릿에 저장 (GH_TOKEN, GITHUB_REPOSITORY)"""
import datetime as D,json,os,pathlib,re,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
API=os.environ.get('THREADS_API','https://graph.threads.net');IMG='https://whymath1023.github.io/cards/'
GAP=D.timedelta(hours=20);AGAIN=D.timedelta(days=60) # 글 사이 최소 간격, 같은 문제를 다시 올리기까지의 기간
WAIT=float(os.environ.get('THREADS_WAIT','10'))
CARDS=json.loads((pathlib.Path(__file__).resolve().parent.parent/'docs/cards/cards.json').read_text(encoding='utf-8'))['cards']
def call(path,post=False,**a):
    a['access_token']=os.environ['THREADS_TOKEN'];d=urllib.parse.urlencode(a)
    try:
        with urllib.request.urlopen(API+path if post else f'{API}{path}?{d}',d.encode() if post else None,timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: sys.exit(f'Threads 오류 {e.code} ({path}): {e.read().decode(errors="replace")[:500]}') # 주소에는 토큰이 있으므로 찍지 않는다
def history():
    """카드 주소 -> 마지막으로 올린 시각"""
    seen={};a={'fields':'id,text,timestamp','limit':100}
    while True:
        r=call('/v1.0/me/threads',**a)
        for p in r['data']:
            t=D.datetime.strptime(p['timestamp'],'%Y-%m-%dT%H:%M:%S%z')
            for u in re.findall(r'https://whymath1023\.github\.io/[\w-]+/#q\d+',p.get('text') or ''): seen[u]=max(t,seen.get(u,t))
        after=r.get('paging',{}).get('cursors',{}).get('after')
        if not r['data'] or not after: return seen
        a['after']=after
def pick(seen,now):
    if seen and now-max(seen.values())<GAP: return None,'최근 20시간 안에 올린 글이 있어 쉬어요.'
    for c in CARDS:
        if c['url'] not in seen: return c,''
    c=min(CARDS,key=lambda c:seen[c['url']])
    return (c,'') if now-seen[c['url']]>=AGAIN else (None,'새 카드가 없어요. 단원을 추가하면 다시 올려요.')
def live(url):
    try: urllib.request.urlopen(url.split('#')[0],timeout=30).close()
    except urllib.error.URLError as e: sys.exit(f'사이트에서 열리지 않아 올리지 않았어요: {url} ({e})')
def publish(c):
    img=f"{IMG}{c['id']}.png";live(img);live(c['url'])
    k=call('/v1.0/me/threads',True,media_type='IMAGE',image_url=img,text=c['text'],alt_text=c['alt'],topic_tag='수학')['id']
    for _ in range(30):
        time.sleep(WAIT);s=call(f'/v1.0/{k}',fields='status,error_message')
        if s['status']=='FINISHED': break
        if s['status']!='IN_PROGRESS': sys.exit(f'이미지 처리 실패: {s}')
    else: sys.exit('이미지 처리가 5분 안에 끝나지 않음')
    return call('/v1.0/me/threads_publish',True,creation_id=k)['id'] # 다시 시도하지 않는다. 중복 게시보다 하루 쉬는 편이 낫다.
def refresh():
    t=call('/refresh_access_token',grant_type='th_refresh_token')['access_token']
    subprocess.run(['gh','secret','set','THREADS_TOKEN','--repo',os.environ['GITHUB_REPOSITORY']],input=t,text=True,check=True);print('토큰을 갱신했어요.')
def main():
    token,dry=os.environ.get('THREADS_TOKEN'),'--dry-run' in sys.argv
    if not token and not dry: return print('THREADS_TOKEN이 없어 아무것도 올리지 않았어요. ads/README.md를 보세요.')
    if '--refresh' in sys.argv: return refresh()
    c,why=pick(history() if token else {},D.datetime.now(D.timezone.utc))
    if not c: return print(why)
    print(f"{IMG}{c['id']}.png\n{c['text']}\n")
    print('미리 보기라서 올리지 않았어요.' if dry else f'올렸어요: {publish(c)}')
if __name__=='__main__': main()
