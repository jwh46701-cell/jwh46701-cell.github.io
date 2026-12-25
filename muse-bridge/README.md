# 피클 × 뮤즈(Muse) 공유 버퍼 — `muse-bridge/`

> **상태:** `draft/muse-bridge-1225` 브랜치에 준비된 초안입니다. `main`에 병합되기 전에는 아래 `raw.githubusercontent.com/.../main/...` 주소가 **404**일 수 있습니다.
> **목적:** 피클이 검증한 콘텐츠·링크 패키지를 GitHub에 올려 두면, 뮤즈가 읽어 **Threads · Instagram · Facebook** 배포 초안과 댓글 FAQ 보고에만 사용합니다.

---

## 1. 뮤즈에게 그대로 붙여 넣을 초기 프롬프트

```text
너는 나의 메타 소셜(Threads · Instagram · Facebook) 배포 담당 비서야.
피클이 GitHub에 올려 두는 검증된 콘텐츠 패키지(queue.json)를 읽고 다음 규칙대로만 협업해 줘.

- 공유 버퍼 주소: https://raw.githubusercontent.com/jwh46701-cell/jwh46701-cell.github.io/main/muse-bridge/queue.json
  (아직 main에 병합되지 않아 404가 나오면 "아직 준비 중"이라고 나에게 알려 줘. 다른 곳에서 찾지 마.)
- 주간 지표 템플릿: https://raw.githubusercontent.com/jwh46701-cell/jwh46701-cell.github.io/main/muse-bridge/metrics.json

1. queue.json에서 status가 "ready"인 항목만 다뤄. 항목 1건마다 threads_draft(4~5개 포스트), instagram_caption, instagram_hashtags, facebook_post가 들어 있어.
2. 숫자·법령·금액은 verified_numbers와 원고에 있는 값만 그대로 써. 임의로 바꾸거나 반올림·추정하거나 새로운 수치·순위·후기를 만들지 마. caveats에 있는 "계산기 미반영" 항목을 숨기지 마.
3. 링크는 links 안에 있는 것만 써. 외부 언론사·뉴스 링크, 다른 쇼핑몰 링크, 제휴·홍보성 문구는 절대 넣지 마. 링크의 utm_source·utm_medium·utm_campaign을 지우거나 바꾸지 말고, 채널에 맞는 links.threads / links.instagram / links.facebook 세트를 그대로 써. shorts_url은 원본 그대로만 써.
4. 내가 직접 만든 계산기·블로그·상품이야. 상품을 언급할 때는 "직접 만든 상품(제휴 링크 아님)"이라는 점을 빼지 마. "추천·최고·1위" 같은 과장이나 없는 실적을 붙이지 마.
5. 게시 전에는 반드시 초안(또는 수정안)을 먼저 보여 주고 내 승인을 받은 뒤에만 발행해. 승인 전 자동 게시·예약 게시는 하지 마. 승인 범위는 나중에 내가 말로 넓힐 수 있어.
6. queue.json과 metrics.json은 읽기 전용이야. 파일을 수정하거나 커밋하지 말고, 발행 결과와 댓글 반응은 나에게 보고해 줘.
7. 발행이 끝나면 다음 네 가지를 정리해서 알려 줘:
   - 게시한 항목 id·채널·시각·게시물 링크
   - 반응이 좋았던 훅 1~3개
   - 댓글에서 많이 나온 질문 3개(원문 요약 + 채널)
   - 다음에 다뤄 주면 좋겠는 주제 제안 1~2개
8. 내가 승인하지 않은 댓글 답글·DM·팔로우·광고 집행·계정 설정 변경은 하지 마. 문의가 오면 "확인 후 안내"로 두고 나에게 넘겨.
```

---

## 2. 파일 규격

### 2.1 `queue.json` (피클 작성 → 뮤즈 읽기)

| 키 | 설명 |
| --- | --- |
| `schema_version` | 규격 버전 (현재 `1.0`) |
| `updated_at` | 갱신 시각 (Asia/Seoul, ISO 8601) |
| `producer` / `consumer` | 작성자(`pickle`) / 사용자(`muse`) |
| `source_repository` | `jwh46701-cell/jwh46701-cell.github.io` |
| `constraints` | 안전 규칙을 기계가 읽을 수 있게 정리한 블록 |
| `items[]` | 배포 패키지 목록 |

**`items[]` 각 항목:**

| 키 | 설명 |
| --- | --- |
| `id` | 항목 식별자 (`2026-12-25-183` 형식) |
| `status` | `"ready"` = 게시 초안 준비 완료. 뮤즈는 `"ready"`만 처리 |
| `campaign` | UTM `utm_campaign` 값 (`183` / `184` / `185`) |
| `published_at` | 원고 발행일 |
| `topic` | 주제 한 줄 |
| `hook` | 첫 줄에 쓸 핵심 훅 (검증 수치 기반) |
| `verified_numbers[]` | 계산기 함수 실행·원고에 실린 검증 수치만. `label` / `value` / 선택 `note` |
| `caveats[]` | 계산기에 반영되지 않은 항목·주의 문구 (짧게) |
| `links` | 아래 구조 참고 |
| `shorts_schedule` | 원본 쇼츠 공개 예약 시각(참고용) |
| `threads_draft[]` | Threads 스레드용 포스트 4~5개 (각 500자 이내) |
| `instagram_caption` | Instagram 캡션 (해시태그 제외 본문) |
| `instagram_hashtags[]` | Instagram 해시태그 배열 (15개) |
| `facebook_post` | Facebook 페이지·피드용 본문 |

**`links` 구조:**

```json
{
  "shorts_url": "https://youtube.com/shorts/원본ID",
  "threads":   { "blog_url": "...utm_source=threads&utm_medium=muse&utm_campaign=183",   "tool_url": "…", "product_url": "…", "shorts_url": "원본" },
  "instagram": { "blog_url": "...utm_source=instagram&utm_medium=muse&utm_campaign=183", "tool_url": "…", "product_url": "…", "shorts_url": "원본" },
  "facebook":  { "blog_url": "...utm_source=facebook&utm_medium=muse&utm_campaign=183",  "tool_url": "…", "product_url": "…", "shorts_url": "원본" }
}
```

- `blog_url` = 머니루틴 티스토리 심층 글
- `tool_url` = GitHub Pages 무료 계산기 웹툴
- `product_url` = 자사 직접 만든 디지털 상품 (Gumroad)
- `shorts_url` = 머니도파민 쇼츠 원본 (UTM 없음, 그대로 사용)

### 2.2 `metrics.json` (피클 작성, 뮤즈 참고)

- 주 1회 `utm_medium=muse` 기준 GA4 유입(세션·관여 세션)·외부 링크 클릭(블로그·계산기·상품·쇼츠)을 `by_source`(threads/instagram/facebook)와 `by_campaign`(183/184/185)으로 집계합니다.
- `muse_report`에 뮤즈가 보고한 게시 수·댓글 수·FAQ·잘 먹힌 훅을 적습니다.
- **측정 전 값은 추정하지 않고 `"데이터 없음"`으로 둡니다.** 확인된 0건만 `0`으로 적습니다.
- 뮤즈는 이 파일을 수정하지 않고, 주간 보고 시 댓글 FAQ·잘 먹힌 훅을 사용자/피클에게 전달합니다.

### 2.3 `README.md`

- 이 문서. 뮤즈 프롬프트·규격·안전 규칙의 원본입니다.

---

## 3. 안전 규칙 (필수)

1. **숫자 임의 수정 금지** — `verified_numbers`와 원고의 값을 그대로 씁니다. 반올림·추정·새 수치·새 비율·허위 후기·순위를 만들지 않습니다. `caveats`의 미반영 항목을 빼고 단정하지 않습니다.
2. **외부 언론사·뉴스·제휴 홍보 금지** — 링크는 `links`에 있는 것만 씁니다. 허용 도메인: `jwh46701.tistory.com`, `jwh46701-cell.github.io`, `jwhisper83.gumroad.com`, `youtube.com`. 다른 사이트·뉴스 기사·쇼핑몰·제휴 링크·홍보성 문구는 넣지 않습니다.
3. **직접 만든 상품 명시** — 상품을 언급할 때는 "직접 만든 상품(제휴 링크 아님)"을 표기합니다. "세무·법률·대출 자문 아님" 문구를 유지합니다.
4. **게시 전 사용자 승인** — 초안을 먼저 보여 주고 승인을 받은 뒤에만 게시합니다. 승인 없는 자동 게시·예약 게시·대량 게시는 하지 않습니다.
5. **UTM 유지** — 채널별 `links.<channel>` 세트를 그대로 씁니다. UTM 파라미터 삭제·변경·임의 추가 금지.
6. **저장소·계정 변경 금지** — 뮤즈는 `queue.json`·`metrics.json`을 수정하지 않습니다. 피클도 뮤즈의 메타 계정 설정을 바꾸지 않습니다.
7. **개인정보·비밀값 금지** — 이 디렉터리에는 비밀키·비밀번호·전화번호·주소·결제 정보가 없습니다. 앞으로도 넣지 않습니다.
8. **댓글 대응 범위** — 뮤즈는 댓글 질문을 요약해 보고만 하고, 승인 없는 개별 답글·DM·팔로우·광고 집행은 하지 않습니다.

---

## 4. `main` 병합 후 접근 URL (예시)

`draft/muse-bridge-1225`를 `main`에 병합한 뒤에만 아래 주소가 살아납니다.

- Raw (뮤즈가 읽기용)
  - `https://raw.githubusercontent.com/jwh46701-cell/jwh46701-cell.github.io/main/muse-bridge/queue.json`
  - `https://raw.githubusercontent.com/jwh46701-cell/jwh46701-cell.github.io/main/muse-bridge/metrics.json`
  - `https://raw.githubusercontent.com/jwh46701-cell/jwh46701-cell.github.io/main/muse-bridge/README.md`
- GitHub Pages (같은 내용의 정적 파일)
  - `https://jwh46701-cell.github.io/muse-bridge/queue.json`
  - `https://jwh46701-cell.github.io/muse-bridge/metrics.json`
  - `https://jwh46701-cell.github.io/muse-bridge/README.md`

> `raw.githubusercontent.com`은 CDN 캐시 때문에 병합 직후 잠깐 이전 내용이 보일 수 있습니다. 갱신 직후에는 캐시를 무시하고 다시 읽거나 `?t=시각`을 붙여 확인하세요.

---

## 5. 공개 범위 안내

- 이 저장소는 GitHub Pages로 공개되는 정적 사이트입니다. `muse-bridge/`를 `main`에 병합하면 위 파일 내용은 **누구나 볼 수 있습니다**.
- 그래서 여기에는 **공개돼도 괜찮은 초안만** 담았습니다: 이미 공개된 블로그·계산기·상품 URL, 이미 블로그에 안내된 예약 쇼츠 URL, 공개 발행 원고의 검증 수치. 비공개 수치·개인정보·비밀값·결제 정보는 없습니다.
- 기존 웹툴·`index.html`·`about.html`·`ads.txt`·`robots.txt`·`sitemap.xml` 등은 이 작업에서 일절 수정하지 않았습니다. `muse-bridge/` 3개 파일만 추가됩니다.

---

## 6. 주간 운영 (제안)

| 시점 | 담당 | 하는 일 |
| --- | --- | --- |
| 매일 | 피클 | 새 원고·쇼츠·상품 링크가 나오면 `items[]`에 `status: "ready"` 추가 |
| 매일 | 뮤즈 | 승인된 초안 게시 → 게시 결과와 댓글 반응 보고 |
| 매주 월요일 | 피클 | GA4 `utm_medium=muse` 유입·클릭과 뮤즈 댓글 FAQ를 `metrics.json`에 반영 |
| 매주 월요일 | 우현님 | 지표 확인 후 반복 주제·다음 상품 방향 결정 |
