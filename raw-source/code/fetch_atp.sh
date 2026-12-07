cd /workspace/athlete-rank/raw/atp
for y in $(seq 1968 2024); do [ -s atp_matches_$y.csv ] || curl -sLO https://raw.githubusercontent.com/lukdmine/tennis_atp/master/atp_matches_$y.csv; done
curl -sLO https://raw.githubusercontent.com/lukdmine/tennis_atp/master/atp_players.csv
echo done
