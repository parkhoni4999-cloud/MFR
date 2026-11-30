"""내레이션 앞부분 발음 확인 (예: 까마귀가 가마귀로 들리지 않는지).

사용법: python pipeline/check_voice.py assets/voice/NNN.mp3 [초, 기본 3.5]
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]; sec = sys.argv[2] if len(sys.argv) > 2 else '3.5'
tmp = tempfile.mkdtemp()
wav, js = os.path.join(tmp, 'h.wav'), os.path.join(tmp, 'h.json')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-t', sec, '-ac', '1', '-ar', '16000', wav], check=True)
json.dump([{'start': 0, 'end': float(sec), 'text': f'(앞 {sec}초)'}], open(js, 'w', encoding='utf-8'), ensure_ascii=False)
subprocess.run([sys.executable, os.path.join(HERE, 'asr.py'), wav, js], check=True)
