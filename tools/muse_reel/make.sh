# make.sh <作業dir W> <Museの12本のdir> <声dir> <出来上がり.mp4>
# W に cover.png・in.json・end.json・spec.json（パスは W/ を W の実パスに置き換え済み）を置いてから回す。
# 1カット目＝p01、最後＝p11（LAST=12 で p12） のつなぎ目 zoompan は場面ごとに z/x/y を合わせ直す（見比べてから）。
set -e; W=$1; SRC=$2; V=$3; OUT=$4; LAST=${LAST:-11}; D="$(git rev-parse --show-toplevel)/tools/muse_reel"
cd "$(git rev-parse --show-toplevel)"; mkdir -p $W/p
ls $SRC/*.mp4 | xargs -P 4 -I{} sh -c 'n=$(basename {} .mp4 | grep -o "[0-9][0-9]$"); [ {} -ot '$W'/p/p$n.mp4 ] || bash '$D'/proc2.sh {} '$W'/p/p$n.mp4 && echo done $n'
F="(3*pow(min(on/150,1),2)-2*pow(min(on/150,1),3))"
G="(3*pow(min(max((on-27)/150,0),1),2)-2*pow(min(max((on-27)/150,0),1),3))"
ffmpeg -v error -y -i $W/p/p01.mp4 -vf "scale=2160:3840:flags=lanczos,zoompan=z='1.52-0.52*$F':x='384*(1-$F)':y='672*(1-$F)':d=1:s=1080x1920:fps=30" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p $W/p/z01.mp4
ffmpeg -v error -y -i $W/p/p01.mp4 -frames:v 1 $W/sc-first.png
ffmpeg -v error -y -sseof -0.05 -i $W/p/p$LAST.mp4 -frames:v 1 -update 1 $W/sc-last.png
ffmpeg -v error -y -i $W/p/p$LAST.mp4 -vf "scale=2160:3840:flags=lanczos,zoompan=z='1+0.37*$G':x='276*$G':y='576*$G':d=1:s=1080x1920:fps=30" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p $W/p/z$LAST.mp4
python3 $D/fitend.py $W $V
python3 $D/intro.py $W/in.json $W/intro.mp4 >/dev/null &
(python3 $D/intro.py $W/end.json $W/outro-f.mp4 >/dev/null && ffmpeg -v error -y -i $W/outro-f.mp4 -vf reverse -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p $W/outro.mp4) &
wait
bash $D/mix13.sh $W $V $OUT
