"""sitemap의 주소를 IndexNow로 네이버, Bing 등에 알린다. 구글은 IndexNow를 쓰지 않으므로 sitemap으로 찾아온다."""
import pathlib,re,sys,urllib.parse,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT))
from build import INDEXNOW
bad=0
for u in re.findall(r'<loc>(.+?)</loc>',(ROOT/'docs/sitemap.xml').read_text(encoding='utf-8')):
    try:
        with urllib.request.urlopen('https://api.indexnow.org/indexnow?'+urllib.parse.urlencode({'url':u,'key':INDEXNOW}),timeout=30) as r: print(r.status,u)
    except OSError as e: bad=1;print('실패',u,e)
sys.exit(bad)
