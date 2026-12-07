# P&P에서 "사기캐 동물도감" 채널 운영하기 (전체 안내서)

지금 Claude 클라우드에서 돌아가는 쇼츠 제작·업로드 전체를 **P&P(대표님 PC의 AI 직원 회사)** 로 옮기기 위한 문서입니다.
필요한 것, 되는 것, 안 되는 것, 막혔을 때 할 일을 모두 적었습니다.

- 대표님이 읽을 곳: 0장, 2~5장, 11~17장
- P&P 직원(쇼츠 PD)이 매번 읽을 곳: **6장 "매일 작업 절차"** 와 7~10장
- 함께 있는 문서: `DAILY.md`(제작 규칙 원본), `PLAN.md`(채널 기획·편성), `ANALYSIS.md`(성과 분석 기록), `schedule.json`(편성표), `episodes_log.json`(제작 기록)


> **2026-12-07 대표 결정: 자동 운영(건별 승인 없음).** 제작·편집·유튜브 업로드를 대표 승인 없이 진행한다. 설정과 매일 순서는 `pnp/유튜브팀_자동운영지침.md` 가 기준이며, 이 문서의 "결재 후 게시"·"승인 후 음성 생성" 문구보다 우선한다. ElevenLabs Starter 구독(12/07)으로 제목의 elevenlabs.io 표시도 필요 없다.

---

## 0. 한눈에 보기

### 0-1. 되는 것 (P&P에서 그대로 가능)
| 일 | 방법 |
|---|---|
| 사실 조사·대본 쓰기 | P&P 직원(Claude)이 웹 검색으로 직접 |
| 영상 소재 모으기 | `pipeline/find_footage.py`, `pipeline/wm_photos.py` (파이썬) |
| 음성 만들기 | `pipeline/tts_elevenlabs.py` (API 키, P&P 결재 도구로 승인 후) |
| 편집 | `pipeline/build.py` (파이썬 + ffmpeg) |
| 완성 영상 점검 | `pipeline/frames.py` 로 미리보기 한 장 → 직원이 이미지로 직접 봄 |
| 발음 점검 | `pipeline/check_voice.py` |
| vidIQ 에 영상 올리기 | `pipeline/vidiq_upload.py` (파이썬, 실제 업로드로 확인 완료) |
| 유튜브 예약 게시 | vidIQ 커넥터 → **P&P 승인함 결재 후** |
| 공개 확인 | `pipeline/check_public.py` |
| 기록 커밋 | `git add`, `git commit` |
| 매일 자동 실행 | P&P 예약(트리거) |

### 0-2. 안 되는 것 / 막힌 것 (대안 있음)
| 막힌 것 | 이유 | 대안 |
|---|---|---|
| `curl`, `wget` | P&P 가 "외부로 보내기"로 늘 막음 | `python pipeline/download.py`, `python pipeline/vidiq_upload.py` |
| vidIQ 가 주는 `sh -c '…curl…'` 업로드 명령 | 위와 같음 | 그 명령 안의 storage 주소만 꺼내 `vidiq_upload.py` 에 넘김 |
| `git push` | P&P 가 늘 막음 | 대표님이 가끔 직접 올림(5-5) |
| `ffmpeg`, `ffprobe` 직접 실행 | 개발 프리셋에 없음 | 파이썬 도구(`frames.py`, `check_voice.py`, `build.py`)가 안에서 부름. 꼭 필요하면 직원 "명령 허용"에 `ffmpeg` 추가 |
| `bash pipeline/setup.sh` | P&P 직원에게 bash 실행을 맡기지 않음 | 대표님이 처음에 한 번 Git Bash 에서 직접 실행 |
| `rm`, `del` 등 지우기 | P&P 가 늘 막음(휴지통으로만) | 지울 필요 없음. 다시 만들면 덮어씀 |
| 작업 폴더의 `CLAUDE.md` 자동 읽기 | P&P 가 `--setting-sources` 로 개인·작업 폴더 설정을 막음 | 직원 지침에 "PNP_GUIDE.md 6장을 먼저 읽어라"를 넣어 둠(5-3) |
| "읽기만" 모드에서 파이썬 실행 | 읽기만은 명령 0개 | 공개 확인 예약도 "파일 고치기" 모드로 |

### 0-3. 아예 안 되는 것 (대안 없음 또는 사람이 해야 함)
| 안 되는 것 | 설명 | 사람이 할 일 |
|---|---|---|
| 이미 예약된 유튜브 영상 취소·교체 | vidIQ 로 `replaceScheduled` 해도 유튜브가 예약 시간을 유지해서 실패함(11/27 실제로 겪음) | 유튜브 스튜디오에서 예전 영상 삭제 |
| 쇼츠 맞춤 썸네일 넣기 | 쇼츠 썸네일은 유튜브 앱에서 장면을 고르는 방식. 맞춤 이미지 업로드는 인증된 채널만 가능 | 원하면 유튜브 앱에서 첫 장면으로 지정 |
| 유튜브 공식 API 로 직접 업로드 | 직접 만든 프로그램은 구글 심사 전까지 영상이 비공개로 잠김 | 당분간 vidIQ 사용 |
| vidIQ 분석 마음껏 쓰기 | 분석 1회에 5크레딧, 무료는 월 150 | 유튜브 스튜디오 화면을 캡처해 직원에게 주기 |
| 하루 4편 이상 업로드 | vidIQ 무료는 하루 3편 | 하루 1편 운영이면 문제 없음 |

---

## 1. 채널 정보

| 항목 | 값 |
|---|---|
| 채널 이름 | 사기캐 동물도감 |
| 핸들 | @사기캐동물도감1 |
| 채널 ID | `UC5QAseBqZ16d0qTXDHYLNHA` |
| 공개 시각 | 매일 14:00 (한국 시간), 하루 1편 |
| 제작 시각 | 매일 10:41 자동 시작 → 결재 → 14:00 예약 공개 |
| 형식 | 세로 쇼츠 1080×1920, 35~40초 |
| 마스코트 | 레서판다 탐험가 "도감 박사" (`branding/profile_final.png`) |
| 색 | 남색 `#0b1228` + 금색 `#ffc21a`, 글꼴 Pretendard |
| 목소리 | ElevenLabs Taehyung (`m3gJBS8OofDJfycyA2Ip`) |
| 유튜브 카테고리 | 15 (Pets & Animals) |
| 저장소 | github.com/parkhoni4999-cloud/MFR, 브랜치 `youtube-shorts` (**공개 저장소** – 키·개인정보 금지) |

---

## 2. 준비물 체크리스트

### 2-1. 계정
| 계정 | 상태 | 용도 | 비고 |
|---|---|---|---|
| 유튜브 채널 | 있음 | 게시 | vidIQ 에 연결돼 있음 |
| vidIQ | 있음 (무료) | 업로드·예약·분석 | 크레딧 월 150(12/09 충전), 업로드 하루 3편 |
| ElevenLabs | 있음 (무료) | 음성 | 월 10,000자(크레딧). **상업적 이용 불가로 알려짐** |
| Pixabay | 있음 | 실사 영상·사진 | API 키 필요 |
| GitHub | 있음 | 코드·기록 보관 | MFR 저장소 쓰기 권한 |
| Wikimedia Commons | 계정 불필요 | 실사 사진·영상 보충 | 요청 제한(429) 잦음 |

### 2-2. 키·비밀값 (어디에 두는지)
| 비밀값 | 두는 곳 | 절대 하면 안 되는 것 |
|---|---|---|
| Pixabay 키 | `pipeline/.pixabay_key` 파일 한 줄 (또는 Windows 환경 변수 `PIXABAY_API_KEY`) | 지침·대화·커밋에 적기 |
| ElevenLabs API 키 | `pipeline/.elevenlabs_key` 파일 한 줄 (커밋 안 됨) | 지침·대화·커밋에 적기 |
| vidIQ 로그인 | P&P 커넥터가 이 PC에만 보관 (OAuth) | 위와 같음 |
| GitHub 로그인 | Git 자격 증명 관리자 (대표님 PC) | 토큰을 파일에 적기 |

`.pixabay_key` 는 `.gitignore` 에 들어 있어 커밋되지 않습니다.

### 2-3. PC 프로그램
| 프로그램 | 버전 | 확인 명령 | 비고 |
|---|---|---|---|
| Git (Git Bash 포함) | 최신 | `git --version` | |
| Python | **3.12 권장** | `python --version` | 3.13 은 sherpa-onnx 1.10.46 휠이 없을 수 있음 |
| ffmpeg / ffprobe | 최신 | `ffmpeg -version` | PATH 에 있어야 함 |
| Node.js | P&P 설치 때 있음 | `node --version` | 준비 스크립트의 글꼴 받기에 씀(npm) |
| Claude Code | P&P 설치 때 있음 | P&P › 설정 › AI 카드 | |

### 2-4. 디스크
- 음성 인식 모델(sherpa) 약 300MB, 글꼴 약 30MB
- 편당 소재 영상 100~500MB(`assets/px/NNN`), 완성 영상 15~30MB
- 오래된 `assets/px/*` 는 가끔 직접 지워도 됩니다(커밋 안 되는 폴더).

---

## 3. 설치 (대표님이 처음 한 번)

### 3-1. 프로그램 설치 (PowerShell)
```powershell
winget install Git.Git
```
```powershell
winget install Python.Python.3.12
```
```powershell
winget install Gyan.FFmpeg
```
PowerShell 을 닫고 다시 연 뒤 확인합니다.
```powershell
python --version
```
```powershell
ffmpeg -version
```

### 3-2. 작업 폴더 받기
경로에 한글이 없는 곳을 권합니다(예: `C:\shorts`).
```powershell
git clone --branch youtube-shorts --single-branch https://github.com/parkhoni4999-cloud/MFR C:\shorts
```

### 3-3. 준비 스크립트 (Git Bash)
```bash
cd /c/shorts && bash pipeline/setup.sh
```
하는 일: 파이썬 패키지(edge-tts, sherpa-onnx 1.10.46, numpy, pillow) 설치, 한국어 음성 인식 모델 받기, Pretendard 글꼴, 이모지 글꼴(NotoColorEmoji) 받기, ffmpeg 확인.
마지막에 `setup ok` 가 나오면 성공입니다.

### 3-4. 설치 확인 (Git Bash)
```bash
cd /c/shorts && python pipeline/build.py episodes/010_까마귀/script.json assets/px/010 output
```
- 소재가 없어서 이 명령은 실패하는 게 정상입니다. 실패 메시지가 "파일을 찾을 수 없다(clip)"면 파이썬·패키지·글꼴 준비는 된 것입니다.
- 실제 시험은 6장 절차로 한 편을 만들어 봅니다.

### 3-5. Pixabay 키
`C:\shorts\pipeline\.pixabay_key` 파일을 메모장으로 만들고 키 한 줄만 저장합니다.

---

## 4. P&P 설정

### 4-0. 가장 빠른 방법: 팀 키트로 한 번에 설치 (권장)
작업 폴더의 `pnp/사기캐동물도감.pnpkit` 파일이 이 채널용 팀 키트입니다. P&P 의 키트 검사기로 통과를 확인했습니다(12/01).
- 들어 있는 것: 유튜브팀, 직원 2명(쇼츠 PD = 만들기, 쇼츠 검수 = 보고만), 작업 순서 "쇼츠 한 편 만들기", 예약 2개(매일 10:41 제작, 14:07 공개 확인), 필요한 연결 안내(ElevenLabs, vidIQ, Pixabay 키, 작업 폴더)
- 설치: P&P › 직원 › 팀 › 키트 열기 → `C:\shorts\pnp\사기캐동물도감.pnpkit` 고르기 → 미리보기에서 지침 전문 확인 → [설치]
- **설치 뒤 꼭 바꿀 것** (P&P 가 안전을 위해 키트를 이렇게 들여옴)
  1. 쇼츠 PD 권한: "읽기만" → **파일 수정 허용**, 명령 허용 **개발 프리셋**
  2. 예약 2개: 꺼진 채 들어옴 → 시험 한 편이 잘 된 뒤에 **켜기**
  3. 쇼츠 PD 의 AI 를 가장 강한 모델로 고정(자동 분배 끄기 권장 – 품질 유지)
- 키트를 쓰면 4-2, 4-4, 5-1~5-5 를 손으로 하지 않아도 됩니다. 4-1(작업 폴더)과 4-3(커넥터)은 직접 해야 합니다.

### 4-1. 작업 폴더
P&P › 설정 › 작업 폴더 → `C:\shorts`

### 4-2. 팀과 직원
P&P › 직원 › 인사팀
- 팀: **유튜브팀**
- 직원: **쇼츠 PD** 1명
  - 쓰는 AI: Claude (대본·사실 확인 품질 때문에 강한 모델)
  - 권한: **파일 수정 허용**
  - 명령 허용: **개발(dev) 프리셋**
    - 들어 있는 것: python, py, pip install, git add, git commit, git status/diff/log, cp, mv, mkdir, ls, cat 등
    - 추가 권장: 없음 (ffmpeg 는 파이썬 도구가 대신 부름)
  - 주의: 개발 프리셋은 파이썬으로 무엇이든 실행할 수 있습니다. 이 작업 폴더에서만 쓰세요.

### 4-3. 연결 도구(커넥터)
P&P › 회사 기억 › 회사 능력 › 커넥터 → 추가 → 결재

| 커넥터 | 붙이는 범위 | 쓰는 도구 | P&P 위험 분류(예상) |
|---|---|---|---|
| ElevenLabs | (쓰지 않음) | P&P 에서 브라우저 로그인 불가(동적 등록 없음) → 6장 4단계 A(API 키) 사용 | 생성 전 결재 도구로 대표 승인 |
| vidIQ | 유튜브팀 | `vidiq_video_upload`, `vidiq_social_post_draft_create`, `vidiq_social_post_draft_update`, `vidiq_social_post_draft_get`, `vidiq_social_post_publish`, `vidiq_social_post_status`, `vidiq_balance` | 게시는 **외부 발송 → 매번 결재**, 초안 만들기는 쓰기 → 결재 |

- 분류가 예상과 다르면 P&P 에서 도구마다 바꿀 수 있습니다. **게시(`vidiq_social_post_publish`)는 반드시 결재로 두세요.**
- 초안 만들기·올리기까지 매번 결재가 귀찮으면, 그 도구만 "쓰기 결재 안 받음"으로 바꿔도 됩니다(게시 전까지는 아무것도 공개되지 않음).

### 4-4. 예약 (P&P › 업무 › 예약)
| 이름 | 언제 | 맡길 곳 | 방식 |
|---|---|---|---|
| 쇼츠 매일 제작 | 매일 10:41 | 유튜브팀 / 쇼츠 PD | 파일 고치기 |
| 쇼츠 공개 확인 | 매일 14:07 | 유튜브팀 / 쇼츠 PD | 파일 고치기 (읽기만이면 파이썬 실행 불가) |

할 일 글은 5장에 있습니다.

---

## 5. P&P에 붙여 넣을 글

### 5-1. 팀 지침 (800자 이내)
```
유튜브 쇼츠 채널 "사기캐 동물도감"(채널 ID UC5QAseBqZ16d0qTXDHYLNHA)을 운영합니다.
작업 폴더의 PNP_GUIDE.md 6장 "매일 작업 절차"를 먼저 읽고 그대로 따릅니다. 규칙은 7~10장에 있습니다.
확인된 사실만 쓰고 출처를 facts.md 에 남깁니다. 유튜브 게시는 대표 결재 없이는 절대 하지 않습니다.
키·비밀번호는 출력하거나 파일에 적지 않습니다. 막히면 무엇이 막혔는지 짧게 보고하고 멈춥니다.
```

### 5-2. 직원 소개
- 직함: 쇼츠 PD
- 잘하는 일: 사실 조사, 대본, 영상 편집, 업로드 준비

### 5-3. 직원 지침 (2000자 이내)
```
너는 유튜브 쇼츠 채널 "사기캐 동물도감"의 PD다. 일을 시작할 때마다 작업 폴더의 PNP_GUIDE.md 6장을 읽고 그 순서대로 한다. 7~10장의 규칙을 지킨다.

핵심 규칙
- 콘셉트: "친숙한 동물의 반전" 또는 "진짜 신비한 동물". 잘 알려지지 않은 사실(지명도 중·하) 위주. facts.md 에 출처 URL.
- 구성: 훅 → 스킬 3개 → 반전 → 도감 카드. 35~40초, 음성은 배속하지 않는다.
- 음성: ElevenLabs Taehyung(m3gJBS8OofDJfycyA2Ip), eleven_v4, generations_count 1, 재시도 금지. [whispering]은 "그런데 반전!"에만.
- 첫 단어가 된소리(ㄲ,ㄸ,ㅃ,ㅆ,ㅉ)면 "아니," 등을 앞에 붙이고, check_voice.py 로 확인한다.
- 실사 영상 우선. 다른 종·그림·조각상·AI 이미지·사체는 쓰지 않는다. 미리보기 이미지를 직접 본다.
- 완성 영상은 frames.py 미리보기를 직접 보고, 첫 장면에 동물 얼굴이 보이는지 확인한다.
- curl·git push 는 막혀 있다. 받기는 download.py, vidIQ 올리기는 vidiq_upload.py 를 쓴다.
- 유튜브 게시(vidiq_social_post_publish)는 승인함 결재가 난 뒤에만 한다.
- 크레딧이 드는 생성은 한 번만. 실패하면 다시 부르지 말고 보고한다.
- 막히면 무엇이 막혔는지 짧게 보고하고 멈춘다. 지어내지 않는다.
```

### 5-4. 예약 "쇼츠 매일 제작" 할 일 (2000자 이내)
```
오늘(한국 시간) 사기캐 동물도감 쇼츠 1편을 만든다. 작업 폴더의 PNP_GUIDE.md 6장 "매일 작업 절차"를 0단계부터 8단계까지 따른다.
episodes_log.json 에 오늘 날짜 항목이 이미 있으면(drafted/scheduled/uploaded) 새로 만들지 말고 상태만 보고한다.
유튜브 게시는 결재가 난 뒤에만 한다. 결과로 영상 파일 경로, 제목, 공개 시각, 쓴 ElevenLabs 크레딧, 남은 크레딧을 보고한다.
```

### 5-5. 예약 "쇼츠 공개 확인" 할 일
```
python pipeline/check_public.py 를 실행해 결과를 보고한다. 공개된 편이 있으면 episodes_log.json 이 갱신되므로 git add episodes_log.json, git commit -m "공개 확인" 으로 커밋한다.
오늘 편이 아직 비공개면 "유튜브 스튜디오에서 확인해 주세요"라고 알린다.
```

### 5-6. 대표님이 가끔 할 일: GitHub 에 올리기 (Git Bash)
```bash
cd /c/shorts && git push origin HEAD:youtube-shorts
```

---

## 6. 매일 작업 절차 (P&P 직원용)

모든 명령은 작업 폴더(저장소 맨 위)에서 실행한다. Windows 에서는 `python` (안 되면 `py`).

### 0단계. 오늘 할 일 정하기
1. 오늘 날짜를 한국 시간으로 정한다.
2. `episodes_log.json` 에 오늘 날짜(date) 항목이 drafted/scheduled/uploaded 로 있으면 → 상태만 보고하고 끝.
3. `schedule.json` 에서 오늘 날짜 항목을 찾는다: `no`(도감 번호), `animal`, `en`(영어), `theme`.
   - 없으면 마지막 항목 다음으로, PLAN.md 4장의 두 기둥을 번갈아(월·수·금·일 = 친숙한 동물의 반전, 화·목·토 = 진짜 신비한 동물) 아직 안 한 동물을 골라 추가한다.
4. 이번 편 폴더: `episodes/NNN_동물이름/` (NNN = 세 자리 번호, 예: `011_아홀로틀`)

### 1단계. 사실 조사 → `facts.md`
- 웹 검색으로 후보 사실 **6개 이상**.
- 표 형식: `| 사실 | 지명도 | 출처 |`
  - 지명도 상: 흔한 상식, 다른 쇼츠에 자주 나옴 (예: 문어 심장 3개)
  - 중: 다큐·영문 기사에는 있으나 한국에선 잘 모름
  - 하: 논문·대학 보도자료·최근 10년 연구
- 출처 우선순위: 논문/대학·연구기관 > 과학 매체(내셔널지오그래픽, 사이언스뉴스 등) > 백과사전. 블로그·잡학 사이트만 있으면 쓰지 않는다.
- 스킬 3개 + 반전 중 **3개 이상은 중·하**. 상은 최대 1개, "○○는 다들 아시죠? 진짜는 지금부터예요" 식 2초 도입으로만.
- 최근 연구 1개 이상 넣고, 자막에 "2024년 연구"처럼 연도를 보인다.
- 출처가 하나뿐이거나 수치가 엇갈리면 빼거나 "~로 알려져 있어요"로 완화한다.
- 확인 못 한 사실은 facts.md 에 "(미사용) 출처 확인 못 함"으로 남긴다.

### 2단계. 대본 → `script.json`
- 바로 전 편(예: `episodes/010_까마귀/script.json`)을 복사해서 고친다.
- 장면 순서(6개):
  1. 훅: 질문형 한 문장. 친숙한 동물이면 "○○가 ~한다고?", 신비한 동물이면 "이게 진짜 동물이라고?"류
  2. 스킬 원
  3. 스킬 투
  4. 스킬 쓰리
  5. 반전: "그런데 반전! …"
  6. 도감 카드(`"card": true`)
- 카드 장면 text: `"도감 등록 완료! ○○의 등급은... 에스! 여러분은 다음에 어떤 동물이 궁금하세요? 댓글로 알려주세요!"`
  - sub 는 `에스` 대신 `S`
- 내레이션(text)의 숫자는 한글로("이천이십사 년", "열에 넷"), 화면 자막(sub)에는 숫자로("2024년", "4까지").
- 첫 단어가 된소리(ㄲ ㄸ ㅃ ㅆ ㅉ)로 시작하면 앞에 "아니," 등을 붙인다 (예: "아니, 까마귀가…").
- 대본 글자 수: text 합계 **300~330자** (약 40초). 실제 크레딧은 감정 태그까지 세서 약 400 (18-5).
- 필드 설명은 7장.

### 3단계. 영상 소재
```
python pipeline/find_footage.py assets/px/NNN --en "<영어 이름>" --sci "<학명>" --must <종 키워드,쉼표로> --extra "<행동 검색어,쉼표로>" --avoid "<헷갈리는 종,쉼표로>" --photos 6 --max 16
```
- 예(까마귀): `--en "crow" --sci "Corvus" --must crow,crows,corvus,raven --extra "black crow,crow flying" --avoid "scarecrow,magpie,jackdaw"`
- 결과: `assets/px/NNN/footage.json`(목록·추천 시작초 best_ss), `credits.json`(출처), `sheet_all.png`(미리보기)
- **`sheet_all.png` 를 직접 열어 본다.** 빼야 할 것: 다른 종(예: 송골매 검색에 섞인 독수리·황조롱이), 만화·3D·조각상·인형, 사체·먹히는 장면, AI 생성으로 보이는 것, 동물이 거의 안 보이는 풍경
- 실사 영상이 3개 미만이면 Wikimedia 사진 보충:
```
python pipeline/wm_photos.py assets/px/NNN --q "<학명>,<영어 이름>" --max 14
```
  - `sheet_photos.png` 를 직접 보고 핀 꽂힌 박물관 표본, 다른 속(genus)은 뺀다. 같은 속의 다른 종을 쓰면 설명란에 밝힌다.
  - 요청 제한(429)으로 몇 장 실패해도 정상. 받은 것만 쓴다.
- 장면마다 정한다: `clip`(파일 이름에서 확장자 뺀 것, 예 `px_208240`, `wmimg_142367550`), `ss`(시작 초, footage.json 의 best_ss 참고), `cx`(가로 중심 0~1), 필요하면 `fit`.
  - 첫 장면: 동물 **얼굴이 보이는** 가장 강렬한 실사. 몸통만 보이면 안 됨.
  - 가로 영상에서 동물이 잘리면 `cx` 를 옮기거나 `"fit": true` (전체 표시 + 흐린 배경).
  - 같은 영상을 다른 구간(ss)으로 여러 장면에 써도 된다.

### 4단계. 음성 (ElevenLabs)
P&P 에서는 **API 키 방식(A)** 을 씁니다. ElevenLabs 의 원격 커넥터는 P&P 에서 브라우저 로그인이 안 됩니다(12/02 확인 – 아래 "참고"). 커넥터가 연결돼 있는 환경(Claude 클라우드)만 B 방식을 씁니다.

**A. API 키 방식 (P&P 기본)**
1. 남은 크레딧 확인:
```
python pipeline/tts_elevenlabs.py --usage
```
   **남음이 400 미만이면 멈추고 보고**한다.
2. 미리 보기(크레딧 안 듦): 감정 태그가 붙은 글과 글자 수가 나온다.
```
python pipeline/tts_elevenlabs.py episodes/NNN_동물이름/script.json
```
   - 태그 규칙은 자동: 훅 `[amazed]`, 스킬 `[excited]`/`[curious]` 번갈아, 반전 `[whispering] 그런데 반전! [amazed] …`, 카드 `[cheerful]`. 장면에 `"tag"` 를 적으면 그걸 쓴다.
3. (12/07부터 승인 단계 없음) 보내는 글이 600자 이하인지만 확인하고 바로 4번을 한다.
4. 실제로 만들기(한 번만):
```
python pipeline/tts_elevenlabs.py episodes/NNN_동물이름/script.json --yes
```
   - script.json 의 voice_file 위치(assets/voice/NNN.mp3)에 저장된다. 이미 파일이 있으면 만들지 않고 멈춘다(크레딧 보호).
   - 오류가 나도 **다시 실행하지 않고** 오류 문구를 보고한다.

**B. 커넥터 방식 (Claude 클라우드처럼 커넥터가 될 때만)**
1. `account_get_usage` 로 남은 크레딧 확인(400 미만이면 멈춤).
2. `creative_generate_speech`: voice_id `m3gJBS8OofDJfycyA2Ip`, model_id `eleven_v4`, generations_count **1**, flow_id `HIOAXHcdBCtgWqC1zVQ8`, prompt 는 A-2 미리 보기 글과 같게. 같은 생성을 다시 부르지 않는다.
3. `creative_get_flow_run_status` 로 완료를 기다린 뒤 content_url 을 `python pipeline/download.py "<content_url>" assets/voice/NNN.mp3` 로 저장.

**참고: 커넥터가 안 되는 이유**
ElevenLabs 원격 MCP 서버(https://api.elevenlabs.io/v1/mcp)는 앱이 스스로 등록하는 "동적 등록"을 지원하지 않아서, P&P 는 "클라이언트 ID 를 직접 넣어 주세요"라고 묻는다. 그런데 ElevenLabs 는 일반 사용자에게 클라이언트 ID 를 발급하는 화면이 없다. 그래서 P&P 에서는 커넥터 대신 API 키 방식을 쓴다. 예전의 로컬 ElevenLabs MCP 서버(uvx elevenlabs-mcp, API 키 사용)는 2026-08 에 지원이 끝나(보관 처리) 권하지 않는다.

5. 발음 확인:
```
python pipeline/check_voice.py assets/voice/NNN.mp3
```
   인식된 글에 동물 이름이 바르게 나오는지 본다. 틀리면 대표에게 보고(다시 만들면 크레딧이 또 듦).
6. 길이 확인: 35~45초면 그대로 쓴다. **배속을 걸지 않는다**(11/27 대표 결정).

### 5단계. 편집
```
python pipeline/build.py episodes/NNN_동물이름/script.json assets/px/NNN output
```
- 결과: `output/<id>.mp4`, `output/<id>_timing.json`, `output/<id>_description.txt`
- 점검:
```
python pipeline/frames.py output/<id>.mp4
```
  `output/<id>_check.png` 를 직접 열어 본다.
  - 첫 장면: 로고 없이 동물 얼굴 + 큰 질문 자막
  - 스킬 자막(스킬① ② ③)과 화면이 맞는지
  - 자막이 화면 밖으로 잘리지 않는지
  - 엉뚱한 화면(다른 종, 빈 풍경)이 없는지
  - 도감 카드: 이름·능력치·S 도장·"다음엔 어떤 동물이 궁금하세요? 댓글로!"
- 이상하면 script.json 의 clip/ss/cx/fit/zoom 을 고치고 다시 만든다(음성은 다시 만들지 않음).

### 6단계. 업로드 초안 (vidIQ 커넥터)
1. 파일 크기(바이트) 확인:
```
python -c "import os;print(os.path.getsize('output/<id>.mp4'))"
```
2. `vidiq_video_upload` 를 `localFile` 로 부른다: path(절대 경로), sizeBytes, contentType `video/mp4`, title `NNN 동물이름`
3. 돌아온 `command` 는 **실행하지 않는다**(curl 이 막혀 있음). 그 글 맨 끝 쪽 따옴표 안의 `https://storage.googleapis.com/...` 주소를 그대로 꺼내:
```
python pipeline/vidiq_upload.py output/<id>.mp4 "<storage.googleapis.com 주소 전체>"
```
   - 주소는 1시간 안에 써야 한다. 지나면 1번부터 다시.
4. `vidiq_video_upload` 를 `uploadId` 로 다시 불러 `status: ready` 확인.
5. `vidiq_social_post_draft_create`
   - media: `[{"type":"video","id":"<uploadId>"}]`
   - destinations: platform `YOUTUBE`, platformAccountId `UC5QAseBqZ16d0qTXDHYLNHA`, categoryId `15`, privacyStatus `public`, publishAt `YYYY-MM-DDT14:00:00+09:00`, title, tags
   - text: 설명란 (9장 틀)
6. (12/07부터) 4장 품질 관문(자동운영지침)을 통과했으면 결재를 기다리지 않는다.
7. 바로 `vidiq_social_post_publish`(postId, revision).
   - 14:00 이 지나서 승인되면: `vidiq_social_post_draft_update` 로 publishAt 을 없애고 privacyStatus `public` 으로 고친 뒤 게시.
8. `vidiq_social_post_status` 로 `completed` 와 `postUrl` 확인.

주의
- 초안을 고치면(`draft_update`) 예약 시각(`scheduledFor`)이 사라질 수 있다. 고친 뒤 결과의 scheduledFor 가 비었으면 publishAt 을 다시 넣는다.
- 고친 뒤에는 revision 이 바뀐다. 게시할 때 새 revision 을 쓴다.
- 업로드 한도 초과 오류: vidIQ 무료는 하루 3편, **한국 시간 17:00 에 초기화**. 17:05 이후 다시.

### 7단계. 기록
1. `episodes_log.json` 에 추가:
```json
{"no": 11, "animal": "아홀로틀", "date": "2026-12-03", "status": "scheduled",
 "youtube_url": "https://www.youtube.com/watch?v=...", "vidiq_post_id": "...",
 "voice": "elevenlabs", "made_on": "2026-12-03", "concept": "진짜 신비한 동물", "length_s": 41.2}
```
   - 결재 전이면 status `drafted`, 게시 후 `scheduled`, 공개 확인 후 `uploaded`
2. 커밋:
```
git add episodes schedule.json episodes_log.json
```
```
git commit -m "No.011 아홀로틀"
```
   - mp4·음성·소재(`output/`, `assets/`)는 `.gitignore` 로 빠짐. 강제로 넣지 않는다.
   - `git push` 는 하지 않는다(막혀 있음).

### 8단계. 보고
- 영상 파일 경로, 제목, 공개 시각, 유튜브 주소
- 쓴 ElevenLabs 크레딧, 남은 크레딧
- 빼거나 바꾼 것(쓰지 못한 사실, 다른 종 사진 사용 등)

---

## 7. `script.json` 필드 사전

### 7-1. 맨 위
| 필드 | 필수 | 예 | 설명 |
|---|---|---|---|
| `id` | 필수 | `"011_axolotl"` | 출력 파일 이름 (`output/011_axolotl.mp4`) |
| `series` | 필수 | `"사기캐 동물도감 · No.011"` | 화면 위 작은 글씨 |
| `dex_no` | 권장 | `"도감 No.011"` | 카드 왼쪽 위 |
| `title` | 필수 | `"재생하는 괴물"` | 화면 위 제목 (짧게) |
| `mascot` | 권장 | `"🦎"` | 진행 막대 위 이모지 |
| `voice` | 필수 | `"ko-KR-HyunsuMultilingualNeural"` | voice_file 이 없을 때만 쓰는 무료 음성 |
| `voice_file` | 권장 | `"../../assets/voice/011.mp3"` | script.json 위치 기준 상대 경로 |
| `tail` | 선택 | `1.0` | 끝에 붙이는 여유 초(기본 0.8) |
| `clean_hook` | 선택 | `true` | 첫 장면 로고·진행 막대 숨김(기본 true) |
| `card` | 필수 | 아래 | 도감 카드 |
| `scenes` | 필수 | 아래 | 장면 목록 |

### 7-2. `card`
| 필드 | 예 | 설명 |
|---|---|---|
| `name` | `"아홀로틀"` | 카드 이름 |
| `sub` | `"Ambystoma mexicanum · 재생의 달인"` | 학명 · 별명 (짧게, 도장과 겹치지 않게) |
| `rank` | `"S"` | S/A/B |
| `stats` | `[["재생력",100],["귀여움",95],["생존력",40],["덩치",15]]` | 4개, 0~100 |
| `skill` | `"팔다리 재생 · 영원한 아기 · 뇌까지 복구"` | 고유 스킬 한 줄 (길면 글자가 줄어듦) |
| `stamp_at` | `1.6` | 카드 시작 후 도장 찍는 초 |
| `cta` | `"다음엔 어떤 동물이\n궁금하세요? 댓글로!"` | 카드 안 질문 (고정) |
| `cta_hl` | `"어떤 동물"` | 질문에서 노란색으로 강조할 말 |

### 7-3. `scenes[]` 한 장면
| 필드 | 필수 | 예 | 설명 |
|---|---|---|---|
| `text` | 필수 | `"스킬 원, 팔다리 재생. …"` | 내레이션 원문 (음성 프롬프트와 같게) |
| `sub` | 선택 | `"스킬 원, 팔다리 재생. … 2024년 …"` | 화면 자막을 text 와 다르게 보일 때 (숫자 등) |
| `caption` | 카드 빼고 필수 | `"스킬① 팔다리 재생"` | 큰 자막. `\n` 으로 줄바꿈 |
| `hl` | 권장 | `"팔다리 재생"` | 큰 자막에서 노란색으로 강조할 말 |
| `clip` | 필수 | `"px_208240"` | `assets/px/NNN/` 안 파일 이름(확장자 빼고) |
| `ss` | 필수 | `9.0` | 영상 시작 초 (사진이면 0) |
| `cx` | 필수 | `0.45` | 가로 중심 0(왼쪽)~1(오른쪽). fit 이어도 넣는다 |
| `zoom` | 권장 | `[1.0, 1.2]` | 장면 동안 확대 시작→끝 |
| `fit` | 선택 | `true` | 전체를 보이고 뒤는 흐리게 (사진, 잘리는 가로 영상) |
| `fit_scale` | 선택 | `1.3` | fit 일 때 크기 배율 (너무 크면 다시 잘림, 1.1~1.4) |
| `label` | 선택 | `"연출 이미지"` | 오른쪽 위 작은 표시 (AI·연출 이미지일 때) |
| `card` | 카드 장면만 | `true` | 도감 카드 장면 |

---

## 8. 도구 사전 (`pipeline/`)

| 파일 | 하는 일 | 사용법 | 비고 |
|---|---|---|---|
| `setup.sh` | 패키지·모델·글꼴 설치 | `bash pipeline/setup.sh` (Git Bash, 대표님) | 처음 한 번 |
| `find_footage.py` | Pixabay 영상 + Wikimedia 영상(+사진 보충) 수집, 움직임 점수, 미리보기 | 6장 3단계 | Pixabay 키 필요, Wikimedia 는 4분 안에 끊음 |
| `wm_photos.py` | Wikimedia 실사 사진 → 12초 mp4 | `--q "검색어,…" --max 14` | 1280px, 8초 간격, CC0/PD/CC BY 만 |
| `download.py` | 주소의 파일 저장 (curl 대신) | `python pipeline/download.py "<https 주소>" <경로>` | https 만 |
| `vidiq_upload.py` | vidIQ 저장소로 영상 올리기 (curl 대신) | 6장 6단계 | 실제 업로드로 확인 완료(11/30) |
| `build.py` | 음성 정렬·자막·카드·배경음 합성 → mp4 | 6장 5단계 | 음성 파일이 있으면 그걸 씀 |
| `frames.py` | 완성 영상 미리보기 한 장 | `python pipeline/frames.py output/<id>.mp4` | 장면 시작마다 + 끝 |
| `check_voice.py` | 내레이션 앞부분 음성 인식 | `python pipeline/check_voice.py <mp3> [초]` | 기본 3.5초 |
| `check_public.py` | 예약 편 공개 확인, 기록 갱신 | `python pipeline/check_public.py` | 200=공개, 403=비공개, 404=삭제 |
| `asr.py` | 구간별 음성 인식 (내부용) | `python pipeline/asr.py <wav> <json>` | check_voice 가 씀 |
| `fetch_pixabay.py` | (옛 방식) Pixabay 영상만 | 쓰지 않음 | find_footage 로 대체 |

---

## 9. 콘텐츠 규칙

### 9-1. 콘셉트 (2026-11-27 변경, 12/02 편부터)
- **친숙한 동물의 반전** (월·수·금·일): 누구나 아는 동물의 처음 듣는 사실. Pixabay 실사가 많아 화질도 좋음.
- **진짜 신비한 동물** (화·목·토): 존재 자체가 신기한 동물. 첫 화면만 봐도 "저게 뭐야?"
- 예전 요일 테마(바다·작은 생물·맹수…)는 폐지.
- 댓글로 들어온 "궁금한 동물"은 편성표 빈자리·교체 후보로 우선.

### 9-2. 구성·길이
- 훅 → 스킬 3개 → 반전 → 도감 카드. **35~40초**, 배속 없음.
- 길이 단축(25초) 실험은 대표 결정으로 철회(11/27).
- 다음 편 예고는 넣지 않는다.

### 9-3. 음성
- Taehyung, eleven_v4, 1회 생성.
- 감정 태그: 훅 [amazed], 스킬 [excited]/[curious], 반전 "[whispering] 그런데 반전! [amazed]", 카드 [cheerful].
- **[whispering]은 반전에만**(스킬에 넣으면 구성이 어색함 – 11/27 대표 지적).
- 첫 단어 된소리 주의(까마귀 → 가마귀로 들림 – 11/27 대표 지적).

### 9-4. 화면
- 첫 장면: 로고·제목 없이 실사 + 큰 질문 자막(빌드가 자동). 이 장면이 썸네일 겸용.
- 둘째 장면부터 위쪽에 채널 로고·시리즈·제목, 아래 진행 막대.
- 메인 큰 자막 + 아래 대본 자막(작은 글씨)이 함께 나옴.
- AI 생성으로 보이는 이미지는 쓰지 않는다. 꼭 써야 하면 `"label": "연출 이미지"` 와 설명란 고지.

### 9-5. 제목
- 궁금증형 + `#shorts`, 100자 이내. 동물 이름은 설명란 첫 줄에.
- 예: `까마귀가 숫자를 센다고? #shorts`, `먹혀도 살아 나오는 벌레의 정체 #shorts`

### 9-6. 설명란 틀
```
<훅 문장>?! 사기캐 동물도감 No.NNN <동물>

<이모지> <한 줄 소개>
- <스킬1 이름>: <설명> (<저자 연도, 학술지>)
- <스킬2 이름>: <설명>
- <스킬3 이름>: <설명>
- 반전: <설명> (<출처>)

💬 다음엔 어떤 동물이 궁금하세요? 댓글로 알려주세요!

#<동물> #동물 #신기한사실 #동물상식 #shorts

※ 능력치·등급은 재미로 보는 점수입니다.
(같은 속 다른 종 사진을 썼으면) ※ 영상 속 사진은 <동물>(<학명>)과 같은 속의 근연종입니다.

영상 출처 (Pixabay, Pixabay Content License): <작가들>
영상 출처 (Wikimedia Commons): "<파일 이름>" by <작가>, <라이선스>
음성: AI 내레이션 / 배경음악: 자체 제작
```
- 출처 작가·라이선스는 `assets/px/NNN/credits.json` 에서 가져온다(실제로 쓴 clip 만).

### 9-7. 태그
`["<동물>", "<분류: 새/곤충/바다생물 등>", "동물", "신기한사실", "동물상식", "사기캐동물도감", "shorts"]`

---

## 10. 결재·안전 규칙
1. **유튜브 게시는 품질 관문 통과 후에만** (12/07부터 대표 건별 승인 없음, 자동운영지침 4장).
2. 크레딧이 드는 생성(ElevenLabs)은 한 번만. 실패해도 다시 부르지 않고 보고.
3. 키·토큰·비밀번호를 출력·파일·커밋에 넣지 않는다. 오류 메시지에 키가 섞이면 가린다.
4. MFR 저장소는 공개. 개인정보(이메일 등)도 커밋하지 않는다.
5. 라이선스: Pixabay(Pixabay Content License), Wikimedia 는 **CC0 / 퍼블릭 도메인 / CC BY 만**. CC BY-SA, NC, ND 는 쓰지 않는다(유튜브 표준 라이선스와 충돌).
6. 사실은 확인된 것만. 못 찾으면 빼고 보고. 지어내지 않는다.
7. 이미 예약된 영상을 바꿔야 하면 대표에게 알린다(스튜디오에서 직접 삭제 필요).

---

## 11. 외부 서비스 한도·비용

| 서비스 | 한도 | 편당 사용 | 이번 달 상태 (11/30) | 주의 |
|---|---|---|---|---|
| ElevenLabs 무료 | 월 10,000 크레딧(글자) | 약 300~450 | 약 4,900 남음, 12/23 무렵 초기화 | **매일 1편이면 한 달 약 12,000 필요 → 무료로는 부족.** 상업적 이용도 불가로 알려짐 → 수익 창출 전 유료 플랜(Starter 이상) 권장 |
| vidIQ 무료 | 유튜브 업로드 하루 3편 / 크레딧 월 150 | 업로드 1 / 크레딧 0 | 크레딧 15, 12/09 충전 | 분석 1회 5크레딧, `vidiq_update_video` 는 5크레딧 |
| Pixabay | 무료, 요청 한도 넉넉 | 검색 몇 번 | - | 키 필수 |
| Wikimedia | 무료 | 사진 10여 장 | - | 429 요청 제한 잦음. 1280px 썸네일만 받기 |
| Claude (P&P) | 대표님 요금제 한도 | 편당 상당량 | - | 사실 조사·이미지 확인이 많이 씀 |

ElevenLabs 크레딧이 부족할 때 대안: script.json 에서 `voice_file` 을 빼면 무료 음성(edge-tts, `ko-KR-HyunsuMultilingualNeural`)으로 만들어진다. 품질이 떨어지고 인터넷 연결이 필요하다. 대표님께 먼저 묻는다.

---

## 12. 자주 생기는 문제와 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| 첫 장면에 동물 몸통만, 머리 잘림 | 가로 영상을 세로로 자름 | `cx` 를 머리 쪽으로(0.3~0.7), `zoom` 낮추기, 또는 `fit: true` |
| 사진 위아래 검은 띠 / 너무 작음 | fit 배율 | `fit_scale` 1.1~1.4 조정 |
| 자막이 말보다 1초 빠르거나 늦음 | 반복 단어, 쉼 없음 | 대본 문장에 쉼표 추가, 장면 경계 문장을 분명하게. build 가 쉼과 음성 인식으로 맞춤 |
| 카드 고유 스킬 글씨가 넘침 | 너무 김 | `card.skill` 줄이기 |
| 카드 sub 가 S 도장과 겹침 | 너무 김 | `card.sub` 줄이기 |
| 동물 이름 발음이 이상함 | 문장 첫 된소리 | "아니," 등 붙여 다시 생성(대표 확인 후) |
| 다른 종이 섞임 | 검색어가 넓음 | `--must` 를 학명·정확한 이름으로, `--avoid` 에 헷갈리는 종 |
| Pixabay 결과 0개 | 희귀종 | `wm_photos.py` 로 Wikimedia 사진, 같은 속 근연종(설명란 고지) |
| Wikimedia 429 | 요청 제한 | 기다렸다 다시. 받은 것만 써도 됨 |
| Wikimedia 400 "Use thumbnail sizes" | 허용 안 된 크기 | 1280px 사용(wm_photos.py 기본) |
| `vidiq_upload.py` 시작 실패 403 | 주소 1시간 만료 | `vidiq_video_upload`(localFile) 다시 불러 새 주소 |
| 업로드 한도 초과 | vidIQ 하루 3편 | 한국 17:05 이후 |
| 초안 고친 뒤 예약 시각 없음 | draft_update 동작 | publishAt 다시 넣기 |
| 예약 취소 실패 "YouTube kept its video's publish time" | 유튜브 쪽 제한 | 대표가 스튜디오에서 삭제 |
| `check_public.py` 가 계속 "비공개" | 유튜브 예약 지연 또는 실패 | 15분 뒤 다시, 그래도면 대표에게 스튜디오 확인 요청 |
| 삭제했는데 oEmbed 가 403 | 캐시 | 영상 페이지가 "Video unavailable" 이면 삭제된 것 |
| 이모지가 네모로 나옴 | 이모지 글꼴 없음 | `setup.sh` 다시 실행(NotoColorEmoji 받음) 또는 환경 변수 `SHORTS_EMOJI_FONT` |
| `sherpa_onnx` 설치 실패 | 파이썬 버전 | Python 3.12 사용 |
| 한글 폴더 이름 깨짐(git) | Windows 설정 | `git config --global core.quotepath false` |

---

## 13. 성과 분석
- 공개 다음 날부터 유튜브 스튜디오(또는 vidIQ 확장 프로그램) 화면을 캡처해 직원에게 주면 `ANALYSIS.md` 표에 기록한다.
- 볼 숫자:
  - 조회수, **참여 조회수(engaged views) 비율** = 첫 1~2초에 안 넘긴 비율 (지금 약 45~60%)
  - 평균 시청률, 좋아요·댓글·공유, 구독 증가
  - VPH(시간당 조회수): 줄다가 다시 오르면 2차 노출 신호
  - ">100x" 아웃라이어 점수는 영상이 20~30개 쌓이기 전엔 의미 없음
- 지금까지 알게 된 것(11/27): 조회의 97%가 쇼츠 피드. 남은 사람은 끝까지 봄(물곰 92%) → 첫 1~2초가 관건. 댓글·공유 0 → 질문을 "다음엔 어떤 동물이 궁금하세요?"로 바꿈.
- 실험 중: 12/01 폭탄먼지벌레부터 첫 장면 로고 제거, 궁금증형 제목, 덜 알려진 사실, 다음 동물 질문. 기존 편과 비교해 기록.

---

## 14. 옮기는 날 순서 (체크리스트)
1. [ ] 3장 설치 끝, `setup ok` 확인
2. [ ] `.pixabay_key` 넣음
3. [ ] P&P 작업 폴더 = `C:\shorts`
4. [ ] 팀 키트 설치(4-0) → 쇼츠 PD 권한 "파일 수정 허용" + 개발 프리셋으로 바꾸기 (키트를 안 쓰면 4-2와 5장대로 손으로)
5. [ ] vidIQ 커넥터 추가·로그인·결재, 유튜브팀에 붙이기 / ElevenLabs 는 API 키를 `pipeline/.elevenlabs_key` 에 저장(커넥터 아님)
6. [ ] **시험 한 편**: 예약 말고 업무로 직접 "PNP_GUIDE.md 6장대로 No.0NN ○○ 만들어 줘(게시는 하지 마)" → 영상·초안까지 확인
7. [ ] 시험 편 문제 없으면 예약 2개 켜기(4-0의 2번)
8. [ ] 하루 돌려 보고 문제 없으면, Claude 클라우드에 "클라우드 매일 예약 꺼줘"라고 말하기 (안 끄면 같은 날 두 번 만들어짐)
9. [ ] 클라우드에서 이미 예약해 둔 편(12/01 폭탄먼지벌레, 12/02 까마귀)은 그대로 둠. P&P 는 12/03 아홀로틀부터.
10. [ ] 가끔 `git push` (5-6)

---

## 15. 현재 상태 (2026-11-30 기준)

### 15-1. 만든 편
| No. | 동물 | 공개일 | 상태 | 주소 |
|---|---|---|---|---|
| 001 | 문어 | 11/23 | 공개 | https://www.youtube.com/watch?v=CzispKotRMg |
| 002 | 물곰 | 11/24 | 공개 | https://www.youtube.com/watch?v=djB4tmY_Vrk |
| 003 | 벌꿀오소리 | 11/25 | 공개 | https://www.youtube.com/watch?v=IOcOC4PLz7A |
| 004 | 송골매 | 11/26 | 공개 | https://www.youtube.com/watch?v=-ezHGd4Ro7w |
| 005 | 오리너구리 | 11/27 | 공개 | https://www.youtube.com/watch?v=w7ahhRMhkUo |
| 006 | 낙타 | 11/28 | 공개 | https://www.youtube.com/watch?v=duBUVrrzauo |
| 007 | 고양이 | 11/29 | 공개 | https://www.youtube.com/watch?v=8b8kXxAxtwY |
| 008 | 갯가재 | 11/30 | 공개 | https://www.youtube.com/watch?v=TW-8JqHgQf8 |
| 009 | 폭탄먼지벌레 | 12/01 | 예약 | https://www.youtube.com/watch?v=iVVrHYwrX44 |
| 010 | 까마귀 | 12/02 | 예약 | https://www.youtube.com/watch?v=fsJ01x6mA6A |

### 15-2. 앞으로 편성 (schedule.json 이 기준)
| 날짜 | No. | 동물 | 기둥 |
|---|---|---|---|
| 12/03 목 | 011 | 아홀로틀 | 신비 |
| 12/04 금 | 012 | 비둘기 | 친숙 |
| 12/05 토 | 013 | 불멸 해파리 | 신비 |
| 12/06 일 | 014 | 강아지 | 친숙 |
| 12/07 월 | 015 | 개미 | 친숙 |
| 12/08 화 | 016 | 천산갑 | 신비 |
| 12/09 수 | 017 | 모기 | 친숙 |
| 12/10 목 | 018 | 별코두더지 | 신비 |
| 12/11 금 | 019 | 닭 | 친숙 |
| 12/12 토 | 020 | 아이아이 | 신비 |
| 12/13 일 | 021 | 돼지 | 친숙 |
| 12/14 월 | 022 | 꿀벌 | 친숙 |
| 12/15 화 | 023 | 해삼 | 신비 |
| 12/16 수 | 024 | 다람쥐 | 친숙 |
| 12/17 목 | 025 | 나무늘보 | 신비 |
| 12/18 금 | 026 | 소 | 친숙 |
| 12/19 토 | 027 | 아귀 | 신비 |
| 12/20 일 | 028 | 토끼 | 친숙 |
| 12/21 월 | 029 | 거미 | 친숙 |
| 12/22 화 | 030 | 갯민숭달팽이 | 신비 |
| 12/23 수 | 031 | 금붕어 | 친숙 |
| 12/24 목 | 032 | 오카피 | 신비 |
| 12/25 금 | 033 | 바퀴벌레 | 친숙 |
| 12/26 토 | 034 | 넓적부리황새 | 신비 |
| 12/27 일 | 035 | 오징어 | 친숙 |
| 12/28 월 | 036 | 참새 | 친숙 |

---

## 16. 아직 확인 못 한 것 (Windows 첫 실행 때 확인)
| 항목 | 왜 확인 못 했나 | 확인 방법 |
|---|---|---|
| `setup.sh` 가 Git Bash 에서 끝까지 도는지 | 리눅스에서만 실행해 봄 | 3-3 실행, `setup ok` |
| sherpa-onnx 1.10.46 Windows 설치 | 같음 | `python -c "import sherpa_onnx"` |
| 이모지 글꼴이 Windows Pillow 에서 컬러로 나오는지 | 같음 | 시험 편 미리보기에서 진행 막대 이모지 확인 |
| 한글 폴더·파일 이름(episodes/011_아홀로틀) | 같음 | 시험 편 |
| P&P 커넥터가 vidIQ 도구를 문제없이 중계하는지, 위험 분류가 4-3 표와 같은지 | P&P 안에서 안 돌려 봄 | 시험 편 |
| `tts_elevenlabs.py` 실제 생성(--yes)·--usage | 이 클라우드는 api.elevenlabs.io 가 막혀 있고 키도 없음. 미리 보기만 확인 | 시험 편 4단계 A |
| P&P 직원이 PNP_GUIDE.md 를 읽고 끝까지 따라가는지 | 같음 | 시험 편, 막힌 곳 보고받기 |

검증된 것: `vidiq_upload.py` 실제 업로드(11/30), `frames.py`, `check_voice.py`, `check_public.py`, `download.py`(Wikimedia), 기존 빌드 전체(리눅스).

---

## 17. 바뀐 결정 기록 (왜 이렇게 하는지)
| 날짜 | 결정 | 이유 |
|---|---|---|
| 초기 | 쇼츠, 동물 "사기캐 도감" 콘셉트, 무료 위주 | 대표 결정 |
| 11/23 | 다음 편 예고 빼기, 투표·랭킹 없음 | 대표 결정 |
| 11/24 | 대본 전체 자막 추가(메인 자막 유지) | 대표 요청 |
| 11/24 | 편성 유지하고 실사 영상 최대한 찾기 | 대표 요청 |
| 11/27 | 사람들이 정말 몰랐던 사실 위주 | 대표 요청 |
| 11/27 | 첫 장면 로고 제거, 궁금증형 제목 | 분석: 절반 이상이 첫 1~2초에 넘김 |
| 11/27 | 댓글 질문 "다음엔 어떤 동물이 궁금하세요?" | 대표 제안(등급 질문은 답하기 귀찮음) |
| 11/27 | 길이 단축·배속 철회, 원래 구성 유지 | 대표 결정 |
| 11/27 | 속삭임은 반전에만, 첫 단어 된소리 주의 | 대표 지적 |
| 11/27 | 콘셉트 두 기둥(친숙한 동물의 반전 / 진짜 신비한 동물), 12/02부터 | 대표 요청 |
| 11/30 | P&P 로 이전 준비, curl·git push 없이 되게 도구 추가 | 대표 요청 |

## 18. 첫 이전 시도에서 나온 문제와 답 (12/02, 유튜브팀 보고서 대응)

### 18-1. 음성 402 오류 (무료 계정 + 라이브러리 음성)
- 원인: Taehyung 은 ElevenLabs **음성 라이브러리** 목소리다. 무료 계정은 라이브러리 목소리를 **API 로는** 쓸 수 없어 402(결제 필요)가 난다.
- 앞선 10편은: 같은 대표님 ElevenLabs 무료 계정으로, API 가 아니라 **claude.ai 의 ElevenLabs 커넥터(ElevenLabs 웹 제작 도구 경로)** 로 만들었다. 그 경로에서는 라이브러리 목소리가 되었다. 그래서 P&P(API)로 옮기며 처음 드러난 문제다.
- 상업적 이용: 무료 플랜은 상업적 이용이 안 되는 것으로 알려져 있어, 채널 시작 때 대표님께 알렸다(수익 창출 전 유료 전환 필요). 아직 해결하지 않은 상태다.
- 선택지 (대표님 결정 필요)
  | 방법 | 목소리 | 비용 | 상업적 이용 |
  |---|---|---|---|
  | **A. ElevenLabs Starter 유료(권장)** | Taehyung 그대로 | 월 약 5~6달러, 월 30,000 크레딧(약 75편) | 가능 |
  | B. 무료 계정의 기본(premade) 목소리 | 바뀜(채널 목소리 달라짐) | 무료, 월 10,000(약 25편) | 불가 |
  | C. 음성만 Claude 클라우드 커넥터로 만들고 나머지는 P&P | 그대로 | 무료 | 불가 |
  | D. 무료 음성(edge-tts, voice_file 빼기) | 바뀜(기계음에 가까움) | 무료 | 확인 필요 |
- A 를 고르면 키는 그대로 쓰면 된다(요금제만 바꿈). B 를 고르면 `python pipeline/tts_elevenlabs.py --voices` 로 쓸 수 있는 목소리를 보고 `--voice <id>` 로 만든다.

### 18-2. API 키
- ElevenLabs › Developers › API Keys 에서 **새 키를 만들 때 한 번만 보이는 비밀 키(sk_ 로 시작하는 긴 글)** 를 저장한다. 목록에 보이는 "키 ID"(짧은 이름표)는 키가 아니다.
- 키 권한: **Text to Speech = 허용(Access)**, **User = 읽기(Read)**, **Voices = 읽기(Read)**. User 읽기가 없으면 `--usage` 가 401/403(user_read 부족)으로 실패한다.

### 18-3. 한글 인코딩(cp949) 오류
- 고쳤다(12/02): 모든 파이프라인 스크립트가 파일을 UTF-8 로 읽고 쓰며, 출력도 UTF-8 로 한다(`pipeline/_win.py`). 이제 `-X utf8` 없이 실행해도 된다.

### 18-4. Wikimedia 인증서 만료 오류
- 원인 후보: Windows 파이썬의 오래된 인증서 목록, PC 시계가 틀림, 백신·회사 보안 프로그램의 HTTPS 검사.
- 고쳤다(12/02): Windows 에서는 최신 인증서 묶음(certifi)으로 확인한다. `pip install certifi` (또는 setup.sh 다시 실행) 한 번이면 된다.
- 그래도 나면: PC 날짜·시각 확인 → 백신의 "HTTPS 검사" 끄기 또는 예외 → 그래도 안 되면 Wikimedia 는 건너뛰고 Pixabay 만 써도 된다(Wikimedia 는 보충용). 인증서 확인을 끄는 우회는 하지 않는다.

### 18-5. 글자 수 기준
- 대본 글자 수(script.json text 합계)와 크레딧은 다르다. **크레딧 = 실제로 보낸 글 전체**: 감정 태그([amazed] 등)와 장면 사이 줄바꿈까지 센다. 그래서 대본 326자 → 보내는 글 408자 → 약 408 크레딧이 정상이다(11/27 까마귀: 보낸 글 396자 → 396 크레딧 청구 확인).
- 기준: 대본 300~330자 = 보내는 글 약 390~420자 = 약 400 크레딧 = 음성 약 40초.

### 18-6. 확인 못 한 것에 대한 답
- 영상 길이: build.py 끝에 `done … 43.1 s` 처럼 나온다. 38~46초면 정상(카드 끝 여유 1초 포함).
- 8초보다 긴 장면: 소재 영상이 장면보다 짧으면 build.py 가 영상을 처음부터 다시 돌려 이어 붙인다(되감김이 보일 수 있음). 장면이 10초를 넘으면 그 장면을 둘로 나누거나 더 긴 영상을 고른다. 사진(wm_photos.py)은 12초짜리라 괜찮다.
- 소재의 AI 영상 여부: find_footage.py 가 "ai generated, 3d, animation, cartoon…" 태그를 자동으로 뺀다. 태그 없는 AI 영상은 sheet_all.png 를 눈으로 보고 판단한다(조명·움직임이 비현실적이면 빼기). 애매하면 쓰지 않는다.
- vidIQ 실제 호출: 시험 편 6단계에서 확인. 업로드(vidiq_upload.py)는 11/30 실제로 확인됨.

### 18-7. 파일 최신으로 받기
코드를 고쳤으니 작업 폴더를 최신으로 받아야 한다. 대표님이 Git Bash 에서:
```bash
cd /c/shorts && git pull origin youtube-shorts && pip install certifi
```
(P&P 직원이 하려면 명령 허용에 `git pull` 을 추가해야 한다.)

### 18-8. 2026-12-07 갱신: ElevenLabs Starter 구독 완료
- 요금제 starter 확인(12/07). 한 달 한도 34,179 크레딧, 다음 초기화 2027-01-03 10:17(한국).
- 이제 P&P 에서 `tts_elevenlabs.py` 로 Taehyung 을 쓸 수 있고(402 해결), 구독 중 만든 음성은 상업적 이용 가능·제목 표시 불필요.
- 남은 크레딧 기준선: 400 미만이면 멈추고 보고(그대로).
- 사용 한도 권장값: 한 번 최대 600자, 하루 최대 2회, 한 달 최대 15,000자, 기한 없음.
- No.001~011 은 무료 기간 음성이라 상업적 이용 불가 + 제목 출처 표시 필요. 수익 창출 전에 유료로 다시 녹음해 교체하는 것을 권장(편당 약 400크레딧).
- 주의: No.011 제목에 넣은 "elevenlabs.io" 가 유튜브에서 빠져 "| #shorts" 로만 보임(주소 형태 글자를 유튜브가 지운 것으로 보임). 출처 표시는 "ElevenLabs" 글자로 넣는 방법을 대표님과 정할 것.
