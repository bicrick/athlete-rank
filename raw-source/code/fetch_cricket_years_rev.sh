cd /workspace/athlete-rank/raw/cricket
for y in $(seq 2025 -1 1877); do f=year_$y.html; [ -s $f ] || { curl -sL -A "Mozilla/5.0" -o $f "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=1;filter=advanced;orderby=batting_average;qualmin1=6;qualval1=innings;size=200;spanmin1=01+Jan+$y;spanmax1=31+Dec+$y;spanval1=span;template=results;type=batting"; sleep 2; }; done; echo done
