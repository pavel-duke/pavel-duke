from collections import Counter
import json
import os
import re
import time
import urllib.request
from urllib.error import HTTPError, URLError
from pathlib import Path
from html import escape
import xml.etree.ElementTree as ET

cfg = json.loads(Path("config/profile.json").read_text())
user = cfg["user"]
token = os.getenv("GITHUB_TOKEN")
bg, panel, border, muted, ink, white = cfg["colors"]
assert all(re.fullmatch("#[0-9a-fA-F]{6}", c) for c in cfg["colors"])


def request(path, query=None):
    headers = {"User-Agent": "profile-calendar"}
    if token and path.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + token
    data = json.dumps(query).encode() if query else None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(path, data, headers), timeout=15) as response:
                return response.read()
        except HTTPError as error:
            if error.code not in (403, 429, 500, 502, 503, 504) or attempt == 2:
                raise
            delay = int(error.headers.get("Retry-After", 5))
            if error.headers.get("X-RateLimit-Remaining") == "0" or delay > 30:
                raise
            time.sleep(delay)
        except URLError:
            if attempt == 2:
                raise
            time.sleep(3)


def calendar():
    if token:
        query = """query($login:String!){user(login:$login){contributionsCollection{
          contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"""
        result = json.loads(request("https://api.github.com/graphql",
                                    dict(query=query, variables=dict(login=user))))
        if result.get("errors"):
            raise RuntimeError("Calendar query failed")
        weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        return [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    page = request(f"https://github.com/users/{user}/contributions").decode()
    cells = re.findall(r'<td [^>]*data-date="([0-9-]+)"[^>]*id="([^"]+)"', page)
    counts = dict(re.findall(r'for="(contribution-day[^"]+)"[^>]*>(No|[0-9,]+) contribution', page))
    return [int(counts[key].replace(",", "")) if counts[key] != "No" else 0
            for date, key in sorted(cells)]


def label(x, y, value, size=22, color=ink):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'


def box(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def pixels(rows, x, y, scale):
    return "".join(box(x + m.start()*scale, y + j*scale, len(m[0])*scale,
                       scale, [bg, panel, border, muted, ink, white][int(m[0][0])])
                   for j, row in enumerate(rows.split()) for m in re.finditer(r"([0-5])\1*", row))


def save(name, height, body, title):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" font-family="monospace" font-weight="bold">
<title>{escape(title)}</title>
<style>@media(prefers-reduced-motion:no-preference){{
.blink{{animation:pulse 1.6s steps(2) infinite}}
.boot{{animation:pulse 8s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.32}}25%,85%{{opacity:1}}}}
.scan{{animation:sweep 18s linear infinite}}
@keyframes sweep{{to{{transform:translateX(795px)}}}}
}}</style>
{box(0,0,840,height,bg)}{body}</svg>"""
    ET.fromstring(svg)
    Path(f"assets/{name}.svg").write_text(svg, encoding="utf8")


crt = """..444444444444444444444433.
.4555555555555555555555543.
.5433333333333333333333443.
.5431000000000000000003443.
.5430000000000000000003443.
.5430055000000000000003443.
.5430005500000000000003443.
.5430000550000000000003443.
.5430005500000000000003443.
.5430055000000000000003443.
.5430000000000000000003443.
.5431000000000000000003443.
.5443333333333333333334443.
.5444444444444444444044443.
..33333333333333333333333..
....3222222222222222222....
.4444444444444444444444443.
.5444444444000000000000443.
.5433334444444444444444443.
.3333333333333333333333332.
..00...................00.."""
portrait = """.....44444444.....
...443333333344...
..43222222222234..
.4321155555511234.
.3211554444551123.
.3215444444445123.
442100000000001244
534103555005530435
534103555005530435
534100000000001435
.33.1444444441.33.
..33311111111333..
.....44444444.....
...332255552233...
..43221244212234..
.4322212222122234.
432222122221222234"""
art = pixels(crt, 564, 32, 8)
art += '<g class="blink">' + box(644,104,48,8,white) + '</g>'
art += box(544,206,244,5,muted)
for i in range(15):
    art += box(552+i*16,217,12,6,ink)
for y in range(64,120,4):
    art += box(596,y,136,1,panel)
glyphs = dict(zip("FLADA.EX", ["FE8E888","888888F","699F999","E99999E","699F999","0000033","F88E88F","9952599"]))
for index, char in enumerate(cfg["alias"].upper()):
    for j, row in enumerate(glyphs[char]):
        for k, bit in enumerate(f"{int(row,16):04b}"):
            if bit == "1":
                art += box(32+58*index+k*12,56+j*12,12,12,white)
art += label(36,179,"ENGINEERING SYSTEMS",29)
art += '<g class="boot">' + label(36,224,"SYSTEM ONLINE",21) + ''.join(
    box(234+i*14,208,10,16,ink if i<17 else border) for i in range(19)) + '</g>'
save("banner",260,art,"FLADA.EXE / Engineering systems / System online")
card = pixels(portrait,32,20,10)
for i, line in enumerate(["USER     "+cfg["alias"],"CLASS    Technical Engineer",
                          "FOCUS    AI & Automation","OS       Windows / Linux",
                          "STATUS   Online","ZONE     /dev/null"]):
    card += label(250,40+i*29,line.replace(" ","\u00a0"),24)
save("character",190,card,"Engineer with a CRT visor")
tree = box(418,24,4,162,muted)
for i, skill in enumerate(["AI & Agents","Automation","Software Development","Infrastructure",
                           "Networking","API & Integrations","Observability","Developer Tooling"]):
    x, y = 36+420*(i%2), 32+46*(i//2)
    tree += box(390,y-9,60,2,muted)+box(x,y-16,14,14,ink)+label(x+28,y,skill,24)
save("skill-tree",190,tree,"Engineering disciplines")
items = ["Windows","Linux","Python","PowerShell","Git","GitHub","APIs","Databases"]
icons = ["5505555055000550555055","0333035550533353555305550","0555050550555505000005550","5000005000005000500050055","0050005550050500555000500","0555050005505055000505550","0555050005005005000505550","0555055555500055555505550"]
inventory = ""
for i, item in enumerate(items):
    x, y = 10+206*(i%4), 10+70*(i//4)
    inventory += box(x,y,200,64,panel)+pixels(" ".join(re.findall(".....",icons[i])),x+10,y+17,6)+label(x+51,y+40,item,22)
save("inventory",154,inventory,"Tools and platforms")
save("footer",82,label(24,50,"▪ SYSTEM OPERATIONAL",21)+label(535,50,"END OF TRANSMISSION",22,muted),"End of transmission")

api = f"https://api.github.com/users/{user}"
repos = []
page = 1
while True:
    batch = json.loads(request(f"{api}/repos?type=owner&per_page=100&page={page}"))
    repos.extend(r for r in batch if not r["private"])
    if len(batch) < 100:
        break
    page += 1
days = calendar()
assert 360 <= len(days) <= 372
events = json.loads(request(api+"/events/public"))
recent = next((e["created_at"][:10]+" / "+e["type"].removesuffix("Event")
               for e in events if e["public"]), "No recent events")

languages = Counter(r["language"] for r in repos if r["language"])
suffix = 'y' if len(repos) == 1 else 'ies'
summary = f'{len(repos)} public repositor{suffix}    {sum(days)} contributions (1y)    {sum(r["stargazers_count"] for r in repos)} stars'
save("telemetry",146,label(24,38,summary,23)+label(24,82,"Top languages by repo   "+(", ".join(k for k,v in languages.most_common(3)) or "Pending"),21)+label(24,122,"Latest public event     "+recent,21),summary)
grid = ""
for i, count in enumerate(days):
    grid += box(24+i//7*15,18+i%7*15,12,12,[border,muted,ink,white][min(3,count)])
save("contributions",140,grid+'<g class="scan">'+box(18,10,2,122,white)+box(14,6,10,5,white)+'</g>',"Daily contributions / past year")
projects = []
for r in repos:
    if r["name"] in cfg["projects"] and r["size"] and not r["fork"] and not r["archived"]:
        projects.append(f'**[{r["name"]}]({r["html_url"]})** · {r["language"] or "—"} · ★ {r["stargazers_count"]}  \n'+cfg["projects"][r["name"]])
sections = {
    "BOOT SEQUENCE": ("banner","FLADA.EXE · Engineering systems · System online"),
    "CHARACTER PROFILE": ("character",cfg["alias"]+" · Technical Engineer · AI & Automation · Windows / Linux · Online · /dev/null"),
    "SKILL TREE": ("skill-tree",", ".join(["AI & agents","automation","software development","infrastructure","networking","APIs","observability","developer tools"])),
    "INVENTORY": ("inventory",", ".join(items)),
    "ACTIVE QUESTS": "\n".join("- "+q for q in cfg["quests"]),
    "GITHUB TELEMETRY": ("telemetry",summary),
    "CONTRIBUTION MAP": ("contributions","Daily activity over the past year, darker squares indicate fewer contributions"),
    "FEATURED PROJECTS": "\n\n".join(projects) or "No featured releases yet.",
    "CONNECTIONS": f'[GitHub · @{user}](https://github.com/{user})',
    "SHUTDOWN": ("footer","System operational · End of transmission")
}
readme = ""
for heading, value in sections.items():
    if isinstance(value, tuple):
        value = f"![{value[1]}](assets/{value[0]}.svg)"
    readme += f"## {heading}\n\n{value}\n\n"
    if heading == "CHARACTER PROFILE":
        readme += f"I’m {cfg['name']}. I work in technical support and software engineering. I use logs, APIs and databases to trace problems across applications, networks and servers.\n\n"
Path("README.md").write_text(readme.rstrip()+"\n", encoding="utf8")
