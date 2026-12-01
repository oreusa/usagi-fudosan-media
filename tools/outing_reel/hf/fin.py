"""12/1 owner「音楽どれも最初が切れてる」→ 表紙を切るのは映像と声だけ。曲は頭から流し直す。
使い方: python3 fin.py 組み立て済み.mp4 HFのフォルダ 出力.mp4 "大きい字" "小さい字" [切る秒=1.6]
映像：頭を切る→上に字を2秒→最後を1秒のばす（61秒以上）。音：声（index.html の v0..v9 を切る秒だけ前へ）＋いつもの曲を頭から。"""
import sys, subprocess, os, json, tempfile
src, hf, out, t1, t2 = sys.argv[1:6]; tr = float(sys.argv[6]) if len(sys.argv) > 6 else 1.6
here = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(here, '../../..'))
F = os.path.join(here, '../../reel-mv/mincho.ttf')
END = json.load(open(f'{hf}/times.json'))['END']; PAD = max(1.0, round(61.3 - (END - tr), 2)); L = round(END - tr + PAD, 2)
tmp = tempfile.mkdtemp()
subprocess.run(['python3', f'{here}/voiceonly.py', hf, str(END), f'{tmp}/voice.wav'], check=True)
subprocess.run(['python3', f'{R}/tools/brand/bgm_bed.py', str(L), f'{tmp}/bgm.wav'], check=True, cwd=tmp)
open(f'{tmp}/h1.txt', 'w').write(t1); open(f'{tmp}/h2.txt', 'w').write(t2)
a = "enable='lt(t,2.2)':alpha='if(lt(t,1.8),1,max(0,(2.2-t)/0.4))'"
fc = (f"[0:v]trim=start={tr},setpts=PTS-STARTPTS,"
      f"drawtext=fontfile={F}:textfile={tmp}/h1.txt:fontsize=76:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=3:x=(w-text_w)/2:y=h*0.075:{a},"
      f"drawtext=fontfile={F}:textfile={tmp}/h2.txt:fontsize=40:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=2:x=(w-text_w)/2:y=h*0.075+104:{a},"
      f"tpad=stop_mode=clone:stop_duration={PAD},format=yuv420p[v];"
      f"[1:a]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={L-1.6}:d=1.6,volume=0.62[bg];"
      f"[2:a]aresample=48000,atrim=start={tr},asetpts=PTS-STARTPTS,apad[vo];"
      f"[bg][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{tmp}/bgm.wav', '-i', f'{tmp}/voice.wav', '-filter_complex', fc,
                '-map', '[v]', '-map', '[a]', '-t', str(L), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
print('fin ok', out, L)
