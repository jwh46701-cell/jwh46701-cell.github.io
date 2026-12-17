# AI & 머니 데일리 — podcast

GitHub Pages에서 서비스하는 한국어 AI·머니 데일리 팟캐스트입니다.

- `index.html` — 웹 플레이어·구독 페이지 (`https://jwh46701-cell.github.io/podcast/`)
- `feed.xml` — RSS 2.0 + Apple Podcasts/Spotify용 `itunes:*` 태그 피드
- `cover.jpg` — 1400×1400 커버 아트
- `episodes.json` — 회차 메타데이터 (새 회차를 추가할 때 여기만 수정)
- `build_feed.py` — MP3의 정확한 바이트 크기(`os.stat`)와 길이(`ffprobe`)를 읽어 `feed.xml`을 다시 씁니다
- `episodes/epNNN-YYYY-MM-DD.mp3` — 회차 오디오

## 새 회차 추가

1. `episodes/epNNN-YYYY-MM-DD.mp3`를 추가합니다. (목표 길이 2~3분, 44.1kHz 모노 128kbps)
2. `episodes.json`의 `episodes` 배열 맨 앞에 새 항목을 추가합니다.
3. 피드를 다시 만들고 검증합니다.

```bash
python3 podcast/build_feed.py --check
```

4. `index.html`의 최신 회차 플레이어와 `sitemap.xml`의 `lastmod`를 갱신한 뒤 커밋·푸시합니다.
