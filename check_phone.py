"""휴대폰 폭(390px)에서 모든 단원을 눌러 보고 채점, 가로 넘침, 스크립트 오류를 확인한다.
사용: python3 build.py && python3 check_phone.py [스크린샷 폴더]"""
import pathlib,sys
from playwright.sync_api import sync_playwright
D=pathlib.Path(__file__).resolve().parent/'docs';S=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in sorted(D.glob('**/index.html')):
        name=f.parent.name;g=b.new_page(viewport={'width':390,'height':850});er=[]
        g.on('pageerror',lambda e:er.append(str(e)));g.route('**fonts.g**',lambda r:r.abort());g.goto(f.as_uri())
        n=g.locator('.q:not(.h)').count()
        for i in range(1,n+1): g.locator(f'#q{i} .ch button[data-ok="{i%2}"]').first.click()
        if n:
            assert g.inner_text('#sc')==str((n+1)//2),name;assert g.locator('.w:visible').count()==n//2,name
        for q in g.locator('.ans').all():
            v=q.get_attribute('data-v');r=q.locator('xpath=following-sibling::p[1]')
            q.locator('input').fill(str(int(v)+1));q.locator('button').click();assert '틀렸' in r.inner_text(),name
            q.locator('input').fill(v);q.locator('button').click();assert r.inner_text()=='맞았어요',name
        for d in g.locator('.h summary').all(): d.click()
        assert g.evaluate('document.documentElement.scrollWidth')<=390,(name,'가로 넘침');assert not er,(name,er)
        if S: S.mkdir(parents=True,exist_ok=True);g.screenshot(path=str(S/f'{name}.png'),full_page=True)
        g.close();print('통과',name,n)
