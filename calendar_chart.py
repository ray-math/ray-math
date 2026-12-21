"""Render only aggregate activity visible to this public repo's GitHub Actions token."""
import base64, calendar, datetime, json, os, urllib.request, urllib.error

def api(path, data=None):
    req = urllib.request.Request("https://api.github.com/" + path,
        headers={"Authorization":"Bearer " + os.environ["GH_TOKEN"], "User-Agent":"ray-math-calendar"},
        data=json.dumps(data).encode() if data else None,
        method="PUT" if data and path!="graphql" else None)
    with urllib.request.urlopen(req,timeout=30) as r:
        return json.load(r)

query = """query {user(login:"ray-math"){contributionsCollection{
 totalCommitContributions contributionCalendar {totalContributions
 weeks{contributionDays{date weekday contributionLevel contributionCount}}}}}}"""
data = api("graphql",{"query":query})["data"]["user"]["contributionsCollection"]
cal = data["contributionCalendar"]
weeks = cal["weeks"]
assert 51 <= len(weeks) <= 54
colors = dict(zip(["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"],
                  ["#252941","#534795","#955eda","#48c8d2","#a0f9db"]))
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 230" font-family="Segoe UI,Arial,sans-serif">',
         '<rect width="960" height="230" rx="18" fill="#121529"/>']
def text(x,y,s,size,c="#eaeaff",bold=400):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{bold}">{s}</text>')
text(30,41,f'{data["totalCommitContributions"]:,} commits',25,"#a0f9db",700)
text(257,40,f'{cal["totalContributions"]:,} contributions',20)
text(645,39,'Less',14,"#b4bbd2")
text(793,39,'More',14,"#b4bbd2")
for i,col in enumerate(colors.values()):
    parts.append(f'<rect x="{687+i*20}" y="27" width="14" height="14" rx="4" fill="{col}"/>')
pitch=899/len(weeks)
for i,w in enumerate(weeks):
    x=31+i*pitch
    for d in w["contributionDays"]:
        date=datetime.date.fromisoformat(d["date"])
        day=int(d["weekday"])
        if day==0 and date.day<=7 and i<len(weeks)-2:
            text(round(x),78,calendar.month_abbr[date.month],15,"#b4bbd2")
        color=colors[d["contributionLevel"]]
        parts.append(f'<rect x="{x:.1f}" y="{92+day*16}" width="13" height="13" rx="4" fill="{color}"><title>{date} · {int(d["contributionCount"])}</title></rect>')
parts.append("</svg>")
payload=base64.b64encode("".join(parts).encode()).decode()
print(data["totalCommitContributions"],cal["totalContributions"],len(weeks))
path="repos/ray-math/ray-math/contents/activity.svg"
try:
    old=api(path+"?ref=activity")
except urllib.error.HTTPError as e:
    if e.code!=404:raise
    old={}
if "".join(old.get("content","").split())!=payload:
    fields={"branch":"activity","message":"Refresh public calendar","content":payload}
    if old:fields["sha"]=old["sha"]
    api(path,fields)
