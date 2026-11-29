import subprocess,sys
NS='ns/';OV='nf/ov/'
segs=[(0,0.3,1.1),(6,0.8,1.0),(4,0.8,1.0),(5,0.5,1.1),(2,1.0,2.2),(3,1.5,2.2),(4,3.5,2.2),(5,3.5,2.2),(6,4.0,2.4),(7,2.5,2.4),(0,4.5,2.6),(6,4.2,4.0)]
st=[0];[st.append(st[-1]+d) for _,_,d in segs];END=st[-1]
ovs=[('t0',0,st[4],False)]+[(f'l{i}',st[3+i],st[4+i],True) for i in range(1,8)]+[('end',st[11],END,True)]
args=['ffmpeg','-v','error','-y'];fc=[]
for i,(v,ss,d) in enumerate(segs):
    args+=['-ss',str(ss),'-t',str(d),'-i',f'{NS}daigo-v{v}.mp4']
    ex=',eq=brightness=-0.1' if i==len(segs)-1 else ''
    fc.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p{ex}[s{i}]')
fc.append(''.join(f'[s{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[base]')
n=len(segs);last='base'
for k,(nm,a,b,fi) in enumerate(ovs):
    d=b-a;j=n+k;args+=['-loop','1','-t',f'{d:.3f}','-i',OV+nm+'.png']
    f=f'[{j}:v]format=rgba'+(',fade=in:st=0:d=0.3:alpha=1' if fi else '')+(f',fade=out:st={d-0.25:.3f}:d=0.25:alpha=1' if nm!='end' else '')+f',setpts=PTS+{a:.3f}/TB[o{k}]'
    fc.append(f);fc.append(f'[{last}][o{k}]overlay=eof_action=pass:format=auto[m{k}]');last=f'm{k}'
fc.append(f'[{last}]noise=alls=4:allf=t,fade=out:st={END-0.5:.2f}:d=0.5,format=yuv420p[vo]')
subprocess.run(['python3','/home/user/usagi-fudosan-media/tools/brand/bgm_bed.py',str(END),'nf/bgm.wav'],check=True)
args+=['-i','nf/bgm.wav'];ai=n+len(ovs)
fc.append(f'[{ai}:a]atrim=0:{END:.2f},afade=in:d=0.3,afade=out:st={END-1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5[ao]')
args+=['-filter_complex',';'.join(fc),'-map','[vo]','-map','[ao]','-c:v','libx264','-crf','20','-maxrate','12M','-bufsize','24M','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]]
subprocess.run(args,check=True);print(END)
