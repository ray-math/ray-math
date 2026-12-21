"""Render only aggregate activity visible to this public repo's GitHub Actions token."""
import base64, json, os, urllib.request, urllib.error

def api(path, data=None):
    req = urllib.request.Request("https://api.github.com/" + path,
        headers={"Authorization":"Bearer " + os.environ["GH_TOKEN"], "User-Agent":"ray-math-calendar"},
        data=json.dumps(data).encode() if data else None,
        method="PUT" if data and path!="graphql" else None)
    with urllib.request.urlopen(req,timeout=30) as r:
        return json.load(r)

query = """query {user(login:"ray-math"){contributionsCollection{totalCommitContributions}}}"""
data = api("graphql",{"query":query})["data"]["user"]["contributionsCollection"]
count = int(data["totalCommitContributions"])
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="248" height="32" viewBox="0 0 248 32">
<rect width="248" height="32" rx="16" fill="#1b2035"/>
<path d="M13 16h22" stroke="#83ecd5" stroke-width="2"/>
<circle cx="24" cy="16" r="5" fill="#1b2035" stroke="#83ecd5" stroke-width="2"/>
<text x="44" y="21" font-family="Segoe UI,Arial,sans-serif" font-size="14" fill="#e1e5fa"><tspan fill="#83ecd5" font-weight="700">{count:,} commits</tspan> · last 12 months</text>
</svg>"""
payload = base64.b64encode(svg.encode()).decode()
print(count)
path="repos/ray-math/ray-math/contents/commits.svg"
try:
    old=api(path+"?ref=activity")
except urllib.error.HTTPError as e:
    if e.code!=404:raise
    old={}
if "".join(old.get("content","").split())!=payload:
    fields={"branch":"activity","message":"Refresh commit count","content":payload}
    if old:fields["sha"]=old["sha"]
    api(path,fields)
