import json,urllib.request,time,os
os.chdir('/workspace/athlete-rank/raw/nhl')
for y in range(1917,2025):
    sid=f"{y}{y+1}"; fn=f"skaters_{sid}.json"
    if os.path.exists(fn): continue
    rows=[];start=0
    while True:
        u=f"https://api.nhle.com/stats/rest/en/skater/summary?isAggregate=false&isGame=false&start={start}&limit=100&cayenneExp=seasonId={sid}%20and%20gameTypeId=2"
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})))
        rows+=d['data']; start+=100
        if start>=d['total']: break
    json.dump(rows,open(fn,'w')); print(sid,len(rows),flush=True)
