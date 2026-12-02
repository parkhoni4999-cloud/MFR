"""Windows 대응 (모든 파이프라인 스크립트가 맨 위에서 import 한다).
1) 한글 출력: 콘솔이 cp949 여도 UTF-8 로 출력 (UnicodeEncodeError 방지)
2) 인증서: Windows 파이썬의 오래된 인증서 목록 때문에 'certificate has expired' 가 나면,
   최신 인증서 묶음(certifi)으로 https 연결을 확인한다. (리눅스·클라우드는 건드리지 않음)
"""
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

if sys.platform == 'win32':
    try:
        import ssl, urllib.request, certifi
        _ctx = ssl.create_default_context(cafile=certifi.where())
        urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=_ctx)))
    except ImportError:
        pass
