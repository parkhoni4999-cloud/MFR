"""ElevenLabs 음성 만들기 (커넥터 없이 API 키로 직접). P&P 에서 ElevenLabs 커넥터 로그인이 안 될 때 쓴다.

키: 환경 변수 ELEVENLABS_API_KEY 또는 pipeline/.elevenlabs_key 파일 한 줄 (커밋 안 됨, 출력 금지)

사용법
  남은 크레딧 보기:   python pipeline/tts_elevenlabs.py --usage
  대본 미리 보기:     python pipeline/tts_elevenlabs.py episodes/011_아홀로틀/script.json
                     (실제로 만들지 않음. 감정 태그 붙인 글과 글자 수(=크레딧)만 보여 줌)
  실제로 만들기:      python pipeline/tts_elevenlabs.py episodes/011_아홀로틀/script.json --yes
                     → script.json 의 voice_file 경로(예: assets/voice/011.mp3)에 저장

감정 태그 규칙 (PNP_GUIDE 9-3): 훅 [amazed], 스킬 [excited]/[curious] 번갈아, 반전 "[whispering] 그런데 반전! [amazed] …", 카드 [cheerful].
장면에 "tag": "[curious]" 처럼 적으면 그 장면은 그 태그를 쓴다.
크레딧이 드는 호출은 --yes 를 줄 때 한 번만 한다. 실패해도 스스로 다시 시도하지 않는다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import argparse, json, os, sys, urllib.error, urllib.request

VOICE = 'm3gJBS8OofDJfycyA2Ip'  # Taehyung
MODEL = 'eleven_v4'
API = 'https://api.elevenlabs.io/v1'
HERE = os.path.dirname(os.path.abspath(__file__))


def key():
    k = os.environ.get('ELEVENLABS_API_KEY')
    p = os.path.join(HERE, '.elevenlabs_key')
    if not k and os.path.exists(p):
        k = open(p, encoding='utf-8').read().strip()
    if not k:
        sys.exit('ElevenLabs 키가 없어요: pipeline/.elevenlabs_key 파일에 키 한 줄을 넣어 주세요.')
    return k


def call(method, path, body=None, accept='application/json'):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        'xi-api-key': key(), 'Accept': accept, **({'Content-Type': 'application/json'} if data else {})})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        msg = e.read().decode('utf-8', 'replace')[:300]
        hint = {401: ' (키가 틀렸거나 권한 부족: 키 ID 가 아니라 sk_ 로 시작하는 비밀 키인지, User 읽기 권한이 있는지 확인)',
                402: ' (결제 필요: 무료 계정은 라이브러리 목소리를 API 로 못 씀 - PNP_GUIDE 18-1)',
                403: ' (권한 부족: 키 권한에 Text to Speech·User 읽기·Voices 읽기가 있는지 확인)'}.get(e.code, '')
        sys.exit(f'ElevenLabs 오류 HTTP {e.code}{hint}: {msg}')
    except urllib.error.URLError as e:
        sys.exit(f'ElevenLabs 에 연결하지 못했어요: {e.reason}')


def build_prompt(script):
    parts, skill = [], 0
    scenes = script['scenes']
    for i, s in enumerate(scenes):
        t = s['text'].strip()
        if s.get('tag'):
            parts.append(f"{s['tag']} {t}"); continue
        if i == 0:
            parts.append(f'[amazed] {t}')
        elif s.get('card'):
            parts.append(f'[cheerful] {t}')
        elif t.startswith('그런데 반전!'):
            parts.append(f"[whispering] 그런데 반전! [amazed] {t[len('그런데 반전!'):].strip()}")
        else:
            parts.append(f"{'[excited]' if skill % 2 == 0 else '[curious]'} {t}"); skill += 1
    return '\n\n'.join(parts)


ap = argparse.ArgumentParser()
ap.add_argument('script', nargs='?')
ap.add_argument('--yes', action='store_true', help='실제로 만든다 (크레딧 사용)')
ap.add_argument('--usage', action='store_true')
ap.add_argument('--model', default=MODEL)
ap.add_argument('--voice', default=VOICE, help='목소리 id (기본 Taehyung)')
ap.add_argument('--voices', action='store_true', help='이 키로 쓸 수 있는 목소리 목록')
a = ap.parse_args()

if a.voices:
    v = json.loads(call('GET', '/voices'))
    for x in v.get('voices', []):
        print(f"{x.get('voice_id')}  {x.get('name')}  [{x.get('category')}]  {(x.get('labels') or {}).get('language', '')}")
    sys.exit(0)
if a.usage:
    u = json.loads(call('GET', '/user/subscription'))
    used, limit = u.get('character_count', 0), u.get('character_limit', 0)
    print(f"요금제 {u.get('tier')} / 사용 {used:,} / 한도 {limit:,} / 남음 {limit - used:,}")
    sys.exit(0)
if not a.script:
    sys.exit('script.json 경로를 주세요. (또는 --usage)')

script = json.load(open(a.script, encoding='utf-8'))
prompt = build_prompt(script)
print(prompt); print(f'\n글자 수(대략 크레딧): {len(prompt)}')
vf = script.get('voice_file')
if not vf:
    sys.exit('script.json 에 voice_file 이 없어요.')
out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(a.script)), vf))
if not a.yes:
    print(f'\n(미리 보기만 했어요. 실제로 만들려면 --yes 를 붙이세요. 저장 위치: {out})'); sys.exit(0)
if os.path.exists(out):
    sys.exit(f'이미 파일이 있어요: {out} (다시 만들면 크레딧이 또 들어요. 정말이면 파일을 옮긴 뒤 다시 실행)')
audio = call('POST', f'/text-to-speech/{a.voice}?output_format=mp3_44100_128',
             {'text': prompt, 'model_id': a.model}, accept='audio/mpeg')
if audio[:3] != b'ID3' and audio[:1] != b'\xff':
    sys.exit('받은 내용이 mp3 가 아니에요.')
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'wb').write(audio)
print(f'저장: {out} ({len(audio):,} bytes)')
