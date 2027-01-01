# 왜 틀렸을까 수학

틀린 답을 고르면 왜 틀렸는지 알려주는 중·고등 수학 사이트입니다. 무료이고 가입하지 않아도 됩니다. AI를 활용해 만듭니다.

- 문제 풀기: https://whymath1023.github.io/
- 자주 틀리는 이유를 설명한 블로그: https://whymath1023.github.io/blog/
- 고등 수학 난이도별 문제: https://whymath1023.github.io/blog/high-school/

## 만드는 방법

- `units/`: 단원별 문제. 각 파일의 `check()`가 정답을 검산합니다.
- `build.py`: 검산을 통과하면 `docs/`에 사이트를 만듭니다. (`python3 build.py`)
- `docs/`: GitHub Pages로 공개되는 파일. 직접 고치지 마세요.
- `docs/blog/`: 단원 파일의 `BLOG`로 만든 글. 네이버 서치어드바이저에는 `blog/rss.xml`을 RSS로 제출합니다.
- `indexnow.py`: `main`에 올린 사이트가 공개되면 네이버, Bing 등에 주소를 알립니다. (`.github/workflows/indexnow.yml`)
