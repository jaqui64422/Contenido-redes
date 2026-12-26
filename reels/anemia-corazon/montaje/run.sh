# overlays y video en 4 partes
rm -rf all; for k in 0 1 2 3; do node shot.js all all $k 4 1610 & done; wait
for k in 0 1 2 3; do python3 comp.py all $((k*1610/4)) $(((k+1)*1610/4)) p$k.mp4 2>e$k & done; wait
printf "file p0.mp4\nfile p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart reel.mp4; ffprobe -v error -show_entries format=duration,size:stream=nb_frames,duration -of compact reel.mp4; echo FIN
