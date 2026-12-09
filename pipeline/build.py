"""쇼츠 1편 빌드: script_<id>.json -> 음성(edge-tts) -> 실사 배경(Wikimedia 클립) -> 자막/그래픽 합성 -> mp4 + 업로드용 설명문.
사용법: python3 build.py script_short01.json <clips_dir> <out_dir>
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import asyncio, json, math, os, re, subprocess, sys, wave
import numpy as np
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SCRIPT, CLIPS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get('SHORTS_FONT_DIR', os.path.join(HERE, 'fonts'))
# 이모지 글꼴: 환경 변수 > pipeline/fonts (setup.sh 가 받음) > 리눅스 시스템 경로 (Windows 에서도 동작하게)
EMOJI = next((p for p in [os.environ.get('SHORTS_EMOJI_FONT', ''), os.path.join(FONT, 'NotoColorEmoji.ttf'),
              '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'] if p and os.path.exists(p)),
             os.path.join(FONT, 'NotoColorEmoji.ttf'))
W, H, FPS, SR, GAP = 1080, 1920, 30, 24000, 0.22
os.makedirs(OUT, exist_ok=True)
S = json.load(open(SCRIPT, encoding='utf-8'))
sc = S['scenes']
# 중간 파일(bg*.raw 는 편당 수 GB)은 결과 폴더가 아니라 이 PC 임시 폴더에 만든다: 결과 폴더가 구글 드라이브 안이어도 올라가지 않게.
# P&P 가 PNP_SCRATCH(드라이브 밖 PC 폴더)를 주면 그곳, 없으면 OS 임시 폴더. 빌드가 끝나거나 실패해도 지운다(SHORTS_KEEP_TMP=1 이면 남김).
import atexit, shutil, tempfile
_scratch = os.environ.get('PNP_SCRATCH') or tempfile.gettempdir()
os.makedirs(_scratch, exist_ok=True)
TMP = tempfile.mkdtemp(prefix=f"shorts-{re.sub(r'[^A-Za-z0-9_-]', '_', str(S.get('id', 'build')))}-", dir=_scratch)
if os.environ.get('SHORTS_KEEP_TMP') != '1':
    atexit.register(shutil.rmtree, TMP, ignore_errors=True)
print('tmp', TMP)

def run(*a):
    subprocess.run(a, check=True)


def chunk_text(text, maxlen=15):
    """대본을 읽기 좋은 한 줄 자막 조각으로 나눈다: 문장부호에서 끊고, 긴 구절은 띄어쓰기 기준으로 균등하게 나눔."""
    t = re.sub(r'\s+', ' ', re.sub(r'\.\.\.|…', ' ', text))
    parts = [p.strip().rstrip('.,').strip() for p in re.split(r'(?<=[.!?,])\s+', t) if p.strip()]
    out = []
    for p in parts:
        words = p.split()
        n = max(1, math.ceil(len(p) / maxlen))
        if n == 1:
            out.append(p); continue
        target = len(p) / n; cur = ''; acc = []
        for w in words:
            cand = (cur + ' ' + w).strip()
            if cur and len(acc) < n - 1 and abs(len(cand) - target) > abs(len(cur) - target):
                acc.append(cur); cur = w
            else:
                cur = cand
        acc.append(cur); out += acc
    merged, carry = [], ''  # 2글자 이하 조각("바로" 등)은 다음 조각 앞에 붙임
    for c in out:
        c = (carry + ' ' + c).strip() if carry else c; carry = ''
        if len(c.replace(' ', '')) <= 2:
            carry = c
        else:
            merged.append(c)
    if carry:
        if merged: merged[-1] += ' ' + carry
        else: merged.append(carry)
    return merged

# ---------------- 1. voice ----------------
async def tts():
    proxy = os.environ.get('HTTPS_PROXY')
    for i, s in enumerate(sc):
        await edge_tts.Communicate(s['text'], S['voice'], rate=S.get('rate', '+0%'), proxy=proxy).save(f'{TMP}/v{i}.mp3')
if S.get('voice_file'):
    # 외부(ElevenLabs) 내레이션 1개 파일 -> 무음 구간을 찾아 장면 경계 추정
    import re
    vf_ = os.path.join(os.path.dirname(os.path.abspath(SCRIPT)), S['voice_file'])
    run('ffmpeg', '-loglevel', 'error', '-y', '-i', vf_, '-ac', '1', '-ar', str(SR), '-f', 's16le', f'{TMP}/vall.raw')
    vall = np.fromfile(f'{TMP}/vall.raw', np.int16).astype(np.float32) / 32768
    det = subprocess.run(['ffmpeg', '-i', vf_, '-af', 'silencedetect=noise=-35dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True).stderr
    sil = [(float(a), float(b)) for a, b in zip(re.findall(r'silence_start: ([\d.]+)', det), re.findall(r'silence_end: ([\d.]+)', det))]
    mids = [(a + b) / 2 for a, b in sil]
    dur_all = len(vall) / SR
    # 무음으로 자른 조각을 음성인식 -> 대본 문장과 글자 유사도로 순서대로 매칭(DP)
    import difflib, sherpa_onnx
    AM = os.environ.get('SHORTS_ASR_DIR', os.path.join(HERE, 'models', 'sherpa-onnx-zipformer-korean-2024-06-24'))
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{AM}/encoder-epoch-99-avg-1.int8.onnx', decoder=f'{AM}/decoder-epoch-99-avg-1.onnx',
                                                       joiner=f'{AM}/joiner-epoch-99-avg-1.int8.onnx', tokens=f'{AM}/tokens.txt', num_threads=4)
    bnd = [0.0] + mids + [dur_all]
    A, AT = [], []  # 인식된 글자와 각 글자의 시각
    for a0, b0 in zip(bnd[:-1], bnd[1:]):
        st = rec.create_stream(); st.accept_waveform(SR, vall[int(a0 * SR):int(b0 * SR)]); rec.decode_stream(st)
        for tok, ts in zip(st.result.tokens, st.result.timestamps):
            for ch in re.sub(r'[^가-힣0-9a-zA-Z]', '', tok.replace('▁', '')):
                A.append(ch); AT.append(a0 + ts)
    norm = lambda s_: re.sub(r'[^가-힣0-9a-zA-Z]', '', s_)
    T = ''; starts = []
    for x in sc: starts.append(len(T)); T += norm(x['text'])
    mp = {}
    for blk in difflib.SequenceMatcher(None, T, ''.join(A), autojunk=False).get_matching_blocks():
        for q in range(blk.size): mp[blk.a + q] = blk.b + q
    cuts = [0.0]
    for st0 in starts[1:]:
        k = next((mp[q] for q in range(st0, len(T)) if q in mp), None)
        t0 = AT[k] - 0.12 if k is not None else cuts[-1] + 1
        near = [m for m in mids if abs(m - t0) < 0.35]  # 근처에 쉼이 있으면 쉼 위치로 스냅
        cuts.append(max(cuts[-1] + 0.5, min(near, key=lambda m: abs(m - t0)) if near else t0))
    cuts.append(dur_all)
    for i, x in enumerate(sc):
        x['start'], x['end'] = cuts[i], cuts[i + 1]
    print('cuts', [round(c, 2) for c in cuts], 'silences', [round(m, 2) for m in mids])
    for si, x in enumerate(sc):  # 대본 자막 조각별 시작 시각 (글자 타임스탬프 사용)
        if x.get('sub'):
            continue
        chs = chunk_text(x['text']); off = 0; times = []
        for c in chs:
            gi = starts[si] + off
            k = next((mp[q] for q in range(gi, min(gi + 12, len(T))) if q in mp), None)
            tt0 = AT[k] - 0.08 if k is not None else None
            times.append(tt0); off += len(norm(c))
        times[0] = x['start']
        sil_ends = [b_ for a_, b_ in sil]
        lens_ = [len(norm(c)) for c in chs]; rate = (x['end'] - x['start']) / max(1, sum(lens_))
        for j in range(1, len(times)):
            exp_t = x['start'] + rate * sum(lens_[:j])  # 말하는 속도로 예상한 시작 시각
            asr_t = times[j]
            prev_last = chs[j - 1].split()[-1].rstrip('!?')
            phrase_start = bool(re.search(re.escape(prev_last) + r'\s*[,.!?…]', x['text']))
            min_t = times[j - 1] + 0.09 * lens_[j - 1]
            if phrase_start:  # 문장부호 뒤: 예상 시각 근처(±0.8초)의 실제 쉼에 맞춤
                cand = [b_ for b_ in sil_ends if min_t < b_ < x['end'] - 0.2 and abs(b_ - exp_t) <= 0.8]
                if cand:
                    times[j] = min(cand, key=lambda b_: abs(b_ - exp_t)) - 0.05; continue
            # 쉼이 없으면 음성인식 시각, 단 예상과 0.9초 넘게 다르면 예상 시각 사용
            times[j] = asr_t if (asr_t is not None and abs(asr_t - exp_t) <= 0.9 and asr_t > min_t) else max(exp_t, min_t)
        for j in range(1, len(times)):
            if times[j] is None or not (times[j - 1] < times[j] < x['end']):
                times[j] = times[j - 1] + (x['end'] - times[j - 1]) / (len(times) - j + 1)
        x['subs'] = [(times[j], times[j + 1] if j + 1 < len(times) else x['end'] + 0.15, chs[j]) for j in range(len(chs))]
    parts, t = [vall], dur_all
else:
    asyncio.run(tts())
    parts, t = [], 0.0
    for i, s in enumerate(sc):
        run('ffmpeg', '-loglevel', 'error', '-y', '-i', f'{TMP}/v{i}.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', f'{TMP}/v{i}.raw')
        x = np.fromfile(f'{TMP}/v{i}.raw', np.int16).astype(np.float32) / 32768
        s['start'] = t; t += len(x) / SR; s['end'] = t; t += GAP
        parts += [x, np.zeros(int(SR * GAP), np.float32)]
for x in sc:
    if 'subs' not in x:
        chs = chunk_text(x.get('sub') or x['text'])
        w = [max(1, len(re.sub(r'\s', '', c))) for c in chs]; tot = sum(w); acc = x['start']; x['subs'] = []
        for c, wi in zip(chs, w):
            d_ = (x['end'] - x['start']) * wi / tot
            x['subs'].append((acc, acc + d_ + (0.15 if c is chs[-1] else 0), c)); acc += d_
voice = np.concatenate(parts)
TOTAL = t + S.get('tail', 0.8)  # 카드 질문을 읽을 시간
N = int(TOTAL * FPS)
print('voice', round(TOTAL, 1), 's')

# ---------------- 2. background clips (9:16 crop) ----------------
bg_frames = []  # per scene raw file + frame count
for i, s in enumerate(sc):
    nxt = sc[i + 1]['start'] if i + 1 < len(sc) else TOTAL
    dur = nxt - s['start']
    src = next((os.path.join(CLIPS, s['clip'] + e) for e in ('', '.mp4', '.webm') if os.path.isfile(os.path.join(CLIPS, s['clip'] + e))), None)
    if src is None: raise SystemExit(f"clip not found: {s['clip']}")
    x0 = f"max(0\\,min(iw-ih*9/16\\,iw*{s['cx']}-ih*9/32))"
    vf = f"crop=ih*9/16:ih:{x0}:0,scale={W}:{H}:flags=lanczos,fps={FPS},eq=contrast=1.06:saturation=1.15"
    if s.get('tint') == 'blue':
        vf += ",colorchannelmixer=rr=0.55:gg=0.8:bb=1.25:bg=0.15"
    if s.get('fit'):  # 가로 사진/영상 전체를 보여주고 위아래는 흐린 배경으로 채움
        fw = int(W * s.get('fit_scale', 1.25)) // 2 * 2
        vf = (f"split[a][b];[a]crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale={W}:{H},boxblur=30:2,eq=brightness=-0.12[bg];"
              f"[b]scale=w={fw}:h=900:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-200,fps={FPS},eq=contrast=1.06:saturation=1.15")
    run('ffmpeg', '-loglevel', 'error', '-y', '-stream_loop', '-1', '-ss', str(s['ss']), '-i', src, '-t', f'{dur:.3f}',
        '-vf', vf, '-an', '-pix_fmt', 'rgb24', '-f', 'rawvideo', f'{TMP}/bg{i}.raw')
    s['bg_n'] = os.path.getsize(f'{TMP}/bg{i}.raw') // (W * H * 3)

# ---------------- 3. graphics ----------------
f_cap = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', 100)
f_hook = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', 122)
f_cta = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', 64)
f_title = ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', 64)
f_tag = ImageFont.truetype(f'{FONT}/Pretendard-Bold.ttf', 38)
f_emoji = ImageFont.truetype(EMOJI, 109)
def emoji_img(e, size):
    im = Image.new('RGBA', (160, 140), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), e, font=f_emoji, embedded_color=True)
    im = im.crop(im.getbbox()); r = size / im.height
    return im.resize((int(im.width * r), size), Image.LANCZOS)
MASCOT = emoji_img(S.get('mascot', '🐙'), 120)

# static overlay: top/bottom shade + header
shade = np.zeros((H, W, 4), np.uint8)
yy = np.arange(H)[:, None]
a = np.clip((yy - H * 0.52) / (H * 0.3), 0, 1) * 200 + np.clip((H * 0.16 - yy) / (H * 0.16), 0, 1) * 120
shade[..., 3] = a.astype(np.uint8)
STATIC = Image.fromarray(shade, 'RGBA')
STATIC_HOOK = STATIC.copy()  # 첫 장면용: 헤더·로고 없이 그림자만 (2026-11-27 실험 B)
d = ImageDraw.Draw(STATIC)
d.rounded_rectangle([70, 150, W - 70, 318], 34, fill=(0, 0, 0, 215))
# 채널 로고(원형 + 금색 테두리)를 헤더 왼쪽에 고정
LOGO_PATH = os.path.join(HERE, '..', 'branding', 'profile_final.png')
tx0 = 70
if os.path.exists(LOGO_PATH):
    LS = 136
    lg = Image.open(LOGO_PATH).convert('RGBA').resize((LS, LS), Image.LANCZOS)
    mk = Image.new('L', (LS * 4, LS * 4), 0); ImageDraw.Draw(mk).ellipse([0, 0, LS * 4, LS * 4], fill=255)
    lg.putalpha(mk.resize((LS, LS), Image.LANCZOS))
    ring = Image.new('RGBA', (LS + 12, LS + 12), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse([0, 0, LS + 11, LS + 11], fill=(255, 194, 26, 255))
    STATIC.alpha_composite(ring, (88, 234 - (LS + 12) // 2)); STATIC.alpha_composite(lg, (94, 234 - LS // 2))
    tx0 = 88 + LS + 12
cx_txt = (tx0 + W - 70) / 2; avail = (W - 70) - tx0 - 40
fs = 64
while fs > 40 and d.textlength(S['title'], font=ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', fs)) > avail: fs -= 2
f_title2 = ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', fs)
d.text((cx_txt - d.textlength(S['series'], font=f_tag) / 2, 170), S['series'], font=f_tag, fill=(255, 224, 61))
d.text((cx_txt - d.textlength(S['title'], font=f_title2) / 2, 228 + (64 - fs) // 2), S['title'], font=f_title2, fill='white')

def ease_back(t):
    t = min(max(t, 0), 1); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

CAP_CACHE = {}
def caption_layer(s, font=None):
    font = font or f_cap
    key = (s['caption'], font.size)
    if key in CAP_CACHE: return CAP_CACHE[key]
    lines = s['caption'].split('\n'); lh = int(font.size * 1.24)
    im = Image.new('RGBA', (W, lh * len(lines) + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        hl = s.get('hl')
        segs = [(p, c) for p, c in ((line.split(hl, 1)[0], 0), (hl, 1), (line.split(hl, 1)[1], 0))] if hl and hl in line else [(line, 0)]
        x = (W - sum(dd.textlength(p, font=font) for p, _ in segs)) / 2
        for p, c in segs:
            dd.text((x, 10 + i * lh), p, font=font, fill=(255, 224, 61) if c else 'white', stroke_width=12, stroke_fill=(8, 10, 22))
            x += dd.textlength(p, font=font)
    CAP_CACHE[key] = im
    return im

CARD_CACHE = {}
f_cname = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', 96)
f_csub = ImageFont.truetype(f'{FONT}/Pretendard-Bold.ttf', 36)
f_cstat = ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', 44)
f_crank = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', 150)
f_csmall = ImageFont.truetype(f'{FONT}/Pretendard-Bold.ttf', 28)
CX0, CY0, CX1, CY1 = 90, 400, W - 90, 1560  # 도감 카드 영역

def card_base(c):
    """도감 카드의 고정 부분(패널, 이름, 스킬, 능력치 라벨)."""
    key = c['name']
    if key in CARD_CACHE: return CARD_CACHE[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([CX0, CY0, CX1, CY1], 44, fill=(11, 18, 40, 236), outline=(255, 194, 26), width=8)
    d.text((CX0 + 50, CY0 + 40), S.get('dex_no', ''), font=f_csub, fill=(255, 224, 61))
    d.text((CX0 + 50, CY0 + 100), c['name'], font=f_cname, fill='white')
    d.text((CX0 + 54, CY0 + 220), c.get('sub', ''), font=f_csub, fill=(159, 198, 255))
    y = CY0 + 330
    for lab, _ in c['stats']:
        d.text((CX0 + 50, y), lab, font=f_cstat, fill='white')
        d.rounded_rectangle([CX0 + 250, y + 10, CX1 - 150, y + 46], 18, fill=(255, 255, 255, 40)); y += 100
    sk = '고유 스킬  ' + c.get('skill', '')
    d.rounded_rectangle([CX0 + 40, CY1 - 250, CX1 - 40, CY1 - 110], 24, fill=(0, 0, 0, 150), outline=(255, 194, 26), width=3)
    fsz = 44
    while fsz > 26 and d.textlength(sk, font=ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', fsz)) > (CX1 - CX0 - 140): fsz -= 2
    fsk = ImageFont.truetype(f'{FONT}/Pretendard-ExtraBold.ttf', fsz)
    d.text((CX0 + 70, CY1 - 180 - fsz * 0.7), sk, font=fsk, fill=(255, 224, 61))
    d.text(((W - d.textlength('※ 능력치는 재미로 보는 점수입니다', font=f_csmall)) / 2, CY1 - 80), '※ 능력치는 재미로 보는 점수입니다', font=f_csmall, fill=(200, 210, 230))
    CARD_CACHE[key] = im
    return im

def draw_card(im, c, ls):
    k = ease_back(ls / 0.35)  # 카드가 아래에서 올라옴
    base = card_base(c)
    off = int((1 - k) * 500)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.alpha_composite(base, (0, off))
    d = ImageDraw.Draw(layer); y = CY0 + 330 + off
    for j, (lab, val) in enumerate(c['stats']):
        pr = min(max((ls - 0.4 - j * 0.12) / 0.7, 0), 1); pr = 1 - (1 - pr) ** 3
        x1 = CX0 + 250 + (CX1 - 150 - CX0 - 250) * val / 100 * pr
        if pr > 0: d.rounded_rectangle([CX0 + 250, y + 10, int(max(x1, CX0 + 290)), y + 46], 18, fill=(255, 194, 26))
        d.text((CX1 - 125, y), str(int(round(val * pr))), font=f_cstat, fill=(255, 224, 61)); y += 100
    im.alpha_composite(layer)
    st = (ls - c.get('stamp_at', 1.3)) / 0.25  # 등급 도장
    if st > 0:
        sc = 2.2 - 1.2 * min(st, 1); r = int(120 * sc)
        stamp = Image.new('RGBA', (r * 2 + 20, r * 2 + 20), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
        sd.ellipse([10, 10, r * 2 + 10, r * 2 + 10], fill=(255, 194, 26), outline=(11, 18, 40), width=max(4, int(12 * sc)))
        fr = ImageFont.truetype(f'{FONT}/Pretendard-Black.ttf', int(150 * sc))
        tw = sd.textlength(c['rank'], font=fr); sd.text((r + 10 - tw / 2, r + 10 - int(108 * sc)), c['rank'], font=fr, fill=(11, 18, 40))
        stamp = stamp.rotate(-10, resample=Image.BICUBIC, expand=True)
        a = min(st * 2, 1); stamp.putalpha(stamp.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(stamp, (CX1 - 140 - stamp.width // 2, CY0 + 150 - stamp.height // 2 + off))
    if c.get('cta'):  # 등급 도장 뒤 시청자 질문 (댓글 유도)
        cp = (ls - c.get('stamp_at', 1.3) - 0.5) / 0.3
        if cp > 0:
            cl = caption_layer({'caption': c['cta'], 'hl': c.get('cta_hl')}, f_cta)
            k2 = 0.6 + 0.4 * ease_back(cp)
            cr = cl.resize((max(1, int(cl.width * k2)), max(1, int(cl.height * k2))), Image.BILINEAR)
            im.alpha_composite(cr, (int((W - cr.width) / 2), int(CY1 - 340 - cr.height / 2 + off)))
    if os.path.exists(LOGO_PATH):  # 도감 박사(마스코트)가 카드 아래에서 등장
        mp = ease_back((ls - 0.6) / 0.4)
        if mp > 0:
            ms = 230; m = Image.open(LOGO_PATH).convert('RGBA').resize((ms, ms), Image.LANCZOS)
            mk = Image.new('L', (ms, ms), 0); ImageDraw.Draw(mk).ellipse([0, 0, ms, ms], fill=255); m.putalpha(mk)
            im.alpha_composite(m, (CX0 - 30, CY1 - 120 + int((1 - mp) * 300)))
    return im

f_sub = ImageFont.truetype(f'{FONT}/Pretendard-Bold.ttf', 54)
SUB_CACHE = {}
SUB_Y, SUB_Y_CARD = 1470, 1645  # 대본 자막 세로 위치(중앙)
def sub_layer(txt):
    if txt in SUB_CACHE: return SUB_CACHE[txt]
    dd = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    tw = dd.textlength(txt, font=f_sub); pw, ph = int(tw + 60), 88
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im)
    d2.rounded_rectangle([0, 0, pw - 1, ph - 1], 28, fill=(8, 10, 22, 185))
    d2.text((30, 13), txt, font=f_sub, fill=(255, 255, 255), stroke_width=3, stroke_fill=(8, 10, 22))
    SUB_CACHE[txt] = im
    return im

def draw_sub(im, s, t, y):
    cur = next((c for c in s.get('subs', []) if c[0] <= t < c[1]), None)
    if cur:
        L = sub_layer(cur[2]); a = min(1, (t - cur[0]) / 0.08)
        if a < 1: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(L, (int((W - L.width) / 2), int(y - L.height / 2)))

f_label = ImageFont.truetype(f'{FONT}/Pretendard-Bold.ttf', 30)
def label_layer(txt):
    dd = ImageDraw.Draw(Image.new('RGBA', (1, 1))); tw = dd.textlength(txt, font=f_label)
    im = Image.new('RGBA', (int(tw + 32), 50), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im)
    d2.rounded_rectangle([0, 0, im.width - 1, 49], 16, fill=(0, 0, 0, 150)); d2.text((16, 8), txt, font=f_label, fill=(230, 230, 230))
    return im

def compose(i, bg, s):
    t = i / FPS
    ls = t - s['start']; dur = s['bg_n'] / FPS
    z0, z1 = s.get('zoom', [1, 1.1]); z = z0 + (z1 - z0) * min(max(ls / max(dur, .1), 0), 1)
    if abs(z - 1) > 1e-3:
        cw, ch = W / z, H / z
        bg = bg.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    im = bg.convert('RGBA')
    hook = s is sc[0]
    if ls < 0.12 and not hook:  # flash on cut
        im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.35 * (1 - ls / 0.12))
    im.alpha_composite(STATIC_HOOK if (hook and S.get('clean_hook', True)) else STATIC)
    if s.get('card'):
        im = Image.alpha_composite(im, Image.new('RGBA', (W, H), (0, 0, 0, 110)))
        im = draw_card(im, S['card'], ls)
        draw_sub(im, s, t, SUB_Y_CARD)
        return im.convert('RGB')
    if s.get('label'):  # 예: '연출 이미지' (실제 사진이 아닌 소재 표시)
        lb = label_layer(s['label']); im.alpha_composite(lb, (W - 70 - lb.width, 336))
    if hook:  # 첫 장면: 0프레임부터 크게, 화면 가운데에 (스와이프 방지)
        cap = caption_layer(s, f_hook)
        sc_ = 1.0 + 0.035 * math.sin(t * 6)
        cy = 1250 if s.get('fit') else 1000
    else:
        cap = caption_layer(s)
        sc_ = 0.6 + 0.4 * ease_back(ls / 0.3)
        cy = 1220
    cr = cap.resize((max(1, int(cap.width * sc_)), max(1, int(cap.height * sc_))), Image.BILINEAR)
    im.alpha_composite(cr, (int((W - cr.width) / 2), int(cy - cr.height / 2)))
    draw_sub(im, s, t, SUB_Y)
    if hook and S.get('clean_hook', True):
        return im.convert('RGB')  # 첫 장면은 진행 막대도 생략
    d = ImageDraw.Draw(im)
    prog = min(t / TOTAL, 1)
    d.rounded_rectangle([70, 1700, W - 70, 1720], 10, fill=(255, 255, 255, 90))
    d.rounded_rectangle([70, 1700, int(70 + (W - 140) * prog) + 20, 1720], 10, fill=(255, 224, 61))
    im.alpha_composite(MASCOT, (int(40 + (W - 180) * prog), 1585 + int(7 * math.sin(t * 4))))
    return im.convert('RGB')

# ---------------- 4. audio mix ----------------
L = int(TOTAL * SR); mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
tt = np.arange(L) / SR
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
bgm = np.zeros(L, np.float32)
for k in range(int(TOTAL / 4) + 1):
    a0, b0 = int(k * 4 * SR), min(L, int((k + 1) * 4 * SR))
    if a0 >= L: break
    seg = tt[a0:b0] - k * 4
    env = np.minimum(1, seg / .8) * np.minimum(1, (4 - seg) / .8)
    for f in chords[k % 4]:
        bgm[a0:b0] += env * (np.sin(2 * np.pi * f * tt[a0:b0]) + .5 * np.sin(2 * np.pi * f * 1.003 * tt[a0:b0])) / 6
    for j in range(8):
        s0, n = a0 + int(j * .5 * SR), int(.4 * SR)
        if s0 + n < L:
            bgm[s0:s0 + n] += .12 * np.sin(2 * np.pi * chords[k % 4][j % 3] * 2 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 7)
mix += bgm * 0.13
for s in sc:
    s0, n = int(s['start'] * SR), int(.25 * SR)
    if s0 + n < L:
        k = np.arange(n) / SR
        mix[s0:s0 + n] += .10 * np.random.default_rng(1).standard_normal(n) * np.exp(-k * 18) * np.sin(np.pi * np.minimum(k / .25, 1))
for s in sc:  # 도감 카드 등급 도장 '쾅'
    if s.get('card'):
        s0 = int((s['start'] + S['card'].get('stamp_at', 1.3)) * SR); n = int(.5 * SR)
        if s0 + n < L:
            k = np.arange(n) / SR
            mix[s0:s0 + n] += .5 * np.sin(2 * np.pi * (90 - 40 * k) * k) * np.exp(-k * 9) + .12 * np.random.default_rng(2).standard_normal(n) * np.exp(-k * 30)
f = int(SR); mix[-f:] *= np.linspace(1, 0, f)
mix = np.clip(mix / max(1, np.abs(mix).max() / .95), -1, 1)
with wave.open(f'{TMP}/mix.wav', 'wb') as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------------- 5. encode ----------------
out = os.path.join(OUT, f"{S['id']}.mp4")
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', f'{TMP}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
fi = 0
for si, s in enumerate(sc):
    nxt = sc[si + 1]['start'] if si + 1 < len(sc) else TOTAL
    with open(f'{TMP}/bg{si}.raw', 'rb') as fh:
        last = None
        while fi < min(N, int(round(nxt * FPS))):
            buf = fh.read(W * H * 3)
            if len(buf) == W * H * 3: last = Image.frombytes('RGB', (W, H), buf)
            enc.stdin.write(compose(fi, last, s).tobytes()); fi += 1
enc.stdin.close(); enc.wait()

# ---------------- 6. upload metadata ----------------
cred = {c['key']: c for c in json.load(open(os.path.join(CLIPS, 'credits.json'), encoding='utf-8'))}
used = sorted({s['clip'] for s in sc})
lines = [S['title'] + ' #shorts', '', *[s['text'] for s in sc], '', '#' + S['card']['name'].replace(' ', '') + ' #동물 #신기한사실 #동물상식 #shorts', '', '영상 출처 (Wikimedia Commons):']
for u in used:
    c = cred[u]; lines.append(f"- \"{c['file']}\" by {c['artist']}, {c['license']} - {c['page']}")
lines.append('음성: AI 내레이션 / 배경음악: 자체 제작')
open(os.path.join(OUT, f"{S['id']}_description.txt"), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
json.dump(sc, open(os.path.join(OUT, f"{S['id']}_timing.json"), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', out, round(TOTAL, 1), 's')
