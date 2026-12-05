#!/usr/bin/env python3
"""Renders every SVG card of the GitHub profile (no dependencies).

    python scripts/render_cards.py            # re-render from data/contributions.json
    python scripts/render_cards.py --fetch    # refresh the data from GitHub first
                                              # (needs GITHUB_TOKEN in the environment)

Edit CFG below to change text, links and repositories.
"""
import base64, datetime as dt, json, os, sys, urllib.request
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "cards"

CFG = dict(
    user="SaraUET",
    show_avatar=False,          # set True to bring your picture back in the hero (data/avatar.png)
    name="Sara Shafqat",
    tagline="Building things. Breaking patterns.",
    sub="IT \u2022 DESIGN \u2022 DEVELOPMENT \u2022 CREATIVE IDEAS",
    status="Available for opportunities",
    about=["BBIT graduate blending", "IT, business operations", "and a designer\u2019s eye."],
    about_foot="> Always learning...",
    stack=[["Python", "JavaScript", "HTML"], ["CSS", "React", "Git", "SQL"], ["UI/UX Design", "Business Ops"]],
    links=[("Portfolio", "https://saraUET.github.io", "portfolio"),
           ("LinkedIn", "https://linkedin.com/in/sarashafqat", "linkedin"),
           ("Instagram", "https://instagram.com/YOUR_INSTAGRAM", "instagram")],
    repos=[dict(name="CakeBlogSite", desc=["A baking-focused web project."], tag="HTML / CSS", icon="cake"),
           dict(name="Portfolio", desc=["My personal portfolio and", "creative work."], tag="HTML / CSS / JS", icon="laptop")],
)

# Colours sampled from the reference screenshot.
BORDER, TEXT, SOFT, BODY = "#702b3c", "#f5eaed", "#e6d1d5", "#e2b3bd"
BLUSH, CHART = "#f4c6cf", "#c6f01f"   # blush pink (2nd colour) and chartreuse (pop colour)
ACCENT, ROSE, SUB, MONTH = "#f1bcc7", "#e8a8b6", "#e8b4bf", "#d9b0b9"
EMPTY = ["#2b0711", "#2f0813", "#340a16", "#390c19", "#3f0e1c", "#46111f"]
ACTIVE = ["#8b2346", "#d98aa0", "#a7d11a", "#c6f01f"]

W, GAP, LEFT, RIGHT = 850, 10, 236, 602
H_ABOUT, H_STACK, H_SOCIAL = 146, 108, 70
H_BODY = H_ABOUT + H_STACK + H_SOCIAL + 2 * GAP      # 344
H_ACT = 196
H_HERO_FULL, H_HERO = 216, 168

STYLE = """<style>
.serif{font-family:'Cormorant Garamond','Playfair Display',Georgia,'Times New Roman',serif}
.mono{font-family:'JetBrains Mono','SF Mono',Consolas,'Courier New',monospace}
.sans{font-family:'Inter','Segoe UI',Helvetica,Arial,sans-serif}
.caret{animation:blink 1.1s steps(1) infinite}
.live{animation:pulse 2.4s ease-in-out infinite}
@keyframes blink{50%{opacity:0}}
@keyframes pulse{50%{opacity:.45}}
@media (prefers-reduced-motion:reduce){.caret,.live{animation:none}}
</style>"""


def defs():
    return f"""<defs>{STYLE}
<linearGradient id="gCard" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a0610"/><stop offset="1" stop-color="#130206"/></linearGradient>
<linearGradient id="gHero" x1="0" y1="0" x2="1" y2="0.35"><stop offset="0" stop-color="#3a0b20"/><stop offset=".55" stop-color="#26060f"/><stop offset="1" stop-color="#150308"/></linearGradient>
<linearGradient id="gStat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#40101e"/><stop offset="1" stop-color="#2a0812"/></linearGradient>
<linearGradient id="gRepo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f0409"/><stop offset="1" stop-color="#140206"/></linearGradient>
<linearGradient id="gFrost" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f2b8c6"/><stop offset="1" stop-color="#c9667f"/></linearGradient>
<linearGradient id="gBlush" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbdce2"/><stop offset="1" stop-color="#eeaebb"/></linearGradient>
<linearGradient id="gBurg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a3234a"/><stop offset="1" stop-color="#5c1027"/></linearGradient>
<linearGradient id="gLeaf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d6df2c"/><stop offset="1" stop-color="#98a812"/></linearGradient>
<linearGradient id="gPhotoFade" gradientUnits="userSpaceOnUse" x1="520" y1="0" x2="650" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="mPhoto" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H_HERO_FULL}"><rect x="520" width="330" height="{H_HERO_FULL}" fill="url(#gPhotoFade)"/></mask>
<radialGradient id="gAv" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#8f2d52"/><stop offset="1" stop-color="#2a0712"/></radialGradient>
<radialGradient id="gFlower" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="mFlower" maskUnits="objectBoundingBox" x="0" y="0" width="1" height="1" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#gFlower)"/></mask>
<linearGradient id="gPill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a121c"/><stop offset="1" stop-color="#22090f"/></linearGradient>
<linearGradient id="gFade" x1="0" y1="0" x2="1" y2="0"><stop offset=".45" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="mGrid" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H_HERO_FULL}"><rect width="{W}" height="{H_HERO_FULL}" fill="url(#gFade)"/></mask>
<pattern id="pGrid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#b04462" stroke-opacity=".17"/></pattern>
<filter id="fCloud" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="11"/></filter>
<radialGradient id="gPuff" cx=".38" cy=".28" r=".85"><stop offset="0" stop-color="#e6a9b0"/><stop offset=".3" stop-color="#bf5a72"/><stop offset=".65" stop-color="#7a2640"/><stop offset="1" stop-color="#4a1424" stop-opacity="0"/></radialGradient>
<filter id="fPuff" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5.500"/></filter>
<filter id="fSoft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
<clipPath id="cHeroF"><rect width="{W}" height="{H_HERO_FULL}" rx="16"/></clipPath>
<clipPath id="cHeroS"><rect width="{W}" height="{H_HERO}" rx="16"/></clipPath>
</defs>"""


def svg(w, h, body, title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{esc(title)}</title>{defs()}{body}</svg>\n')


def frame(w, h, rx=14, fill="url(#gCard)", op=.85):
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{fill}" stroke="{BORDER}" stroke-opacity="{op}"/>'
            f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{rx-1}" fill="none" stroke="#ffb0c0" stroke-opacity=".045"/>')


def T(x, y, s, size, fill, cls="mono", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'dominant-baseline="central" {extra}>{esc(s)}</text>')


# ---------- icons (all drawn around 0,0) ----------
def spark(cx, cy, r, fill=ACCENT, op=1):
    k = r * .18
    return (f'<path d="M{cx} {cy-r}Q{cx+k} {cy-k} {cx+r} {cy}Q{cx+k} {cy+k} {cx} {cy+r}Q{cx-k} {cy+k} {cx-r} {cy}Q{cx-k} {cy-k} {cx} {cy-r}Z" '
            f'fill="{fill}" fill-opacity="{op}"/>')


def heart(x, y, s=1.0, stroke=ROSE):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 9S-8 4.200-8 -1.500A4.200 4.200 0 0 1 0 -3.200A4.200 4.200 0 0 1 8 -1.500C8 4.200 0 9 0 9Z" '
            f'transform="scale(.6) translate(0 -3)" fill="none" stroke="{stroke}" stroke-width="2"/></g>')


GLYPH = {  # 24x24 brand glyphs
    "github": "M12 .5a11.5 11.5 0 0 0-3.6 22.4c.6.1.8-.3.8-.6v-2c-3.2.7-3.9-1.5-3.9-1.5-.5-1.300-1.300-1.700-1.300-1.700-1-.7.1-.7.1-.7 1.200.1 1.800 1.200 1.800 1.200 1 1.800 2.700 1.300 3.400 1 .1-.8.4-1.300.7-1.600-2.600-.3-5.300-1.300-5.300-5.700 0-1.300.5-2.300 1.200-3.100-.1-.3-.5-1.500.1-3.100 0 0 1-.3 3.200 1.200a11 11 0 0 1 5.800 0c2.200-1.500 3.200-1.200 3.200-1.200.6 1.600.2 2.800.1 3.100.8.800 1.200 1.800 1.200 3.100 0 4.400-2.700 5.400-5.300 5.700.4.4.8 1.100.8 2.200v3.200c0 .3.2.7.8.6A11.500 11.500 0 0 0 12 .5Z",
    "linkedin": "M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.5h4V21H3V9.5Zm7 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4V9.5Z",
    "instagram": "M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4Zm0 2a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2H7Zm5 3a4 4 0 1 1 0 8 4 4 0 0 1 0-8Zm0 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm5.200-3.700a1 1 0 1 1 0 2 1 1 0 0 1 0-2Z",
    "portfolio": "M14 3h7v7h-2V6.400l-8.300 8.300-1.400-1.400L17.600 5H14V3ZM5 5h6v2H6v11h11v-5h2v7H4V5h1Z",
}


def glyph(name, cx, cy, size, fill=ACCENT):
    s = size / 24
    return f'<path d="{GLYPH[name]}" transform="translate({cx-size/2:.1f} {cy-size/2:.1f}) scale({s:.3f})" fill="{fill}"/>'


# ---------- data ----------
def load():
    p = ROOT / "data" / "contributions.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    year = d.get("year", dt.date.today().year)
    return year, {x["date"]: x["count"] for x in d.get("days", [])}


def fetch(user, year):
    q = ("query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t)"
         "{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}")
    body = json.dumps({"query": q, "variables": {"u": user, "f": f"{year}-01-01T00:00:00Z", "t": f"{year}-12-31T23:59:59Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body,
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [{"date": d["date"], "count": d["contributionCount"]} for w in cal["weeks"] for d in w["contributionDays"]]
    (ROOT / "data" / "contributions.json").write_text(json.dumps({"year": year, "total": cal["totalContributions"], "days": days}, indent=1))


def stats(year, counts):
    total = sum(counts.values())
    active = sum(1 for v in counts.values() if v > 0)
    best = max(counts.items(), key=lambda kv: kv[1], default=(None, 0))
    busiest = "\u2014"
    if best[1] > 0:
        d = dt.date.fromisoformat(best[0]); busiest = f"{d:%b} {d.day}"
    today = dt.date.today()
    d = today if today.year == year else dt.date(year, 12, 31)
    if counts.get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(1)
    streak = 0
    while counts.get(d.isoformat(), 0) > 0:
        streak += 1; d -= dt.timedelta(1)
    return total, streak, active, busiest


# ---------- cards ----------
def heat(year, counts, x0, y0, pitch=10.49, rp=10.5, size=8.6):
    first = dt.date(year, 1, 1)
    off = (first.weekday() + 1) % 7
    mx = max(counts.values(), default=0)
    out, d, i = [], first, off
    while d.year == year:
        col, row = divmod(i, 7)
        c = counts.get(d.isoformat(), 0)
        if c > 0:
            fill = ACTIVE[min(4, max(1, -(-4 * c // mx))) - 1]
        else:
            fill = EMPTY[((col * 5 + row * 11 + col * row * 3) % 9) // 2 if False else ((col * 5 + row * 11 + col * row * 3) % 9) // 2 % len(EMPTY)]
        out.append(f'<rect x="{x0+col*pitch:.1f}" y="{y0+row*rp:.1f}" width="{size}" height="{size}" rx="2" fill="{fill}"/>')
        d += dt.timedelta(1); i += 1
    for m in range(1, 13):
        col = (off + (dt.date(year, m, 1) - first).days) // 7
        out.append(T(f"{x0+col*pitch:.1f}", y0 + 7 * rp + 12, dt.date(year, m, 1).strftime("%b"), 8.8, MONTH))
    return "".join(out)


def about(w=LEFT, h=H_ABOUT):
    b = frame(w, h) + spark(26, 24, 7.5, CHART) + T(42, 24, "About Me", 17, TEXT, "serif", extra='font-weight="500"')
    for i, line in enumerate(CFG["about"]):
        b += T(18, 52 + i * 16, line, 10.5, BODY)
    b += f'<path d="M18 102H60" stroke="{CHART}" stroke-opacity=".6"/>'
    b += T(18, 124, CFG["about_foot"], 10.5, CHART) + heart(160, 124, 1.0, CHART)
    b += f'<path d="M150 146C178 120 205 112 236 104" stroke="#ee9bae" stroke-opacity=".12" fill="none"/>'
    return b


def stack(w=LEFT, h=H_STACK):
    b = frame(w, h)
    b += (f'<path d="M26 12 20 18l6 6M34 12l6 6-6 6M31 9l-3 18" transform="translate(-2 -1) scale(.72) translate(6 6)" '
          f'stroke="{CHART}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    b += T(42, 17, "Tech Stack", 15, TEXT, "serif", extra='font-weight="500"')
    for r, row in enumerate(CFG["stack"]):
        x, cy = 18, 44 + r * 23
        for label in row:
            cw = len(label) * 5.4 + 18
            b += (f'<rect x="{x:.1f}" y="{cy-10}" width="{cw:.1f}" height="20" rx="9" fill="#340713" stroke="{BORDER}" stroke-opacity=".7"/>'
                  + T(f"{x+cw/2:.1f}", cy, label, 8.8, "#dec4c7", anchor="middle"))
            x += cw + 7
    return b


def social(w=LEFT, h=H_SOCIAL):
    b = frame(w, h) + heart(24, 16, 1.0, CHART) + T(36, 16, "Find Me Elsewhere", 8.8, TEXT)
    for i, g in enumerate(["github", "linkedin", "instagram"]):
        cx, cy = 31 + i * 52, 43
        b += (f'<circle cx="{cx}" cy="{cy}" r="15.5" fill="#2a0a12" stroke="{BORDER}" stroke-opacity=".9"/>' + glyph(g, cx, cy, 15))
    return b


def activity(year, counts, w=RIGHT, h=H_ACT):
    total, streak, active, busiest = stats(year, counts)
    b = frame(w, h)
    b += (f'<rect x="19" y="26" width="3.500" height="9" fill="{CHART}"/><rect x="25" y="18" width="3.500" height="17" fill="{CHART}"/>'
          f'<rect x="31" y="22" width="3.500" height="13" fill="{CHART}"/>')
    b += T(42, 21, "GitHub Activity", 17, TEXT, "serif", extra='font-weight="500"')
    b += T(w - 34, 21, "A little progress, day by day", 8.6, "#e8a8b6", anchor="end") + heart(w - 24, 21, .9)
    bw = (w - 44 - 30) / 4
    items = [("Total Commits", str(total), ""), ("Current Streak", str(streak), "days"), ("Active Days", str(active), ""), ("Busiest Day", busiest, "")]
    for i, (lab, val, unit) in enumerate(items):
        x = 22 + i * (bw + 10)
        b += (f'<rect x="{x:.1f}" y="40" width="{bw:.1f}" height="48" rx="10" fill="url(#gStat)" stroke="#6a2538" stroke-opacity=".8"/>'
              + T(f"{x+14:.1f}", 54, lab, 8.8, SOFT, "sans")
              + T(f"{x+14:.1f}", 74, val, 22, CHART, "serif", extra='font-weight="500"'))
        if unit:
            b += T(f"{x+14+len(val)*11+6:.1f}", 76, unit, 9.5, SOFT, "sans")
    b += heat(year, counts, 23, 100)
    return b


def contributions(year, counts, w=RIGHT, h=128):
    return frame(w, h) + heat(year, counts, 23, 22)


def repo_icon(kind, x, y):
    if kind == "cake":  # sharp vector cake slice, 44x44 box
        pk = "#e8a4b4"
        body = (
            '<defs>'
            '<linearGradient id="cEdge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3cbd3"/><stop offset="1" stop-color="#c98496"/></linearGradient>'
            '<linearGradient id="cTop" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#f4cdd5"/><stop offset=".6" stop-color="#e3a3b1"/><stop offset="1" stop-color="#b8697d"/></linearGradient>'
            '<linearGradient id="cBand" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a1428"/><stop offset="1" stop-color="#2e0a16"/></linearGradient>'
            '<filter id="cGlow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.800"/></filter></defs>'
            # soft glow behind
            '<path d="M9.500 28 24 15Q34 11 46 19L46.500 38.500 10 49.500Z" fill="#e8708f" fill-opacity=".16" filter="url(#cGlow)"/>'
            # dark body
            '<path d="M9.500 28 24 15Q34 11 46 19L46.500 38.500 10 49.500Z" fill="url(#cBand)"/>'
            # frosting top
            '<path d="M9.500 28 24 15Q34 11 46 19L46 22 9.500 32Z" fill="url(#cTop)"/>'
            # light top edge highlight
            '<path d="M10 28.500 24.500 15.800Q34 12 44.500 18.500" fill="none" stroke="#f2c2cd" stroke-opacity=".4" stroke-width=".8" stroke-linecap="round"/>'
            # separators
            '<path d="M9.500 30.800 46 21.200" stroke="url(#cEdge)" stroke-width="1.500" fill="none"/>'
            '<path d="M10 40.500 46 29.600" stroke="url(#cEdge)" stroke-width="1.400" fill="none"/>'
            # bow on the middle separator
            '<ellipse cx="27.800" cy="35.100" rx="1.600" ry="1" transform="rotate(-17 27.800 35.100)" fill="#4a1428" stroke="#d98ba0" stroke-width=".7"/>'
            # outline
            '<path d="M9.500 28 24 15Q34 11 46 19L46.500 38.500 10 49.500Z" fill="none" stroke="url(#cEdge)" stroke-width="1.500" stroke-linejoin="round"/>'
            '<path d="M9.800 28.500 10.100 49" stroke="#e3a6b6" stroke-width=".8" stroke-opacity=".5" fill="none"/>'
            # cherry cup + berry + stem
            '<path d="M24.500 11.200 26.200 17.300 30.600 17.500 32.200 11.800Z" fill="#d98ba0" stroke="#eab4c1" stroke-width=".8" stroke-linejoin="round"/>'
            '<path d="M25 12.300 31.800 12.700" stroke="#a8506a" stroke-width=".7"/>'
            '<ellipse cx="32.600" cy="13.600" rx="2.700" ry="3" fill="#4a1022" stroke="#d98ba0" stroke-width=".8"/>'
            '<path d="M29.500 11.500 30.300 8 32.500 11" fill="#a7d11a" stroke="#c6f01f" stroke-width=".6" stroke-linejoin="round"/>')
        return f'<g transform="translate({x-6} {y-6})">{body}</g>'
    st = f'fill="none" stroke="{ACCENT}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"'
    d = "M7 6h26a2 2 0 0 1 2 2v17H5V8a2 2 0 0 1 2-2ZM1 31h38l-3-6H4Z"
    return f'<g transform="translate({x} {y})"><path d="{d}" {st}/></g>'


def repo(r, w=295, h=84):
    cy = h - 19
    b = frame(w, h, 12, "url(#gRepo)", .55) + repo_icon(r["icon"], 18, h / 2 - 20)
    b += T(78, 21, r["name"], 15.5, "#ecd0d7", "serif", extra='font-weight="600"')
    for i, line in enumerate(r["desc"]):
        b += T(78, 36 + i * 11, line, 8, "#c77691")
    b += f'<circle cx="82" cy="{h-19}" r="3" fill="{CHART}"/>' + T(91, h - 19, r["tag"], 8.5, "#cfa0aa")
    b += (f'<circle cx="{w-24}" cy="{cy}" r="11" fill="none" stroke="{CHART}" stroke-opacity=".55"/>'
          f'<path d="M{w-29} {cy}H{w-19}M{w-23} {cy-4}l4 4-4 4" stroke="{CHART}" fill="none" stroke-width="1.300" stroke-linecap="round"/>')
    return b


def featured(counts_unused=None, w=RIGHT, h=H_BODY - H_ACT - GAP):
    b = frame(w, h)
    b += (f'<path d="M24 17l2.300 4.800 5.200.7-3.800 3.600 1 5.200-4.700-2.600-4.700 2.600 1-5.200-3.800-3.600 5.200-.7Z" transform="translate(-3 -4) scale(.95)" fill="{CHART}"/>')
    b += T(42, 21, "Featured Repositories", 17, TEXT, "serif", extra='font-weight="500"')
    b += T(w - 36, 21, "View all", 8.8, CHART, anchor="end")
    b += f'<path d="M{w-30} 21h9M{w-25} 17l4 4-4 4" stroke="{CHART}" fill="none" stroke-width="1.200"/>'
    cw, ch = (w - 28 - 12) / 2, h - 44 - 14
    for i, r in enumerate(CFG["repos"]):
        b += f'<g transform="translate({14 + i*(cw+12):.1f} 44)">{repo(r, cw, ch)}</g>'
    return b


def pill(x, y, w, label, icon, primary=False):
    if primary:   # chartreuse button, like "Send flowers today" in the reference
        return (f'<g transform="translate({x} {y})"><rect width="{w}" height="30" rx="15" fill="{CHART}"/>'
                + glyph(icon, 20, 15, 12, "#2a0610") + T(34, 15.5, label, 9.5, "#2a0610", "sans", extra='font-weight="600"') + '</g>')
    return (f'<g transform="translate({x} {y})"><rect x=".5" y=".5" width="{w-1}" height="29" rx="14.500" fill="url(#gPill)" stroke="{BORDER}" stroke-opacity=".95"/>'
            + glyph(icon, 20, 15, 12) + T(34, 15.5, label, 9.5, "#e7c6cf", "sans") + '</g>')


PILL_W = [96, 96, 104]


def avatar(cx, cy, ring, hid):
    r = ring - 7
    b = (f'<circle cx="{cx}" cy="{cy}" r="{ring}" fill="none" stroke="#e59aaa" stroke-opacity=".45" filter="url(#fSoft)" stroke-width="3"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{ring}" fill="none" stroke="#f0b8c4" stroke-opacity=".75"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{ring-4.5}" fill="none" stroke="#c4707f" stroke-opacity=".55"/>')
    png, jpg = ROOT / "data" / "avatar.png", ROOT / "data" / "avatar.jpg"
    pic = png if png.exists() else jpg if jpg.exists() else None
    if pic:
        mime = "image/png" if pic.suffix == ".png" else "image/jpeg"
        uri = f"data:{mime};base64," + base64.b64encode(pic.read_bytes()).decode()
        b += (f'<clipPath id="{hid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
              f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gAv)"/>'
              f'<image href="{uri}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{hid})"/>')
    else:  # empty slot: add your picture as data/avatar.png
        b += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1a0309"/>'
              f'<circle cx="{cx}" cy="{cy}" r="{r-9}" fill="none" stroke="{BLUSH}" stroke-opacity=".3" stroke-dasharray="3 5"/>'
              + spark(cx, cy, 11, BLUSH, .55))
    return b


def teardrop(w, hh):
    a = w * .34
    return (f"M0 0C{-a*1.6:.1f} {-hh*.25:.1f} {-a*1.5:.1f} {-hh*.8:.1f} 0 {-hh:.1f}"
            f"C{a*1.5:.1f} {-hh*.8:.1f} {a*1.6:.1f} {-hh*.25:.1f} 0 0Z")


PETAL = {"blush": ("gBlush", "#fff0f3", "#e59aab"), "burg": ("gBurg", "#d4506f", "#470a1c")}


def tulip(x, top, w, hh, kind, tilt, H):
    grad, hi, side = PETAL[kind]
    by = H - top + hh                      # where the cup starts
    sway = 5 if tilt > 0 else -5
    stem = (f'<path d="M{x} {by:.1f}C{x+sway} {by+(H-by)*.4:.1f} {x-sway} {by+(H-by)*.75:.1f} {x} {H+8}" '
            f'stroke="#a9b919" stroke-width="2.600" fill="none" stroke-linecap="round"/>')
    head = (f'<g transform="translate({x} {by:.1f}) rotate({tilt})">'
            f'<path d="{teardrop(w*.88, hh*.94)}" transform="rotate(-25)" fill="{side}"/>'
            f'<path d="{teardrop(w*.88, hh*.94)}" transform="rotate(25)" fill="{side}"/>'
            f'<path d="{teardrop(w, hh)}" fill="url(#{grad})"/>'
            f'<path d="M0 {-hh*.14:.1f}L0 {-hh*.8:.1f}" stroke="{hi}" stroke-opacity=".4" stroke-width="1" stroke-linecap="round"/></g>')
    return stem, head


def leaf(x, y, L, d):
    return (f'<path d="M{x} {y}C{x+d*L*.55:.1f} {y-L*.15:.1f} {x+d*L*.7:.1f} {y-L*.75:.1f} {x+d*L*.2:.1f} {y-L:.1f}'
            f'C{x+d*L*.05:.1f} {y-L*.55:.1f} {x} {y-L*.3:.1f} {x} {y}Z" fill="url(#gLeaf)"/>')


def blossom(cx, cy, r, H):
    petals = "".join(f'<ellipse cy="{-r*.62:.1f}" rx="{r*.42:.1f}" ry="{r*.62:.1f}" transform="rotate({k*72})" '
                     f'fill="#7a1430" stroke="#c4607a" stroke-opacity=".55" stroke-width=".6"/>' for k in range(5))
    return (f'<path d="M{cx} {cy}L{cx-2} {H+6}" stroke="#a9b919" stroke-width="1.600" stroke-linecap="round"/>'
            f'<g transform="translate({cx} {cy})">{petals}<circle r="{r*.3:.1f}" fill="{CHART}"/></g>')


def bouquet(H):
    tulips = [(662, 80, 30, 42, "blush", -8), (706, 112, 34, 46, "burg", -3), (752, 124, 38, 52, "blush", 2),
              (800, 100, 34, 46, "burg", 6), (838, 78, 30, 42, "blush", 10)]
    out = leaf(690, H + 4, 70, -1) + leaf(735, H + 4, 92, -1) + leaf(770, H + 4, 100, 1) + leaf(822, H + 4, 76, 1)
    parts = [tulip(x, t, w, hh, k, tl, H) for x, t, w, hh, k, tl in tulips]
    out += "".join(st for st, _ in parts) + "".join(hd for _, hd in parts)
    out += blossom(728, H - 46, 9, H) + blossom(783, H - 56, 10, H) + blossom(676, H - 34, 7, H)
    return out


def hero(full=True):
    H = H_HERO_FULL if full else H_HERO
    dy = 0 if full else -8
    clip = "cHeroF" if full else "cHeroS"
    avatar_on = CFG.get("show_avatar", False)
    x0 = 210 if avatar_on else 38
    b = f'<rect width="{W}" height="{H}" rx="16" fill="url(#gHero)"/>'
    # only the flowers show: soft oval fade, never touching the card edges
    flowers = ROOT / "data" / "flowers.jpg"      # your flower picture: data/flowers.jpg
    if flowers.exists():
        uri = "data:image/jpeg;base64," + base64.b64encode(flowers.read_bytes()).decode()
        b += f'<image href="{uri}" x="490" y="2" width="360" height="{H-4}" preserveAspectRatio="xMidYMid slice" mask="url(#mFlower)"/>'
    else:
        b += f'<g clip-path="url(#{clip})"><g transform="translate(-16 0)">{bouquet(H)}</g></g>'
    b += f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}" stroke-opacity=".85"/>'
    if avatar_on:
        b += avatar(98, H // 2 + (14 if full else 0), 80 if full else 66, f"cAv{H}")
    # eyebrow, headline, underlined key word (like "first." in the reference)
    b += T(x0, 34 + dy, CFG["sub"], 8.5, "#dbb0bd", extra='textLength="300" fill-opacity=".85"')
    b += T(x0, 78 + dy, CFG["name"], 46, "#f6e6e8", "serif", extra='textLength="262" font-weight="500"')
    head, last = CFG["tagline"].rsplit(" ", 1)
    tl = 344
    cw = tl / len(CFG["tagline"])
    ux = x0 + (len(head) + 1) * cw
    b += (f'<text x="{x0}" y="{112+dy}" class="serif" font-size="23" fill="#f6e6e8" dominant-baseline="central" textLength="{tl}" font-weight="500">'
          f'{esc(head + " ")}<tspan fill="{CHART}">{esc(last)}</tspan></text>'
          f'<path d="M{ux:.1f} {124+dy}H{x0+tl}" stroke="{CHART}" stroke-width="1.600" stroke-linecap="round"/>')
    if full:
        x = x0
        for (label, _, icon), pw in zip(CFG["links"], PILL_W):
            b += pill(x, 150, pw, label, icon, icon == "portfolio"); x += pw + 8
    # status badge, bottom right (like "Same-day delivery" in the reference)
    b += (f'<rect x="{W-176}" y="{H-42}" width="154" height="26" rx="13" fill="#1a0510" fill-opacity=".9" stroke="{CHART}" stroke-opacity=".45"/>'
          f'<circle class="live" cx="{W-160}" cy="{H-29}" r="3.500" fill="{CHART}"/>'
          + T(W - 150, H - 28.5, CFG["status"], 9, "#ecd9dd", "sans", extra='textLength="118"'))
    return b


def grid(year, counts):
    b = (f'<g>{about()}</g><g transform="translate(0 {H_ABOUT+GAP})">{stack()}</g>'
         f'<g transform="translate(0 {H_ABOUT+H_STACK+2*GAP})">{social()}</g>'
         f'<g transform="translate({LEFT+12} 0)">{activity(year, counts)}</g>'
         f'<g transform="translate({LEFT+12} {H_ACT+GAP})">{featured()}</g>')
    return b


def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    year = dt.date.today().year
    if "--fetch" in sys.argv:
        fetch(CFG["user"], year)
    year, counts = load()
    GW = LEFT + 12 + RIGHT
    write("cards/hero.svg", svg(W, H_HERO, hero(False), CFG["name"]))
    for i, ((label, _, icon), pw) in enumerate(zip(CFG["links"], PILL_W), 1):
        write(f"cards/link-{i}.svg", svg(pw, 30, pill(0, 0, pw, label, icon, icon == "portfolio"), label))
    write("cards/about.svg", svg(LEFT, H_ABOUT, about(), "About me"))
    write("cards/stack.svg", svg(LEFT, H_STACK, stack(), "Tech stack"))
    write("cards/social.svg", svg(LEFT, H_SOCIAL, social(), "Find me elsewhere"))
    write("cards/activity.svg", svg(RIGHT, H_ACT, activity(year, counts), "GitHub activity"))
    write("cards/contributions.svg", svg(RIGHT, 128, contributions(year, counts), "Contribution calendar"))
    for i, r in enumerate(CFG["repos"], 1):
        write(f"cards/repo-{i}.svg", svg(295, 84, repo(r), r["name"]))
    write("cards/grid.svg", svg(GW, H_BODY, grid(year, counts), "Profile details"))
    full = hero(True) + f'<g transform="translate(0 {H_HERO_FULL+12})">{grid(year, counts)}</g>'
    write("profile.svg", svg(W, H_HERO_FULL + 12 + H_BODY, '<rect width="850" height="572" fill="#050102"/>' + full, CFG["name"]))
    print("Rendered", len(list(CARDS.glob("*.svg"))), "cards + profile.svg")


if __name__ == "__main__":
    main()