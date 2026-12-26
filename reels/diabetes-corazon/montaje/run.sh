# overlays, video en 4 partes y mezcla. Uso: bash run.sh
set -e
N=$(python3 -c "import plan;print(plan.N)")
rm -rf all; for k in 0 1 2 3; do node shot.js all all $k 4 $N & done; wait
for k in 0 1 2 3; do python3 comp.py all $((k*N/4)) $(((k+1)*N/4)) p$k.mp4 2>e$k & done; wait
printf "file p%d.mp4\n" 0 1 2 3 > l.txt
python3 au.py
ffmpeg -v error -y -i v.wav -i fx.wav -filter_complex "[0]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,equalizer=f=3000:t=q:w=1:g=1.5[v];[v][1]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000" -ac 2 mix.wav
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart reel.mp4
ffprobe -v error -count_packets -show_entries format=duration,size:stream=nb_read_packets,duration -of compact reel.mp4; echo FIN
