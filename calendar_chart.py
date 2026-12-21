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
def render(accent, muted):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="260" height="24" viewBox="0 0 260 24">
<g fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round">
<path d="M21 12h5m8 0h5"/><circle cx="30" cy="12" r="4"/>
</g>
<text x="49" y="17" font-family="Segoe UI,Arial,sans-serif" font-size="14" fill="{muted}"><tspan fill="{accent}" font-weight="600">{count:,}</tspan> commits · last 12 months</text>
</svg>"""

def publish(theme, accent, muted):
    payload = base64.b64encode(render(accent, muted).encode()).decode()
    path=f"repos/ray-math/ray-math/contents/commit-stat-{theme}.svg"
    try:
        old=api(path+"?ref=activity")
    except urllib.error.HTTPError as e:
        if e.code!=404:raise
        old={}
    if "".join(old.get("content","").split())!=payload:
        fields={"branch":"activity","message":"Refresh commit count","content":payload}
        if old:fields["sha"]=old["sha"]
        api(path,fields)

publish("light", "#004A85", "#59636e")
publish("dark", "#98cafa", "#adb7c3")
