"""Draws the "Right now" panel: Kick live status, contributions this week / this year, streak,
top language and the last 30 days as bars. Runs in GitHub Actions; only the standard library.

Writes assets/status.svg (dark), assets/status-light.svg and assets/status.json (last good data).
"""
import base64
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
USER = os.environ.get("GH_USER", "limbowin100mc")
KICK = os.environ.get("KICK_SLUG", "sxsetg")
STATE = ASSETS / "status.json"

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#e6edf3", dim="#7d8590", faint="#3b4048",
                 hi="#ffffff", bars=["#161b22", "#3b4048", "#6e747d", "#aab0b8", "#f2f2f2"]),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#1f2328", dim="#656d76", faint="#d0d7de",
                  hi="#000000", bars=["#eaeef2", "#c9d1d9", "#8c959f", "#57606a", "#1f2328"]),
}


def get_json(url, headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def num(v):
    try:
        return int(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def kick():
    d = get_json(f"https://kick.com/api/v2/channels/{KICK}", {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept": "application/json",
    })
    ls = d.get("livestream") or {}
    live = bool(ls) and ls.get("is_live", True)
    cats = ls.get("categories") or []
    return {
        "live": live,
        "title": (ls.get("session_title") or "").strip() if live else "",
        "viewers": num(ls.get("viewer_count")) if live else None,
        "category": cats[0].get("name") if live and cats else "",
        "followers": num(d.get("followers_count")),
    }


def github():
    token = os.environ["GITHUB_TOKEN"]
    q = """query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:50){nodes{name
        languages(first:6,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
    body = json.dumps({"query": q, "variables": {"u": USER}}).encode()
    d = get_json("https://api.github.com/graphql",
                 {"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": USER},
                 body)["data"]["user"]
    cal = d["contributionsCollection"]["contributionCalendar"]
    days = [(x["date"], x["contributionCount"]) for w in cal["weeks"] for x in w["contributionDays"]]
    days.sort()
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    days = [x for x in days if x[0] <= today]
    counts = [c for _, c in days]
    streak = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today may simply not have started yet
        i -= 1
    while i >= 0 and counts[i] > 0:
        streak += 1
        i -= 1
    langs = {}
    for r in d["repositories"]["nodes"]:
        if r["name"].lower() == USER.lower():
            continue
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = max(langs, key=langs.get) if langs else "TypeScript"
    return {
        "year": cal["totalContributions"],
        "week": sum(counts[-7:]),
        "streak": streak,
        "last30": counts[-30:],
        "best": max(counts[-7:] or [0]),
        "top": top,
    }


def font(name):
    return base64.b64encode((ASSETS / "fonts" / name).read_bytes()).decode()


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def clip(s, n):
    return s if len(s) <= n else s[: n - 3].rstrip() + "..."


def draw(t, k, g, day):
    W, H = 860, 196
    cols = [36, 316, 596]
    el = []

    def label(x, y, s):
        el.append(f'<text class="l" x="{x}" y="{y}" fill="{t["dim"]}">{esc(s)}</text>')

    def big(x, y, s, fill=None):
        el.append(f'<text class="b" x="{x}" y="{y}" fill="{fill or t["text"]}">{esc(s)}</text>')

    def small(x, y, s):
        el.append(f'<text class="s" x="{x}" y="{y}" fill="{t["dim"]}" xml:space="preserve">{esc(s)}</text>')

    # Kick
    x = cols[0]
    label(x, 40, "KICK")
    if k and k.get("live"):
        el.append(f'<circle cx="{x + 6}" cy="66" r="9" fill="{t["hi"]}" opacity=".25" class="pulse"/>')
        el.append(f'<circle cx="{x + 6}" cy="66" r="5" fill="{t["hi"]}"/>')
        big(x + 22, 73, "LIVE NOW", t["hi"])
        sub = k.get("title") or k.get("category") or "streaming"
        small(x, 98, clip(sub, 30))
        v = k.get("viewers")
        small(x, 118, (f"{v:,} watching  \u00b7  " if v is not None else "") + "kick.com/" + KICK)
    else:
        el.append(f'<circle cx="{x + 6}" cy="66" r="5" fill="none" stroke="{t["dim"]}" stroke-width="1.5"/>')
        big(x + 22, 73, "OFFLINE")
        f = k.get("followers") if k else None
        small(x, 98, f"{f:,} followers" if f is not None else "kick.com/" + KICK)
        small(x, 118, "kick.com/" + KICK)

    # this week
    x = cols[1]
    label(x, 40, "THIS WEEK")
    big(x, 73, f'{g["week"]} contributions')
    small(x, 98, f'streak  {g["streak"]} day' + ("" if g["streak"] == 1 else "s"))
    small(x, 118, f'best day  {g.get("best", 0)}')

    # this year
    x = cols[2]
    label(x, 40, "THIS YEAR")
    big(x, 73, f'{g["year"]:,} contributions')
    small(x, 98, f'top language  {g["top"]}')
    small(x, 118, "last 365 days")

    # last 30 days
    vals = g["last30"]
    peak = max(vals) or 1
    bw, gap = 15, 6.6
    bx, base, maxh = 36, 174, 30
    bars = []
    for i, v in enumerate(vals):
        h = 3 if v == 0 else max(5, round(maxh * v / peak))
        lvl = 0 if v == 0 else min(4, 1 + int(3.999 * v / peak))
        bars.append(f'<rect class="bar" style="animation-delay:{i * 0.025:.3f}s" x="{bx + i * (bw + gap):.1f}" '
                    f'y="{base - h}" width="{bw}" height="{h}" rx="2" fill="{t["bars"][lvl]}"/>')
    el.append("".join(bars))
    el.append(f'<text class="l" x="{W - 36}" y="156" text-anchor="end" fill="{t["dim"]}">LAST 30 DAYS</text>')
    el.append(f'<text class="s" x="{W - 36}" y="174" text-anchor="end" fill="{t["faint"]}" style="font-size:12px">{esc(day)}</text>')

    style = (f"@font-face{{font-family:M;font-weight:400;src:url(data:font/woff;base64,{font('mono-400.woff')}) format('woff')}}"
             f"@font-face{{font-family:M;font-weight:700;src:url(data:font/woff;base64,{font('mono-700.woff')}) format('woff')}}"
             f"@font-face{{font-family:U;font-weight:700;src:url(data:font/woff;base64,{font('unbounded-700.woff')}) format('woff')}}"
             "text{font-variant-ligatures:none}"
             ".l{font:700 10px U,sans-serif;letter-spacing:.14em}"
             ".b{font:700 21px M,ui-monospace,Consolas,monospace}"
             ".s{font:400 13px M,ui-monospace,Consolas,monospace}"
             ".bar{transform-box:fill-box;transform-origin:bottom;animation:grow .6s cubic-bezier(.2,.8,.2,1) both}"
             ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.6s ease-out infinite}"
             "@keyframes grow{from{transform:scaleY(0)}to{transform:none}}"
             "@keyframes pulse{0%{transform:scale(.6);opacity:.5}100%{transform:scale(1.8);opacity:0}}"
             "@media (prefers-reduced-motion:reduce){.bar,.pulse{animation:none}}")
    live = "live on Kick" if k and k.get("live") else "offline on Kick"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Right now: {live}; {g["week"]} contributions this week, {g["year"]} this year; {g["streak"]} day streak">
<style>{style}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
{"".join(el)}
</svg>
'''


def main():
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    try:
        k = kick()
    except Exception as e:  # Kick sometimes blocks cloud runners; keep what we last saw
        print("kick failed:", e)
        k = old.get("kick")
    g = github()
    day = dt.datetime.now(dt.timezone.utc).strftime("updated %b %d")
    for name, t in THEMES.items():
        suf = "" if name == "dark" else "-light"
        (ASSETS / f"status{suf}.svg").write_text(draw(t, k, g, day), encoding="utf-8", newline="\n")
    STATE.write_text(json.dumps({"kick": k, "github": g}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"kick": k, "github": {**g, "last30": len(g["last30"])}}))


if __name__ == "__main__":
    main()
