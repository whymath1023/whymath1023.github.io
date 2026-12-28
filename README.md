# 왜 틀렸을까 수학

틀린 답을 고르면 왜 틀렸는지 알려주는 중학 수학 사이트입니다.

- `units/`: 단원별 문제. 각 파일의 `check()`가 정답을 검산합니다.
- `build.py`: 검산을 통과하면 `docs/`에 사이트를 만듭니다. (`python3 build.py`)
- `docs/`: GitHub Pages로 공개되는 파일. 직접 고치지 마세요.
- `docs/blog/`: 단원 파일의 `BLOG`로 만든 글. 네이버 서치어드바이저에는 `blog/rss.xml`을 RSS로 제출합니다.
- `indexnow.py`: `main`에 올린 사이트가 공개되면 네이버, Bing 등에 주소를 알립니다. (`.github/workflows/indexnow.yml`)
