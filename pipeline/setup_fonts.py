"""영상 틀 글꼴 설치 (curl 없이 파이썬으로. P&P 는 curl 을 막아서 setup.sh 의 글꼴 단계가 실패한다).

사용법: python pipeline/setup_fonts.py
- Pretendard 1.3.9 (Black / ExtraBold / Bold) -> pipeline/fonts/
- NotoColorEmoji.ttf (진행 막대 마스코트 이모지) -> pipeline/fonts/
이미 있고 지문(sha256)이 맞으면 건너뛴다. 지문이 다르면 원본으로 바꾼다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401
import hashlib, io, os, sys, tarfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
PRETENDARD = {  # 기존 영상(No.001~011)을 만든 글꼴의 지문
    'Pretendard-Black.ttf': '0a7c1fd65a599f9d25de860cc832ea9ac40c207775e33eb4344a4647392a2b5d',
    'Pretendard-ExtraBold.ttf': 'eedbd2877218242323bdff816684f7f5c325e54ae820d5b78eec9a5e5c7edef6',
    'Pretendard-Bold.ttf': 'c16b88c670d23e83fa1170c954cbc4822d3b8dad3c3cde15d798a94b43d97985',
}
TGZ = 'https://registry.npmjs.org/pretendard/-/pretendard-1.3.9.tgz'
EMOJI = 'https://github.com/googlefonts/noto-emoji/raw/main/fonts/NotoColorEmoji.ttf'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else ''


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'shorts-pipeline'}), timeout=300) as r:
        return r.read()


os.makedirs(FONTS, exist_ok=True)
need = [n for n, h in PRETENDARD.items() if sha(os.path.join(FONTS, n)) != h]
if need:
    print('Pretendard 받는 중...', ', '.join(need))
    tf = tarfile.open(fileobj=io.BytesIO(get(TGZ)), mode='r:gz')
    for n in need:
        data = tf.extractfile(f'package/dist/public/static/alternative/{n}').read()
        if hashlib.sha256(data).hexdigest() != PRETENDARD[n]:
            sys.exit(f'{n} 지문이 기존과 달라요. 멈춥니다.')
        open(os.path.join(FONTS, n), 'wb').write(data)
ep = os.path.join(FONTS, 'NotoColorEmoji.ttf')
if os.path.getsize(ep) < 1_000_000 if os.path.exists(ep) else True:
    print('NotoColorEmoji 받는 중...')
    try:
        data = get(EMOJI)
        if len(data) < 1_000_000:
            raise ValueError('파일이 너무 작음')
        open(ep, 'wb').write(data)
    except Exception as e:
        print(f'이모지 글꼴을 받지 못했어요({e}). 진행 막대 마스코트가 네모로 나오면 대표님께 보고하세요.')
for n, h in PRETENDARD.items():
    print('OK' if sha(os.path.join(FONTS, n)) == h else '틀림', n)
print('OK' if os.path.exists(ep) else '없음', 'NotoColorEmoji.ttf')
