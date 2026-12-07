cd /workspace/athlete-rank/raw/nba
for y in $(seq 1950 2025); do for t in per_game advanced; do f=NBA_${y}_$t.html; [ -s $f ] || { curl -sL -A "Mozilla/5.0" -o $f https://www.basketball-reference.com/leagues/NBA_${y}_$t.html; sleep 3.5; }; done; done
echo done
