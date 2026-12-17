# build.sh r v : s0k → fx → p0k → hook → outro → mix → AI note → r-v.mp4 (delivery)
set -e; r=$1; v=$2; cd /tmp/h19; R=/home/user/usagi-fudosan-media
rm -f $r/p/f*.mp4
if [ $r = km ]; then bash fx.sh km 01 drone 0 1.25 170 -40 1.0; bash fx.sh km 06 hanabi 0 0.75 160 -420 0.9; else bash fx.sh od 01 hanabi 0.5 0.8 0 -380 0.85; bash fx.sh od 05 hanabi 1.0 0.7 120 -500 0.85; bash fx.sh od 06 hanabi 0 0.7 0 -540 0.85; fi
for k in 02 03 04 05 06 07 08; do s=$r/p/s$k.mp4; [ -f $r/p/f$k.mp4 ] && s=$r/p/f$k.mp4; cp $s $r/p/p$k.mp4; done
s=$r/p/s01.mp4; [ -f $r/p/f01.mp4 ] && s=$r/p/f01.mp4
d=$(python3 -c "import json;print(json.load(open('$r/spec.json'))['segs'][0]['d'])")
ffmpeg -v error -y -i $s -loop 1 -i $r/hook.png -filter_complex "[1:v]format=rgba,fade=t=out:st=$(python3 -c "print(round($d-0.35,2))"):d=0.3:alpha=1[h];[0:v][h]overlay=0:0:shortest=1" -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p $r/p/p01.mp4
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $r/p/p08.mp4)
ffmpeg -v error -y -ss $(python3 -c "print($L-0.1)") -i $r/p/p08.mp4 -frames:v 1 $r/sc-last.png
cd $R; python3 tools/muse_reel/intro.py /tmp/h19/$r/end.json /tmp/h19/$r/end-fwd.mp4 >/dev/null; bash /tmp/h19/$r/outro.sh
python3 tools/muse_reel/mixv.py /tmp/h19/$r /tmp/h19/$r/$r-mix.mp4 >/dev/null
ffmpeg -v error -y -i /tmp/h19/$r/$r-mix.mp4 -i /tmp/h19/ai.png -filter_complex "[0:v][1:v]overlay=0:0" -c:v libx264 -crf 22 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart /tmp/h19/$r/$r-$v.mp4
echo built $r-$v
