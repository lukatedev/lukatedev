import os, json, urllib.request, datetime, pathlib
token = os.environ["GH_TOKEN"]
query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query,"variables":{"login":"lukatedev"}}).encode(), headers={"Authorization":"Bearer "+token,"Content-Type":"application/json","User-Agent":"profile-stats"})
with urllib.request.urlopen(req) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError("GitHub contribution query failed")
calendar=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days=[d for w in calendar["weeks"] for d in w["contributionDays"]]
active=sum(d["contributionCount"]>0 for d in days)
longest=streak=0
for d in days:
    streak=streak+1 if d["contributionCount"] else 0
    longest=max(streak,longest)
colors=["#26343d","#47616a","#66868d","#8eacbb","#b4c2df"]
cells=[]
for x,w in enumerate(calendar["weeks"]):
    for d in w["contributionDays"]:
        n=d["contributionCount"]
        y=(datetime.date.fromisoformat(d["date"]).weekday()+1)%7
        c=colors[0 if n==0 else 1 if n<3 else 2 if n<7 else 3 if n<15 else 4]
        cells.append(f'<rect x="{26+x*17}" y="{112+y*17}" width="13" height="13" rx="3" fill="{c}"><title>{d["date"]}: {n} contributions</title></rect>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="260" viewBox="0 0 960 260"><rect x="1" y="1" width="958" height="258" rx="8" fill="#17252e" stroke="#54646f"/><g font-family="Arial,sans-serif" fill="#dbe1f2"><text x="26" y="32" font-size="14" fill="#a9bac9">CONTRIBUTIONS / LAST 12 MONTHS</text><text x="26" y="77" font-size="36" font-weight="bold">{calendar["totalContributions"]:,}</text><text x="350" y="77" font-size="30">{active}</text><text x="660" y="77" font-size="30">{longest}</text><g font-size="13" fill="#a9bac9"><text x="26" y="96">Total contributions</text><text x="350" y="96">Active days</text><text x="660" y="96">Longest streak · days</text><text x="26" y="249">GitHub contribution calendar · Public and visible private activity</text></g></g>{"".join(cells)}</svg>'''
pathlib.Path("assets/contributions.svg").write_text(svg,encoding="utf-8")
p=pathlib.Path("README.md")
s=p.read_text()
a,b="<!-- stats:start -->","<!-- stats:end -->"
p.write_text(s.split(a)[0]+a+'\n<img src="assets/contributions.svg" width="100%" alt="GitHub contribution summary and calendar" />\n'+b+s.split(b)[1],encoding="utf-8")
