import subprocess
from plan import SEG,FREEZE
f='';n=len(SEG)
inp=[]
for i,(c,a,b) in enumerate(SEG):
    inp+=['-i',f'../src/c{c}.mp4']
    f+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"+(f",tpad=stop={FREEZE}:stop_mode=clone" if i==n-1 else '')+f"[v{i}];"
f+=''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}[v]'
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',f,'-map','[v]','-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-pix_fmt','yuv420p','base.mp4'],check=True)
