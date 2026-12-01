"""12/1 owner「改善点ないか全部確認」→ 表紙が2回出ていた（見せ場→表紙→同じ絵）。
表紙が開く所を切り、1秒目から場面0の動く景色＋上に字（場所・期間）を2秒だけ重ねる。
使い方: python3 hook2.py 入力.mp4 出力.mp4 "大きい字" "小さい字" [切る秒=2.0]
最後の1枚を1秒のばす（TikTok の収益は61秒以上）。"""
import sys, subprocess, os
src, out, t1, t2 = sys.argv[1:5]; tr = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../reel-mv/mincho.ttf')
d = os.path.dirname(os.path.abspath(out)); b = os.path.basename(out); h1 = f'{d}/.{b}.h1.txt'; h2 = f'{d}/.{b}.h2.txt'; open(h1, 'w').write(t1); open(h2, 'w').write(t2)
a = "enable='lt(t,2.2)':alpha='if(lt(t,1.8),1,max(0,(2.2-t)/0.4))'"
fc = (f"[0:v]trim=start={tr},setpts=PTS-STARTPTS,"
      f"drawtext=fontfile={F}:textfile={h1}:fontsize=76:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=3:x=(w-text_w)/2:y=h*0.075:{a},"
      f"drawtext=fontfile={F}:textfile={h2}:fontsize=40:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=2:x=(w-text_w)/2:y=h*0.075+104:{a},tpad=stop_mode=clone:stop_duration=1.0,format=yuv420p[v];"
      f"[0:a]atrim=start={tr},asetpts=PTS-STARTPTS,afade=t=in:d=0.12,apad=pad_dur=1.0[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('hook2 ok', out)
