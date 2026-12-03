# mix13.sh <dir> <voice> <out>
K=$1; V=$2; OUT=$3
cd "$(git rev-parse --show-toplevel)"
python3 - "$V" > $K/starts.txt <<'PY'
import sys,wave
V=sys.argv[1]
import os; T=float(os.environ.get("STEP","5.1")); want=[4.6]+[7.2+T*k+0.4 for k in range(1,12)]+[7.2+T*12+1.0]
st=[];end=0
for i,w in enumerate(want):
    f=wave.open(f'{V}/20-{i:02d}.wav'); d=f.getnframes()/f.getframerate()
    s=max(w,end+0.25); st.append(round(s,2)); end=s+d
    sys.stderr.write(f'{i} {s:.2f}-{end:.2f} want {w:.2f}\n')
print(' '.join(map(str,st)))
PY
python3 tools/muse_reel/build6.py $K/spec.json $K/v.mp4 | tail -1
D=($(cat $K/starts.txt)); IN=""; FC=""; L=""
for i in $(seq 0 12); do ms=$(python3 -c "print(int(${D[$i]}*1000))"); n=$(printf %02d $i); IN="$IN -i $V/20-$n.wav"; FC="$FC[$((i+1)):a]aresample=48000,adelay=$ms|$ms,apad[v$i];"; L="$L[v$i]"; done
ffmpeg -v error -y -i $K/v.mp4 $IN -filter_complex "${FC}${L}amix=inputs=13:normalize=0:duration=first[vo];[0:a]volume=0.28[b];[b][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map 0:v -map "[a]" -c:v libx264 -crf ${CRF:-20} -preset slow -maxrate ${MAXR:-12M} -bufsize 24M -c:a aac -b:a 256k -movflags +faststart $OUT
ls -la $OUT
