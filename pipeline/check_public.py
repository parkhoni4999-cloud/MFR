"""예약한 편이 공개됐는지 확인하고 episodes_log.json 을 고친다.

사용법: python pipeline/check_public.py
- 오늘(한국 시간)까지 날짜인 scheduled 편을 유튜브 oEmbed 로 확인: 200 = 공개 -> uploaded 로 바꿈
- 403/401 = 아직 비공개, 404 = 삭제됨
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import datetime, json, os, urllib.error, urllib.parse, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LOG = os.path.join(ROOT, 'episodes_log.json')
today = (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))).date().isoformat()
d = json.load(open(LOG, encoding='utf-8'))
changed = False
for e in d:
    if e.get('status') != 'scheduled' or not e.get('youtube_url') or e.get('date', '9999') > today:
        continue
    q = urllib.parse.urlencode({'url': e['youtube_url'], 'format': 'json'})
    try:
        with urllib.request.urlopen(f'https://www.youtube.com/oembed?{q}', timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as err:
        code = err.code
    state = {200: '공개됨', 401: '비공개', 403: '비공개', 404: '삭제됨'}.get(code, f'알 수 없음({code})')
    print(f"No.{e['no']:03d} {e['animal']} {e['date']}: {state} - {e['youtube_url']}")
    if code == 200:
        e['status'] = 'uploaded'; changed = True
if changed:
    json.dump(d, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('episodes_log.json 갱신')
