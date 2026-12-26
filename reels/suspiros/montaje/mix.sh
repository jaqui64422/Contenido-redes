set -e
python3 au.py
ffmpeg -v error -y -i v.wav -i fx.wav -filter_complex "[0]loudnorm=I=-17:TP=-3:LRA=9,aresample=48000[v];[v][1]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000" -ac 2 mix.wav
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart reel.mp4
ffprobe -v error -count_packets -show_entries format=duration,size:stream=nb_read_packets,duration -of compact reel.mp4
