import json, subprocess, sys
vid, src, popsf, pad, out = sys.argv[1:6]
pre = (sys.argv[6] + ',') if len(sys.argv) > 6 else ''
pops = json.load(open(popsf))
ins = ['-i', src] + sum([['-i', 'habla/pop.wav'] for _ in pops], [])
fc = ''.join(f'[{k+2}:a]adelay={int(p*1000)}|{int(p*1000)}[p{k}];' for k, p in enumerate(pops))
fc += f'[1:a]{pre}aformat=channel_layouts=stereo:sample_rates=44100,apad=pad_dur={pad}[v];[v]' + ''.join(f'[p{k}]' for k in range(len(pops))) + f'amix=inputs={len(pops)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]'
subprocess.run(['ffmpeg','-v','error','-y','-i',vid]+ins+['-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-shortest',out],check=True)
