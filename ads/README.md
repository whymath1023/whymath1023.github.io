# 자동 홍보

돈을 쓰지 않고, 이미 만든 문제를 홍보 글로 쓴다. 문제 하나가 글 하나가 된다.

| 경로 | 하는 일 | 언제 |
|---|---|---|
| Threads | 문제 카드와 그 문제로 바로 가는 링크를 올린다 | 매일 오후 5시 37분 (`threads.yml`) |
| 네이버, Bing | 사이트 주소를 IndexNow로 알린다 | 사이트가 새로 공개될 때마다 (`indexnow.yml`) |
| 카카오톡 등 | 링크를 공유하면 대표 이미지가 보인다 | 항상 |

- `cards.py`: `units/`의 문제로 카드 이미지와 글을 만든다. `python3 build.py && python3 ads/cards.py`
- `post.py`: 아직 올리지 않은 카드 하나를 올린다. 다 올렸으면 60일이 지난 카드부터 다시 올린다. `python3 ads/post.py --dry-run`은 미리 보기.
- 댓글, 팔로우, 메시지는 자동으로 하지 않는다. 다른 사람 글이나 카페에도 올리지 않는다.

## 처음 한 번 할 일

`THREADS_TOKEN`이 없으면 아무것도 올리지 않는다.

1. Threads에서 이 사이트 전용 공개 계정을 만든다. 본명은 쓰지 않는다.
2. [Meta for Developers](https://developers.facebook.com/apps)에서 앱을 만들고 Threads API 사용 사례를 고른다. 권한은 `threads_basic`, `threads_content_publish`.
3. 앱 역할에서 그 계정을 Threads 테스터로 추가하고, Threads 설정에서 초대를 수락한다.
4. 그 계정의 장기 액세스 토큰(60일)을 받는다.
5. 저장소 Settings → Secrets and variables → Actions에 `THREADS_TOKEN`으로 저장한다. 토큰을 파일이나 채팅에 붙여넣지 않는다.
6. Actions → "Threads에 문제 올리기" → Run workflow로 미리 보기를 확인한다.

토큰은 60일 뒤 끝난다. 이 저장소의 Secrets 쓰기 권한만 있는 GitHub 토큰(fine-grained)을 `SECRETS_PAT`로 저장하면 매주 자동으로 갱신한다. 없으면 60일마다 4~5번을 다시 한다.

## 멈추기

Actions → "Threads에 문제 올리기" → Disable workflow. 게시에 실패하면 실행이 실패로 표시된다.
