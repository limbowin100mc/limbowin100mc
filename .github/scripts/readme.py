"""Writes the profile README: every image has a dark version and a light one, picked by the viewer's theme.

Usage (from the repo root): python .github/scripts/readme.py README.md
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])


def pic(dark, light, alt, extra="", href=None, title=None):
    """Theme-switching image.

    Without a link: a <picture>, which GitHub swaps by theme. With a link that does not work (GitHub only
    swaps an image sitting directly in the picture), so a linked image is written twice, each in a link
    whose address ends in #gh-dark-mode-only or #gh-light-mode-only: GitHub hides the one for the other
    theme. The fragment does not change where the link goes."""
    if href:
        t = f' title="{title}"' if title else ""
        return (f'<a href="{href}#gh-dark-mode-only"{t}><img src="{dark}" alt="{alt}"{extra} /></a>'
                f'<a href="{href}#gh-light-mode-only"{t}><img src="{light}" alt="{alt}"{extra} /></a>')
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="{light}" />'
            f'<img src="{dark}" alt="{alt}"{extra} /></picture>')


def heading(slug, alt):
    return pic(f"./assets/headings/{slug}.svg", f"./assets/headings/{slug}-light.svg", alt)


def badge(name, logo, href):
    d = f"https://img.shields.io/badge/{name}-161b22?style=for-the-badge&logo={logo}&logoColor=white"
    l = f"https://img.shields.io/badge/{name}-eaeef2?style=for-the-badge&logo={logo}&logoColor=1f2328"
    return pic(d, l, name, href=href)


STACK = [
    [("js", "JavaScript", "https://developer.mozilla.org/en-US/docs/Web/JavaScript"),
     ("ts", "TypeScript", "https://www.typescriptlang.org"),
     ("py", "Python", "https://www.python.org"),
     ("rust", "Rust", "https://www.rust-lang.org"),
     ("java", "Java", "https://dev.java"),
     ("nodejs", "Node.js", "https://nodejs.org"),
     ("react", "React", "https://react.dev"),
     ("nextjs", "Next.js", "https://nextjs.org")],
    [("vue", "Vue", "https://vuejs.org"),
     ("html", "HTML5", "https://developer.mozilla.org/en-US/docs/Web/HTML"),
     ("css", "CSS3", "https://developer.mozilla.org/en-US/docs/Web/CSS"),
     ("tailwind", "Tailwind CSS", "https://tailwindcss.com"),
     ("discordjs", "discord.js", "https://discord.js.org"),
     ("cloudflare", "Cloudflare", "https://www.cloudflare.com"),
     ("postgres", "PostgreSQL", "https://www.postgresql.org"),
     ("express", "Express", "https://expressjs.com")],
]


def icon(i, name, href):
    d = f"https://skillicons.dev/icons?i={i}&theme=dark"
    l = f"https://skillicons.dev/icons?i={i}&theme=light"
    return pic(d, l, name, ' width="48" height="48"', href=href, title=name)


STREAK = "https://streak-stats.demolab.com?user=limbowin100mc&border_radius=10&"
STREAK_D = STREAK + ("background=0d1117&border=30363d&stroke=3b4048&ring=f2f2f2&fire=f2f2f2&currStreakNum=ffffff"
                     "&sideNums=ffffff&currStreakLabel=c9c9c9&sideLabels=7d8590&dates=7d8590")
STREAK_L = STREAK + ("background=ffffff&border=d0d7de&stroke=d0d7de&ring=1f2328&fire=1f2328&currStreakNum=1f2328"
                     "&sideNums=1f2328&currStreakLabel=424a53&sideLabels=656d76&dates=656d76")
SPOTIFY = "https://spotify-recently-played.jeffreyca.workers.dev/svg?user=31tuog5ccu3vkpenyibvlyszjk2q&count=10&width=690&radius=19"
WAVE = "https://capsule-render.vercel.app/api?type=waving&height=110&section=footer&color="

parts = [
    '<div align="center">',
    "",
    pic("./assets/hero.svg", "./assets/hero-light.svg",
        "sxseth: developer, 23, builds Discord bots, sites and tools", ' width="100%"'),
    "",
    "<br />",
    "",
    "\n".join([badge("Kick", "kick", "https://kick.com/sxsetg"),
               badge("Discord", "discord", "https://discord.gg/HFX54ESA5P"),
               badge("X", "x", "https://x.com/anonimno16"),
               badge("Telegram", "telegram", "https://t.me/sxsethh")]),
    "",
    "<br /><br />",
    "",
    heading("about", "About Me"),
    "<br /><br />",
    "",
    pic("./assets/about.svg", "./assets/about-light.svg", "About sxseth", ' width="100%"'),
    "",
    "<br /><br />",
    "",
    heading("status", "Right Now"),
    "<br /><br />",
    "",
    pic("./assets/status.svg", "./assets/status-light.svg", "Right now: Kick status and contributions",
        ' width="100%"', href="https://kick.com/sxsetg"),
    "",
    "<br /><br />",
    "",
    heading("stack", "Tech Stack"),
    "<br /><br />",
    "",
    "&nbsp;&nbsp;\n".join(icon(*x) for x in STACK[0]),
    "",
    "&nbsp;&nbsp;\n".join(icon(*x) for x in STACK[1]),
    "",
    "<br /><br />",
    "",
    heading("contributions", "Contributions"),
    "<br /><br />",
    "",
    pic("./profile-3d-contrib/profile-sxseth.svg", "./profile-3d-contrib/profile-sxseth-light.svg",
        "3D contribution graph", ' width="100%"'),
    "",
    pic(STREAK_D, STREAK_L, "Contribution streak"),
    "",
    pic("./assets/snake.svg", "./assets/snake-light.svg", "Contribution snake", ' width="100%"'),
    "",
    "<br /><br />",
    "",
    heading("spotify", "Recently Played"),
    "<br /><br />",
    "",
    pic(SPOTIFY + "&theme=dark", SPOTIFY + "&theme=light", "Spotify recently played",
        href="https://open.spotify.com/user/31tuog5ccu3vkpenyibvlyszjk2q"),
    "",
    "<br /><br />",
    "",
    '<img src="https://komarev.com/ghpvc/?username=limbowin100mc&color=3b4048&style=for-the-badge&label=PROFILE+VIEWS" alt="Profile views" />',
    "",
    pic(WAVE + "0:5a5a5a,50:2b2b2b,100:0d1117", WAVE + "0:d0d7de,50:eaeef2,100:ffffff", "", ' width="100%"'),
    "",
    "</div>",
    "",
]
OUT.write_text("\n".join(parts), encoding="utf-8", newline="\n")
print("wrote", OUT)
