"""새 사이트가 공개될 때까지 기다린 뒤, sitemap의 주소를 IndexNow로 네이버, Bing 등에 알린다.
구글은 IndexNow를 쓰지 않으므로 sitemap으로 찾아온다."""
import re,sys,time,urllib.parse,urllib.request
from build import BASE,INDEXNOW,OUT
get=lambda u:urllib.request.urlopen(u,timeout=30)
want=(OUT/'sitemap.xml').read_text(encoding='utf-8')
for _ in range(40):
    try:
        if get(f'{BASE}sitemap.xml?{time.time()}').read().decode()==want: break
    except OSError as e: print('기다리는 중:',e)
    time.sleep(15)
else: sys.exit('10분 안에 새 사이트가 공개되지 않음')
bad=0
for u in re.findall(r'<loc>(.+?)</loc>',want):
    try:
        with get('https://api.indexnow.org/indexnow?'+urllib.parse.urlencode({'url':u,'key':INDEXNOW})) as r: print(r.status,u)
    except OSError as e: bad=1;print('실패',u,e)
sys.exit(bad)
