"""완성 영상 점검용 미리보기: 장면 경계 근처 프레임을 모아 한 장(contact sheet)으로 만든다.
P&P 는 ffmpeg 를 직접 실행하는 명령을 허락하지 않아서 파이썬에서 대신 부른다.

사용법: python pipeline/frames.py output/<id>.mp4 [초1 초2 ...]
초를 안 주면 output/<id>_timing.json 의 장면 시작마다 +0.4초 지점과 마지막 0.5초 전을 쓴다.
결과: output/<id>_check.png  (Read 로 직접 열어 본다)
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _win  # noqa: E402,F401  Windows 한글 출력·인증서
import glob, json, os, subprocess, sys, tempfile
from PIL import Image

mp4 = sys.argv[1]
base = os.path.splitext(mp4)[0]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4],
                           capture_output=True, text=True, check=True).stdout.strip())
if len(sys.argv) > 2:
    ts = [float(x) for x in sys.argv[2:]]
else:
    ts = []
    tj = base + '_timing.json'
    if os.path.exists(tj):
        t = json.load(open(tj, encoding='utf-8'))
        sc = t.get('scenes', t) if isinstance(t, dict) else t
        for s in sc if isinstance(sc, list) else []:
            if isinstance(s, dict) and 'start' in s: ts.append(float(s['start']) + 0.4)
    if not ts: ts = [dur * k / 8 for k in range(8)]
    ts.append(max(0.0, dur - 0.5))
ts = [min(max(0.0, x), max(0.0, dur - 0.05)) for x in ts][:12]
tmp = tempfile.mkdtemp()
ims = []
for i, x in enumerate(ts):
    f = os.path.join(tmp, f'{i:02d}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{x:.2f}', '-i', mp4, '-frames:v', '1', '-vf', 'scale=360:-1', f], check=True)
    ims.append(Image.open(f).convert('RGB'))
w, h = ims[0].size; cols = 4; rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
out = base + '_check.png'; sheet.save(out)
print('시점(초):', ', '.join(f'{x:.1f}' for x in ts)); print('미리보기:', out)
