# Uso: NODE_PATH=$(npm root -g) bash run.sh
set -e
N=$(python3 -c "import plan;print(plan.N)")
rm -rf all; for k in 0 1 2 3; do node shot.js all all $k 4 $N & done; wait
for k in 0 1 2 3; do python3 comp.py all $((k*N/4)) $(((k+1)*N/4)) p$k.mp4 2>e$k & done; wait
printf "file p%d.mp4\n" 0 1 2 3 > l.txt
bash mix.sh
echo FIN
