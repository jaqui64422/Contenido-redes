python3 au.py; ffmpeg -v error -y -i v.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120" vc.wav
G=$(ffmpeg -hide_banner -i vc.wav -af ebur128 -f null - 2>&1 | awk '/^ +I:/{v=$2}END{print -14.5-v}'); echo gain $G
ffmpeg -v error -y -i vc.wav -i fx.wav -filter_complex "[0]volume=${G}dB[v];[v][1]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0:latency=1" -ar 48000 -c:a pcm_s16le mix.wav
ffmpeg -v error -y -i mix.wav -ar 16000 fin.wav
