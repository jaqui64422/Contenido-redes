import subprocess
from plan import *
c=['ffmpeg','-v','error','-y'];f=''
for i,(k,a,b) in enumerate(SEG):
    c+=['-i',SRC[k]];f+=f'[{i}:v]fps=30,trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos:out_range=tv,format=yuv420p,setsar=1[v{i}];'
f+=''.join(f'[v{i}]' for i in range(len(SEG)))+f'concat=n={len(SEG)}[v]'
subprocess.run(c+['-filter_complex',f,'-map','[v]','-c:v','libx264','-crf','12','-preset','veryfast','-g','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30','base.mp4'],check=True)
