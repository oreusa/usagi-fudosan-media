# mk.sh 番号 寄り方(in/out) 横位置(0-1) → t/m番号.mp4（A→B→Cを補間して3.2秒・ゆっくり寄る）
D=/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad/f4; s=$1; dir=$2; X=${3:-0.5}
if [ "$dir" = in ]; then Z="1+0.07*on/96"; else Z="1.07-0.07*on/96"; fi
ffmpeg -v error -y -framerate 0.6667 -pattern_type glob -i "$D/${s}?.png" -vf "tpad=stop_mode=clone:stop_duration=1.6,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,trim=duration=3.2,crop=864:1536:(1024-864)*$X:0,scale=2160:3840:flags=lanczos,zoompan=z='$Z':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1080x1920:fps=30,setsar=1,format=yuv420p" -c:v libx264 -crf 15 -preset medium -r 30 $D/t/m$s.mp4
