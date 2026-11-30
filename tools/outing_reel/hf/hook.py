"""12/1 owner「面白くない」→ 本の形のまま、最初の1.5秒を一番強い動く景色に（表紙が開く前に見せ場を先に見せる）。
使い方: python3 hook.py 入力.mp4 出力.mp4 "大きい字" "小さい字" [見せ場の始まり秒=2.6]
入力の動画の見せ場（場面1）を 0〜1.5秒にかぶせ、1.15秒から 0.35秒で本の表紙へ溶かす。音はそのまま。"""
import sys, subprocess, os
src, out, t1, t2 = sys.argv[1:5]; s0 = float(sys.argv[5]) if len(sys.argv) > 5 else 2.6
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../reel-mv/mincho.ttf')
d = os.path.dirname(os.path.abspath(out)); open(f'{d}/.h1.txt', 'w').write(t1); open(f'{d}/.h2.txt', 'w').write(t2)
fc = (f"[0:v]trim={s0}:{s0+1.5},setpts=PTS-STARTPTS,"
      f"drawtext=fontfile={F}:textfile={d}/.h1.txt:fontsize=76:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=3:x=(w-text_w)/2:y=h*0.075,"
      f"drawtext=fontfile={F}:textfile={d}/.h2.txt:fontsize=40:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=2:x=(w-text_w)/2:y=h*0.075+104,"
      f"format=yuva420p,fade=t=out:st=1.15:d=0.35:alpha=1[h];[0:v][h]overlay=eof_action=pass:format=auto,format=yuv420p[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
print('hook ok', out)
