N=$(python3 -c "import plan;print(plan.N)")
rm -rf ov; for k in 0 1 2 3; do node shot.js ov all $k 4 $N & done; wait
for k in 0 1 2 3; do python3 comp.py ov $((k*N/4)) $(((k+1)*N/4)) p$k.mp4 2>e$k.log & done; wait
printf "file p%d.mp4\n" 0 1 2 3 > l.txt
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset fast -crf 20 -maxrate 10M -bufsize 20M -c:a aac -b:a 192k -movflags +faststart reel2.mp4
echo FIN > done.flag
