"""영상 틀 점검: 새 편이 기존 틀(No.009~011)과 같은지 확인한다. 하나라도 '틀림'이면 올리지 않는다.

사용법:
  python pipeline/check_template.py episodes/NNN_동물/script.json            (대본만, 음성 만들기 전)
  python pipeline/check_template.py episodes/NNN_동물/script.json output/NNN_xxx.mp4   (완성 영상까지)

보는 것
  1) 글꼴: pipeline/fonts 의 Pretendard 3종이 기존 영상과 같은 파일인지(지문), 이모지 글꼴이 있는지
  2) build.py: 기존 틀을 만든 원본과 같은지(고치면 틀이 바뀐다)
  3) 대본(script.json): 장면 6개 순서, 자막 표기(스킬①②③, 반전:, ?!), 쓸 수 있는 글자, 카드 항목, 배속 설정 없음
  4) 영상: 1080x1920 30fps, 길이 = 음성 + tail, 말 빠르기(배속 여부), 음성 길이
결과: 마지막 줄이 '통과' 또는 '틀림 N개'. 틀림이면 종료 코드 1.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401
import hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('SHORTS_FONT_DIR', os.path.join(HERE, 'fonts'))
LOCK = {
    'Pretendard-Black.ttf': '0a7c1fd65a599f9d25de860cc832ea9ac40c207775e33eb4344a4647392a2b5d',
    'Pretendard-ExtraBold.ttf': 'eedbd2877218242323bdff816684f7f5c325e54ae820d5b78eec9a5e5c7edef6',
    'Pretendard-Bold.ttf': 'c16b88c670d23e83fa1170c954cbc4822d3b8dad3c3cde15d798a94b43d97985',
}
BUILD_SHA = 'a9012adb2d57cfa41a8351275cb3ffe16bd652240795f365cc8ba8dd2c5a9e5b'  # 2026-12-09 중간 파일을 PC 임시 폴더로 옮긴 build.py (영상 결과는 12-03 원본과 같음)
CTA = '다음엔 어떤 동물이\n궁금하세요? 댓글로!'
# 큰 자막(caption)에 쓸 수 있는 글자: 한글, 영문, 숫자, 띄어쓰기, 줄바꿈, 아래 기호뿐. 이모지·꾸밈 기호 금지.
CAP_OK = re.compile(r"^[가-힣A-Za-z0-9 \n?!.,:%·℃①②③~\-]+$")
SPEED_MAX = 5.7   # 초당 글자 수. 기존 5.0~5.3 (1.2배속이면 약 6.2)

bad, warn = [], []
def ng(m): bad.append(m); print('틀림 ', m)
def ok(m): print('OK   ', m)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else ''
def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

if len(sys.argv) < 2:
    sys.exit(__doc__)
sp = sys.argv[1]; mp4 = sys.argv[2] if len(sys.argv) > 2 else None

# 1) 글꼴
for n, h in LOCK.items():
    (ok if sha(os.path.join(FONTS, n)) == h else ng)(f'글꼴 {n}' + ('' if sha(os.path.join(FONTS, n)) == h else ' 없음/다른 파일 -> python pipeline/setup_fonts.py'))
emo = [p for p in [os.environ.get('SHORTS_EMOJI_FONT', ''), os.path.join(FONTS, 'NotoColorEmoji.ttf'),
                          '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'] if p and os.path.exists(p)]
(ok if emo else ng)('이모지 글꼴 NotoColorEmoji' + ('' if emo else ' 없음 -> python pipeline/setup_fonts.py'))

# 2) build.py
(ok if sha(os.path.join(HERE, 'build.py')) == BUILD_SHA else ng)(
    'build.py 원본' + ('' if sha(os.path.join(HERE, 'build.py')) == BUILD_SHA else ' 과 다름 (고치지 말 것. git checkout 은 대표님께 요청)'))

# 3) 대본
S = json.load(open(sp, encoding='utf-8'))
no = re.search(r'(\d{3})', S.get('id', '')); no = no.group(1) if no else '???'
(ok if S.get('series') == f'사기캐 동물도감 · No.{no}' else ng)(f"series = '사기캐 동물도감 · No.{no}' (지금: {S.get('series')!r})")
(ok if S.get('dex_no') == f'도감 No.{no}' else ng)(f"dex_no = '도감 No.{no}'")
(ok if S.get('voice_file') else ng)('voice_file 있음 (ElevenLabs 음성 파일)')
(ok if S.get('tail') == 1.0 else ng)(f"tail = 1.0 (지금: {S.get('tail')})")
for k in ('rate', 'speed', 'atempo', 'tempo'):
    if k in S or any(k in x for x in S['scenes']): ng(f"'{k}' 설정 금지 (배속 금지)")
(ok if S.get('clean_hook', True) is True else ng)('첫 장면 로고·헤더 없음 (clean_hook 끄지 말 것)')
m = S.get('mascot', '')
(ok if m and len(m) <= 4 and not re.search(r'[가-힣A-Za-z0-9]', m) else ng)(f'mascot 이모지 1개 (지금: {m!r})')
t = S.get('title', '')
(ok if 4 <= len(t) <= 16 and 'elevenlabs' not in t.lower() else ng)(f'화면 제목 4~16자, elevenlabs 없음 (지금 {len(t)}자: {t!r})')

sc = S['scenes']
(ok if len(sc) == 6 else ng)(f'장면 6개: 훅·스킬①·스킬②·스킬③·반전·카드 (지금 {len(sc)}개)')
if len(sc) == 6:
    h, s1, s2, s3, tw, cd = sc
    (ok if h.get('caption', '').endswith('?!') and '\n' in h.get('caption', '') else ng)(f"훅 자막: 두 줄, '?!'로 끝 (지금: {h.get('caption')!r})")
    for i, s in enumerate((s1, s2, s3)):
        mark, word = '①②③'[i], ['원', '투', '쓰리'][i]
        (ok if re.fullmatch(f'스킬{mark} \\S.*', s.get('caption', '')) else ng)(f"스킬{i+1} 자막 '스킬{mark} 이름' (지금: {s.get('caption')!r})")
        (ok if s['text'].startswith(f'스킬 {word},') else ng)(f"스킬{i+1} 대사가 '스킬 {word},' 로 시작")
    (ok if tw.get('caption', '').startswith('반전: ') else ng)(f"반전 자막 '반전: ...' (지금: {tw.get('caption')!r})")
    (ok if tw['text'].startswith('그런데 반전!') else ng)("반전 대사가 '그런데 반전!' 으로 시작")
    (ok if cd.get('card') else ng)('마지막 장면 card: true')
    (ok if cd['text'].startswith('도감 등록 완료!') and cd['text'].rstrip().endswith('댓글로 알려주세요!') else ng)(
        "카드 대사 '도감 등록 완료! ... 등급은... ○! ... 댓글로 알려주세요!'")
    for s in sc[:5]:
        c = s.get('caption', '')
        (ok if CAP_OK.match(c) else ng)(f"자막 글자 {c!r}" + ('' if CAP_OK.match(c) else ' : 이모지·꾸밈 기호 금지(쓸 수 있는 기호 ?!.,:%·℃①②③~-)'))
        if s.get('hl') and s['hl'] not in c: ng(f"강조어 hl {s['hl']!r} 가 자막에 없음")
        if not s.get('hl'): ng(f'강조어 hl 없음: {c!r}')
        if s.get('label'): ng(f"label {s['label']!r}: AI·그림 이미지 금지라 쓰지 않음")
C = S.get('card', {})
(ok if C.get('rank') in ('S', 'A', 'B', 'C') else ng)(f"카드 rank S/A/B/C (지금: {C.get('rank')!r})")
st = C.get('stats', [])
(ok if len(st) == 4 and all(isinstance(v, int) and 0 <= v <= 100 for _, v in st) else ng)('카드 능력치 4개, 0~100 정수')
(ok if C.get('skill', '').count(' · ') == 2 else ng)(f"카드 skill 'A · B · C' (지금: {C.get('skill')!r})")
(ok if C.get('sub') else ng)(f"카드 sub '학명 · 별명' (지금: {C.get('sub')!r})")
(ok if C.get('cta') == CTA and C.get('cta_hl') == '어떤 동물' else ng)('카드 cta 문구·강조 그대로')
(ok if C.get('stamp_at', 1.3) in (1.3, 1.6) else ng)('stamp_at 1.3~1.6')

# 4) 영상
vf = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(sp)), S.get('voice_file', '')))
if os.path.exists(vf):
    vd = dur(vf)
    n = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', x['text'])) for x in sc)
    (ok if 35 <= vd <= 47 else ng)(f'음성 길이 35~47초 (지금 {vd:.1f}초)')
    (ok if n / vd <= SPEED_MAX else ng)(f'말 빠르기 {n / vd:.2f}글자/초 (기존 5.0~5.3, {SPEED_MAX} 넘으면 배속 의심)')
    if mp4:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                            '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.strip()
        (ok if r == '1080,1920,30/1' else ng)(f'영상 1080x1920 30fps (지금 {r})')
        md = dur(mp4)
        (ok if abs(md - (vd + S.get('tail', 1.0))) <= 0.25 else ng)(
            f'영상 길이 = 음성 + tail ({md:.2f}초 vs {vd + S.get("tail", 1.0):.2f}초. 다르면 영상이나 음성을 늘리거나 줄인 것)')
        print('\n화면 비교: python pipeline/frames.py', mp4, '로 만든 _check.png 를 branding/reference/011_ref_4.jpg 와 나란히 보고'
              ' 글꼴·노란 강조·헤더·진행 막대·카드 모양이 같은지 확인하세요.')
elif mp4 or os.path.exists(os.path.dirname(vf)):
    print('참고   음성 파일이 아직 없어 길이·빠르기 점검은 건너뜀')

print('\n통과' if not bad else f'\n틀림 {len(bad)}개 - 고친 뒤 다시 점검. 올리지 말 것.')
sys.exit(1 if bad else 0)
