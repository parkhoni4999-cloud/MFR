# P&P에서 "사기캐 동물도감" 채널 운영하기

이 문서는 지금 Claude 클라우드에서 돌아가는 쇼츠 제작·업로드를 **P&P(대표님 PC의 AI 직원 회사)** 로 옮기는 안내서입니다.
- 1부: 대표님이 한 번만 하는 준비
- 2부: P&P에 그대로 붙여 넣을 글(직원 지침, 팀 지침, 예약)
- 3부: P&P 직원이 매일 따르는 작업 절차 (직원이 이 파일을 읽고 일함)

자세한 규칙은 같은 폴더의 `DAILY.md`(제작 규칙), `PLAN.md`(채널 기획), `ANALYSIS.md`(성과 분석)에 있습니다.

---

## 1부. 대표님이 한 번만 하는 준비

### 1-1. 프로그램 설치 (Windows)
PowerShell을 열고 하나씩 실행합니다.

```powershell
winget install Git.Git
```
```powershell
winget install Python.Python.3.12
```
```powershell
winget install Gyan.FFmpeg
```
설치 후 PowerShell을 닫았다 다시 엽니다. Node.js 와 Claude Code 는 P&P 설치 때 이미 있습니다.

### 1-2. 작업 폴더 만들기
P&P 작업 폴더로 쓸 곳(예: `C:\Users\대표\shorts`)에 저장소를 받습니다.

```powershell
git clone --branch youtube-shorts --single-branch https://github.com/parkhoni4999-cloud/MFR C:\Users\대표\shorts
```
그다음 **Git Bash** 를 열어 준비 스크립트를 한 번 실행합니다(모델·글꼴·파이썬 패키지 설치, 몇 분 걸림).

```bash
cd /c/Users/대표/shorts && bash pipeline/setup.sh
```
`setup ok` 가 나오면 끝입니다.

P&P › 설정 › **작업 폴더** 를 이 폴더로 정합니다.

### 1-3. Pixabay 키 넣기
`pipeline` 폴더에 `.pixabay_key` 라는 파일을 만들고, Pixabay 키 한 줄만 적어 저장합니다.
- 이 파일은 `.gitignore` 에 들어 있어 GitHub 에 올라가지 않습니다.
- 대화창이나 P&P 지침에 키를 적지 마세요.

### 1-4. 연결 도구(커넥터) 붙이기
P&P › 회사 기억 › 회사 능력(연결 도구) › 커넥터 에서 두 개를 추가하고 결재합니다.

| 커넥터 | 쓰는 곳 | 로그인 |
|---|---|---|
| **ElevenLabs** | 내레이션 음성 만들기 | 브라우저 로그인(OAuth) |
| **vidIQ** | 유튜브 업로드·예약, 분석 | 브라우저 로그인(OAuth) |

붙이는 범위는 **유튜브팀**(2부에서 만듦)으로 합니다.
P&P 는 쓰기·돈이 드는 도구를 부를 때마다 결재를 받습니다. 그래서 아래 두 가지는 매번 승인함에 올라옵니다(지금 채팅에서 "올려"라고 하던 것과 같은 역할).
- ElevenLabs 음성 만들기: 크레딧 사용
- vidIQ 게시(`vidiq_social_post_publish`): 유튜브에 올리기(외부 발송)

### 1-5. 클라우드 쪽 정리 (옮긴 뒤)
P&P 에서 하루 이상 문제없이 돌아가면, 지금 Claude 클라우드의 매일 예약 작업("사기캐 동물도감 매일 쇼츠 제작")을 끄라고 Claude 에게 말해 주세요. 둘 다 켜 두면 같은 날 영상이 두 번 만들어집니다.

---

## 2부. P&P에 붙여 넣을 글

### 2-1. 팀 만들기
P&P › 직원 › 인사팀 에서 **유튜브팀** 을 만들고 직원 1명을 고용합니다.
- 직함: `쇼츠 PD`
- 쓰는 AI: Claude (강한 모델 권장: 사실 확인·대본 품질이 중요)
- 권한: **파일 수정 허용**
- 명령 허용: **개발 프리셋** (python, git add, git commit 이 필요함)
  - P&P 는 `curl`, `git push` 를 늘 막습니다. 아래 절차는 그 둘 없이 되도록 만들어 두었습니다.

### 2-2. 팀 지침 (팀 설정에 붙여 넣기)
```
유튜브 쇼츠 채널 "사기캐 동물도감"(채널 ID UC5QAseBqZ16d0qTXDHYLNHA)을 운영합니다.
작업 폴더의 PNP_GUIDE.md 3부와 DAILY.md 를 먼저 읽고 그대로 따릅니다.
확인된 사실만 쓰고 출처를 facts.md 에 남깁니다. 유튜브 게시는 대표 결재 없이는 절대 하지 않습니다.
키·비밀번호는 출력하거나 파일에 적지 않습니다.
```

### 2-3. 직원 지침 (쇼츠 PD 지침에 붙여 넣기)
```
너는 유튜브 쇼츠 채널 "사기캐 동물도감"의 PD다. 매번 일을 시작하기 전에 작업 폴더의 PNP_GUIDE.md 3부를 읽고 그 순서대로 한다.

핵심 규칙
- 콘셉트: "친숙한 동물의 반전" 또는 "진짜 신비한 동물". 잘 알려지지 않은 사실(지명도 중·하) 위주. facts.md 에 출처 URL.
- 구성: 훅 → 스킬 3개 → 반전 → 도감 카드. 35~40초, 음성은 배속 없이.
- 음성: ElevenLabs Taehyung(m3gJBS8OofDJfycyA2Ip), eleven_v4, 1회만 생성(재시도 금지). [whispering]은 "그런데 반전!"에만.
- 첫 단어가 된소리(ㄲ,ㄸ,ㅃ,ㅆ,ㅉ)면 앞에 "아니," 등을 붙인다.
- 실사 영상 우선, 다른 종·그림·AI 이미지 쓰지 않음. 미리보기 이미지를 직접 본다.
- 유튜브 게시(vidiq_social_post_publish)는 승인함 결재가 난 뒤에만.
- 막히면 무엇이 막혔는지 짧게 보고하고 멈춘다. 지어내지 않는다.
```

### 2-4. 예약 (P&P › 업무 › 예약)
- 이름: `쇼츠 매일 제작`
- 언제: 매일 10:41
- 맡길 곳: 유튜브팀 / 쇼츠 PD, 방식: 파일 고치기
- 할 일(그대로 붙여 넣기):
```
오늘(한국 시간) 사기캐 동물도감 쇼츠 1편을 만든다. 작업 폴더의 PNP_GUIDE.md 3부 "매일 작업 절차"를 처음부터 끝까지 따른다.
episodes_log.json 에 오늘 날짜 항목이 이미 있으면(drafted/scheduled/uploaded) 새로 만들지 말고 상태만 보고한다.
유튜브 게시는 결재가 난 뒤에만 한다. 결과로 영상 파일 경로, 제목, 공개 시각, 쓴 크레딧을 보고한다.
```
공개 확인용 예약도 하나 더 둡니다.
- 이름: `쇼츠 공개 확인`, 매일 14:07, 방식: 읽기만
```
episodes_log.json 에서 오늘 날짜 편의 youtube_url 이 공개됐는지 확인한다: python pipeline/check_public.py 를 실행해 결과를 보고한다. 공개 안 됐으면 "유튜브 스튜디오에서 확인해 주세요"라고 알린다.
```

---

## 3부. 매일 작업 절차 (P&P 직원용)

모든 명령은 작업 폴더(저장소 루트)에서 실행합니다. Windows 에서는 `python3` 대신 `python` 을 씁니다.

### 0. 오늘 할 일 정하기
1. `schedule.json` 에서 오늘 날짜(한국 시간) 항목을 찾는다: 도감 번호(no), 동물(animal), 영어 이름(en), 테마(theme).
   - 없으면 PLAN.md 4장 두 기둥(친숙한 동물의 반전 / 진짜 신비한 동물)을 번갈아 새 동물을 골라 schedule.json 에 추가한다.
2. `episodes_log.json` 에 오늘 날짜가 이미 있으면 상태만 보고하고 끝낸다.
3. 이번 편 폴더: `episodes/NNN_동물이름/` (NNN 은 세 자리 번호)

### 1. 사실 조사
- 웹 검색으로 후보 사실 6개 이상을 찾고, 각각 지명도(상/중/하)와 출처 URL 을 `facts.md` 표에 적는다.
- 스킬 3개 + 반전 중 3개 이상은 지명도 중·하. 출처가 하나뿐이거나 수치가 엇갈리면 빼거나 "~로 알려져 있어요"로 쓴다.

### 2. 대본 (`script.json`)
- 형식은 바로 전 편(예: `episodes/010_까마귀/script.json`)을 복사해서 고친다.
- 장면: 훅(질문형 한 문장) → 스킬① ② ③ → "그런데 반전!" → 도감 카드(card: true)
- 카드 장면 text 끝: `"도감 등록 완료! ○○의 등급은... 에스! 여러분은 다음에 어떤 동물이 궁금하세요? 댓글로 알려주세요!"`
- 숫자는 내레이션(text)에선 한글로 읽게("이천이십사 년"), 화면 자막(sub)에는 숫자로("2024년").
- `card.cta` 는 `"다음엔 어떤 동물이\n궁금하세요? 댓글로!"`, `cta_hl` 은 `"어떤 동물"`.
- 대본 전체 글자 수 300~330자 (약 40초).

### 3. 영상 소재
```
python pipeline/find_footage.py assets/px/NNN --en "<영어 이름>" --sci "<학명>" --must <종 키워드들> --extra "<행동 검색어들>" --avoid "<헷갈리는 종>"
```
- `assets/px/NNN/sheet_all.png` 를 **직접 열어 보고** 다른 종·그림·조각상·사체·AI 이미지를 뺀다.
- 실사 영상이 3개 미만이면 Wikimedia 사진을 보충한다:
```
python pipeline/wm_photos.py assets/px/NNN --q "<학명>,<영어 이름>"
```
  `sheet_photos.png` 도 직접 보고, 핀 꽂힌 표본·다른 속(genus)은 뺀다. 같은 속의 다른 종을 쓰면 설명란에 밝힌다.
- 장면마다 clip(파일 이름에서 확장자 뺀 것), ss(시작 초, footage.json 의 best_ss 추천), cx(가로 중심 0~1)를 정한다. 첫 장면은 동물 얼굴이 보이는 가장 강렬한 실사.

### 4. 음성 (ElevenLabs 커넥터)
1. `account_get_usage` 로 남은 크레딧 확인. 400 미만이면 멈추고 보고한다.
2. `creative_generate_speech`: voice_id `m3gJBS8OofDJfycyA2Ip`, model `eleven_v4`, generations_count **1**, flow_id `HIOAXHcdBCtgWqC1zVQ8`. 프롬프트는 script.json 의 text 를 장면마다 빈 줄로 나누고 감정 태그만 붙인다([amazed] [excited] [curious] [cheerful], [whispering]은 "그런데 반전!"에만).
   - P&P 결재가 올라오면 대표 승인을 기다린다. **같은 생성을 다시 부르지 않는다**(크레딧이 두 번 나감).
3. `creative_get_flow_run_status` 로 완료될 때까지 기다린 뒤 content_url 을 받는다:
```
python pipeline/download.py "<content_url>" assets/voice/NNN.mp3
```
4. 첫 부분 발음 확인(특히 동물 이름): `python pipeline/check_voice.py assets/voice/NNN.mp3` → 인식된 글에 동물 이름이 바르게 나오는지 본다. 틀리면 첫 문장을 고쳐 다시 만들지 대표에게 묻는다.

### 5. 편집
```
python pipeline/build.py episodes/NNN_동물이름/script.json assets/px/NNN output
```
- 끝나면 `output/<id>.mp4` 에서 프레임 8장 정도를 뽑아 **직접 본다**: 첫 장면에 동물 얼굴이 보이는지, 자막 잘림, 엉뚱한 화면, 카드.
```
ffmpeg -y -loglevel error -ss 0.3 -i output/<id>.mp4 -frames:v 1 output/check_0.png
```
- 이상하면 clip/ss/cx/fit 을 고치고 다시 만든다.

### 6. 업로드 초안 (vidIQ 커넥터)
1. 파일 크기 확인 후 `vidiq_video_upload` 를 localFile(path, sizeBytes, contentType video/mp4)로 부른다.
2. 돌아온 command 는 실행하지 않는다(curl 이 막혀 있음). 그 안의 **storage.googleapis.com 주소**(맨 끝 쪽 따옴표 안)를 꺼내:
```
python pipeline/vidiq_upload.py output/<id>.mp4 "<storage.googleapis.com 주소>"
```
3. `vidiq_video_upload` 를 uploadId 로 다시 불러 `ready` 확인.
4. `vidiq_social_post_draft_create`:
   - platform YOUTUBE, platformAccountId `UC5QAseBqZ16d0qTXDHYLNHA`, categoryId 15, privacyStatus `public`
   - publishAt: 오늘 14:00 한국 시간(`YYYY-MM-DDT14:00:00+09:00`)
   - 제목: 궁금증형("~의 정체", "~한다고?") + ` #shorts`, 100자 이내
   - 설명: 첫 줄 요약 / 사실과 출처 / "💬 다음엔 어떤 동물이 궁금하세요? 댓글로 알려주세요!" / 해시태그 / "※ 능력치·등급은 재미로 보는 점수입니다." / 영상 출처 / "음성: AI 내레이션 / 배경음악: 자체 제작"
5. 대표에게 영상 경로·제목·공개 시각을 보고하고 **결재를 기다린다**. 승인되면 `vidiq_social_post_publish`(postId, revision). 14:00 이 지나서 승인되면 publishAt 을 없애고 바로 공개로 고친 뒤 게시.
6. `vidiq_social_post_status` 로 완료와 postUrl 확인.

주의
- 초안을 고치면(draft_update) 예약 시각이 사라질 수 있다. 고친 뒤 scheduledFor 가 비었으면 publishAt 을 다시 넣는다.
- vidIQ 무료 플랜은 유튜브 업로드 하루 3개(한국 시간 17:00 초기화). 한도 초과면 17:05 이후 다시 한다.
- 이미 예약된 유튜브 영상은 vidIQ 로 취소가 안 될 때가 있다. 바꿔야 하면 대표에게 유튜브 스튜디오에서 지워 달라고 알린다.

### 7. 기록
- `episodes_log.json` 에 추가: `{no, animal, date, status: "scheduled", youtube_url, vidiq_post_id, voice: "elevenlabs", made_on}`
- 커밋(파일 수정 범위만): `git add episodes schedule.json episodes_log.json` → `git commit -m "No.NNN ○○"`
  - mp4·음성·영상 소재(assets, output)는 커밋하지 않는다(.gitignore 처리됨).
  - `git push` 는 P&P 가 막으니 하지 않는다. 대표가 가끔 Git Bash 에서 `git push origin HEAD:youtube-shorts` 로 올린다.

### 8. 공개 확인 (14:07 예약)
```
python pipeline/check_public.py
```
오늘 편이 공개됐으면 episodes_log 상태를 uploaded 로 바꾸고 커밋한다.

---

## 부록. 현재 상태 (2026-11-30 기준)
- 공개 완료: No.001 문어 ~ No.008 갯가재
- 예약됨: 12/01 No.009 폭탄먼지벌레, 12/02 No.010 까마귀
- 다음 제작: 12/03 No.011 아홀로틀 (schedule.json 참고)
- ElevenLabs 무료 플랜은 상업적 이용이 안 되는 것으로 알려져 있음. 수익 창출 전에 유료 플랜 확인.
