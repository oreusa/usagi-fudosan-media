# proc2.sh src out : 24fps→30fps を動きで補間（なめらか）・ゆっくり
ffmpeg -v error -y -i "$1" -an -vf "setpts=PTS/0.85,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.12:saturation=1.15,unsharp=5:5:0.6" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p "$2"
