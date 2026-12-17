# fx.sh r k clip start scale dx dy op : screen-blend a black-bg fx clip onto s0k → f0k
r=$1; k=$2; c=$3; st=$4; sc=$5; dx=$6; dy=$7; op=$8
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/h19/$r/p/s$k.mp4)
ffmpeg -v error -y -i /tmp/h19/$r/p/s$k.mp4 -ss $st -i /tmp/h19/fx/$c.mp4 -filter_complex "[1:v]setpts=PTS-STARTPTS,scale=iw*$sc:ih*$sc,pad=w=max(iw\,1080)+2400:h=max(ih\,1920)+2400:x=1200+$dx-(iw-1080)/2:y=1200+$dy-(ih-1920)/2:color=black,crop=1080:1920:1200:1200,tpad=stop_mode=clone:stop_duration=10,format=gbrp[f];[0:v]format=gbrp[b];[b][f]blend=all_mode=screen:all_opacity=$op,format=yuv420p" -t $d -c:v libx264 -crf 12 -preset fast /tmp/h19/$r/p/f$k.mp4
