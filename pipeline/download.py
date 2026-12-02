"""주소의 파일을 받아 저장한다 (curl 대신. P&P 는 curl 을 막는다).

사용법: python pipeline/download.py "<주소>" <저장 경로>
예: ElevenLabs 음성 content_url -> assets/voice/011.mp3
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import sys
import urllib.request

if len(sys.argv) != 3:
    sys.exit('사용법: python pipeline/download.py "<주소>" <저장 경로>')
url, dst = sys.argv[1], sys.argv[2]
if not url.startswith('https://'):
    sys.exit('https 주소만 받아요.')
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (shorts-pipeline)'})
with urllib.request.urlopen(req, timeout=120) as r:
    data = r.read()
open(dst, 'wb').write(data)
print(f'저장: {dst} ({len(data):,} bytes)')
