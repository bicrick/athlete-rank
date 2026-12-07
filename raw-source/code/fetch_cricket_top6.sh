cd /workspace/athlete-rank/raw/cricket
B="https://stats.espncricinfo.com/ci/engine/stats/index.html?batting_positionmax1=6;batting_positionmin1=1;batting_positionval1=batting_position;class=1;filter=advanced;orderby=batting_average;template=results;type=batting;size=200"
if [ "$1" = career ]; then for p in 2 3 4 5 6 7; do curl -sL -A "Mozilla/5.0" -o top6_career_p$p.html "$B;qualmin1=20;qualval1=innings;page=$p"; sleep 2; done; fi
if [ "$1" = fwd ]; then YS=$(seq 1877 1950); fi
if [ "$1" = rev ]; then YS=$(seq 2026 -1 1951); fi
for y in $YS; do f=top6_year_$y.html; [ -s $f ] || { curl -sL -A "Mozilla/5.0" -o $f "$B;qualmin1=6;qualval1=innings;spanmin1=01+Jan+$y;spanmax1=31+Dec+$y;spanval1=span"; sleep 2; }; done
echo done $1
