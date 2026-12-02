"""vidIQ 영상 올리기 (vidiq_video_upload 의 localFile 단계를 curl 없이 파이썬으로).

vidiq_video_upload 를 localFile 로 부르면 sh 명령이 돌아오는데, 그 안의 curl 은 P&P 에서 막힌다.
그 명령 맨 끝에 있는 '저장소 주소'(https://storage.googleapis.com/... 로 시작, 따옴표 안)를 이 스크립트에 넘긴다.

사용법: python pipeline/vidiq_upload.py <mp4 경로> "<storage.googleapis.com 주소>"
끝나면 vidiq_video_upload 를 {"uploadId": ...} 로 다시 불러 status 가 ready 인지 확인한다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import os
import sys
import urllib.error
import urllib.request

if len(sys.argv) != 3:
    sys.exit('사용법: python pipeline/vidiq_upload.py <mp4 경로> "<storage.googleapis.com 주소>"')
path, url = sys.argv[1], sys.argv[2]
if not url.startswith('https://storage.googleapis.com/'):
    sys.exit('storage.googleapis.com 주소만 받아요.')
data = open(path, 'rb').read()
if data[4:8] not in (b'ftyp', b'moov', b'mdat', b'wide', b'free', b'skip'):
    sys.exit('mp4 파일이 아니에요.')

# 1) 이어 올리기 세션 시작 -> Location
# data=None: urllib 이 Content-Type 을 몰래 붙이면 서명 주소가 403 을 낸다
start = urllib.request.Request(url, method='POST', data=None, headers={
    'x-goog-resumable': 'start', 'x-upload-content-type': 'video/mp4',
    'x-upload-content-length': str(len(data)), 'Content-Length': '0'})
try:
    with urllib.request.urlopen(start, timeout=60) as r:
        session = r.headers.get('Location')
except urllib.error.HTTPError as e:
    sys.exit(f'시작 실패 HTTP {e.code}: 주소가 만료됐을 수 있어요(1시간). vidiq_video_upload 를 localFile 로 다시 불러 새 주소를 받으세요.')
if not session:
    sys.exit('저장소가 올리기 주소를 주지 않았어요.')

# 2) 파일 보내기
put = urllib.request.Request(session, method='PUT', data=data, headers={'Content-Length': str(len(data))})
try:
    with urllib.request.urlopen(put, timeout=600) as r:
        code = r.status
except urllib.error.HTTPError as e:
    sys.exit(f'올리기 실패 HTTP {e.code}. 같은 명령을 다시 실행하세요.')
if code not in (200, 201):
    sys.exit(f'올리기 응답이 이상해요: {code}')
print(f'vidIQ upload complete ({len(data) / 1e6:.1f} MB). 이제 vidiq_video_upload 를 uploadId 로 불러 ready 를 확인하세요.')
