import json
#!/usr/bin/env python3
"""Builds felixbollen.com from content/*.json + static/ into public/.
Edit content through /admin (Decap CMS); Netlify runs this on every save."""
import os, re, json, shutil, html, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
ST = os.path.join(ROOT, "static")
VER = (os.environ.get("COMMIT_REF") or "dev")[:7]
MEDIA = os.environ.get("MEDIA_BASE") or ("https://felixbollen.github.io/felixbollen-site/static" if os.environ.get("NETLIFY") else "")
esc = lambda s: html.escape(str(s or ""))
br = lambda s: esc(s).replace("\n", "<br>")

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ST, OUT)
os.makedirs(OUT + "/admin", exist_ok=True)
for f in glob.glob(os.path.join(ROOT, "admin", "*")): shutil.copy(f, OUT + "/admin/")

HOME = json.load(open(os.path.join(ROOT, "content/home.json"), encoding="utf-8"))
P = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "content/projects/*.json"))]
P = [p for p in P if not p.get("hidden")]
def slugify(t): return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")
for p in P:
    p["slug"] = p.get("slug") or slugify(p["name"])
    p.setdefault("logo", ""); p.setdefault("background", "#ffffff"); p.setdefault("text_colour", "#0b0b0b"); p.setdefault("card", "#0b0b0b")
    p["background"] = p["background"] or "#ffffff"; p["text_colour"] = p["text_colour"] or "#0b0b0b"; p["card"] = p["card"] or "#0b0b0b"
    h = p.setdefault("hero", {}) or {}; p["hero"] = h
    if not h.get("type"):
        h["type"] = "video" if h.get("video") else "slides" if h.get("slides") else "vimeo" if h.get("vimeo_id") else "lottie" if h.get("animation") else "image"
    if h["type"] == "image" and not h.get("image"):
        imgs = [i["image"] for s in p.get("sections", []) for i in s.get("images", []) if i.get("image")]
        h["image"] = imgs[0] if imgs else ""
P.sort(key=lambda p: (float(p.get("order") or 99), p["name"]))

SEC = {"Branding": ("Branding", ""), "Marketing": ("Marketing", ""), "P.R.": ("P.R.", ""), "Conceptualisation": ("Conceptualisation", "Architecture & build"),
       "Website": ("Website", ""), "Photography & videography": ("Photography & videography", ""),
       "branding": ("Branding", ""), "marketing": ("Marketing", ""), "pr": ("P.R.", ""), "concept": ("Conceptualisation", "Architecture & build"),
       "website": ("Website", ""), "photo": ("Photography & videography", "")}

# ---------- logos ----------
def sym(path, sid):
    s = open(path, encoding="utf-8").read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    paths = re.findall(r'<path[^>]*?\sd="([^"]+)"', s)
    fr = re.search(r'fill-rule="(\w+)"', s); fr = fr.group(1) if fr else "nonzero"
    return vb, paths[0], f'<symbol id="{sid}" viewBox="{vb}">' + "".join(f'<path fill="currentColor" fill-rule="{fr}" d="{d}"/>' for d in paths) + "</symbol>"
syms = []
for k in sorted(set(p["logo"] for p in P if p["logo"])):
    f = f"{ST}/l/{k}.mono.svg"
    if os.path.exists(f): syms.append(sym(f, "l-" + k)[2])
fvb, fp, fs = sym(f"{ST}/l/fb-logo.svg", "fb"); syms.append(fs)
SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(syms) + "</svg>"
HASLOGO = lambda k: bool(k) and os.path.exists(f"{ST}/l/{k}.mono.svg")
HASCOL = lambda k: bool(k) and os.path.exists(f"{ST}/l/{k}-colour.webp")
mono = lambda k, lab="": f'<svg viewBox="0 0 10 10" role="img" aria-label="{esc(lab)}"><use href="#l-{k}"/></svg>' if HASLOGO(k) else f'<span class="lgt">{esc(lab)}</span>'
FBS = f'<svg viewBox="{fvb}" aria-hidden="true"><use href="#fb"/></svg>'
EMAIL = HOME.get("email", "felixbollen@gmail.com")

def head(title, desc, path, og="/v/gk-home.jpg", style="", extra="", ld="", ogimg="/og.jpg", lang="en-GB", alts=None, noindex=False, ogtype="website"):
    desc = re.sub(r"\s+", " ", str(desc or "")).strip()
    if len(desc) > 165: desc = desc[:160].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    url = "https://felixbollen.com" + path
    hl = "".join(f'<link rel="alternate" hreflang="{k}" href="https://felixbollen.com{v}">' for k, v in (alts or {}).items())
    return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="author" content="Felix Bollen">
<meta name="robots" content="{"noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"}">
<link rel="canonical" href="{url}">{hl}
<meta property="og:site_name" content="Felix Bollen"><meta property="og:locale" content="{lang.replace("-", "_")}"><meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="https://felixbollen.com{ogimg}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="https://felixbollen.com{ogimg}">
<meta name="theme-color" content="#ffffff"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="preload" href="/fonts/hanken-900.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/hanken-300.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?{VER}">{f"<style>:root{{{style}}}</style>" if style else ""}{extra}{ld}</head><body>{SPRITE}'''

def header(ov=False, lt=False):
    return f'''<header class="hd{' ov' if ov else ''}{' lt' if lt else ''}"><a class="br" href="/" aria-label="Felix Bollen, home">{FBS}Felix Bollen</a>
<nav><a href="/#work">Work</a><a class="hm" href="/#about">About</a><a href="/#contact">Contact</a></nav></header>'''

FOOT = f'''<footer class="ft"><div class="r"><a href="/" aria-label="Home">{FBS}</a><span>© 2026 Felix Bollen. <a href="/services/">Freelance graphic designer, art director & marketing consultant</a>, Berlin & London · <a href="/de/" hreflang="de">Deutsch</a></span>
<span><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a> · {"".join(f'<a href="{esc(u)}" rel="me noopener" target="_blank">LinkedIn</a> · ' for u in HOME.get("same_as", []) if "linkedin" in u)}<button id="imp">Imprint & privacy</button></span></div></footer>
<dialog id="impd"><h3>Imprint</h3><p><b>Felix Bollen</b><br>Felix Bollen Graphic Design<br>Richmond, London, United Kingdom<br>{esc(EMAIL)}</p>
<h3 style="margin-top:20px">Privacy</h3><p>With your consent, this site uses Google Analytics (Google Ireland Ltd.) to count visits anonymously: pages viewed, referrer, rough location and device type. IP addresses are shortened and nothing is used for advertising. Without consent, no analytics cookies are set. <a href="#" id="cset">Change cookie settings</a>. Fonts are hosted on this site. The Gleis//Garten page embeds a Vimeo video. Messages from the contact form are delivered by Netlify and only used to reply to you.</p>
<p>Dufte Berlin logo, animation and brand identity © Plusminus Studio. Gleis//Garten interior photographs © Stefan Joham. German Kraft photography in part from germankraft.com. TV clips © the respective broadcasters.</p><form method="dialog" style="display:block"><button>Close</button></form></dialog>
<script src="/consent.js?{VER}" defer></script><script src="/app.js?{VER}" defer></script></body></html>'''

GEO = {"London": (51.51, -0.13, "Europe/London"), "Hounslow, London": (51.47, -0.36, "Europe/London"), "Vienna": (48.21, 16.37, "Europe/Vienna"),
       "Berlin": (52.52, 13.40, "Europe/Berlin"), "Portland, USA": (45.52, -122.68, "America/Los_Angeles")}
TL0, TL1 = 2016, 2027
def factsheet(p):
    city = p.get("city") or ""; g = GEO.get(city)
    co = ""
    if g:
        la, lo, tz = g
        co = '<span class="co">%.2f° %s · %.2f° %s</span><span class="lt" data-tz="%s"></span>' % (abs(la), "N" if la >= 0 else "S", abs(lo), "E" if lo >= 0 else "W", tz)
    loc = '<div class="c loc"><dt>Based in</dt><dd><b>%s</b>%s</dd></div>' % (esc(city), co)
    yrs = p.get("years") or ""
    m = re.findall(r"\d{4}", yrs)
    if m:
        a = int(m[0]); now = "today" in yrs
        mo = re.search(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d{4}\s*$", yrs)
        b = 2026.92 if now else (int(m[-1]) + ("JanFebMarAprMayJunJulAugSepOctNovDec".index(mo.group(1)) // 3 + 1) / 12 if mo else int(m[-1]) + 1)
        ticks = "".join('<i style="--x:%.4f"%s></i>' % ((y - TL0) / (TL1 - TL0), ' data-y="%d"' % y if y in (TL0, TL1 - 1) else "") for y in range(TL0, TL1 + 1))
        tl = '<div class="tl%s" style="--a:%.4f;--b:%.4f" aria-hidden="true">%s<s></s></div>' % (" now" if now else "", (a - TL0) / (TL1 - TL0), (b - TL0) / (TL1 - TL0), ticks)
        yr = '<div class="c yr"><dt>Timeline</dt><dd><b>%s</b>%s</dd></div>' % (esc(yrs.replace("today", "now")), tl)
    else:
        yr = '<div class="c yr"><dt>Format</dt><dd><b>%s</b></dd></div>' % esc(p.get("kind"))
    dis = p.get("disciplines", [])
    tags = "".join('<li style="--d:%d"><sup>%02d</sup>%s</li>' % (k, k + 1, esc(d)) for k, d in enumerate(dis))
    aka = '<p class="aka">Also written %s</p>' % esc(", ".join(p["aka"][:4])) if p.get("aka_visible") and p.get("aka") else ""
    return ('<dl class="fs rv"><div class="role"><dt>Role</dt><dd>%s</dd></div>%s<div class="row">%s%s'
            '<div class="c dis"><dt>Disciplines</dt><dd><ul>%s</ul></dd></div></div></dl>') % (esc(p.get("role")), aka, loc, yr, tags)

GKGLASS = """<svg viewBox="0 0 220 320" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">
<defs><clipPath id="gkin"><path d="M45 22h96v232c0 6-4 9-9 9H54c-5 0-9-3-9-9z"/></clipPath></defs>
<g clip-path="url(#gkin)"><rect class="liq" x="40" y="22" width="110" height="250" fill="currentColor" stroke="none"/>
<g class="bub" stroke="none" fill="currentColor"><circle cx="60" cy="244" r="1.5"/><circle cx="124" cy="226" r="1.2"/><circle cx="72" cy="208" r="1.6"/><circle cx="128" cy="140" r="1.1"/><circle cx="56" cy="128" r="1.3"/><circle cx="108" cy="250" r="1.1"/></g>
<g class="foam"><rect x="40" y="16" width="110" height="44" fill="var(--bg)" stroke="none"/><path d="M45 60c10 2 20-2 31 0s21 2 32 0 22-2 33 0" stroke-width="1.6"/><g stroke-width=".9"><circle cx="54" cy="50" r="1.5"/><circle cx="135" cy="49" r="1.4"/><circle cx="50" cy="34" r="1"/><circle cx="137" cy="30" r="1.1"/><circle cx="62" cy="28" r=".9"/></g></g></g>
<path class="dome" d="M41 21c14-7 90-7 104 0" fill="var(--bg)"/>
<path d="M145 92c20-5 42-3 47 11 3 11 3 64 1 82-4 26-21 40-48 50"/>
<path d="M145 105c16-3 29-1 32 8 2 9 2 56 0 70-3 19-14 30-32 37"/>
<path d="M41 20v258c0 6 4 10 10 10h84c6 0 10-4 10-10V20"/>
<path d="M45 20v234" stroke-width="1" opacity=".45"/><path d="M141 20v234" stroke-width="1" opacity=".45"/>
<path d="M41 20h104" stroke-width="1.6"/>
<path d="M45 252c0 7 4 11 10 11h76c6 0 10-4 10-11" stroke-width="2"/>
<path d="M52 276h82" stroke-width="1" opacity=".45"/>
<svg x="58" y="54" width="70" height="47.9" viewBox="0 0 1600 1094"><path fill="currentColor" stroke="none" fill-rule="evenodd" d="M59.8,1093.0C40.2,1090.7 20.8,1078.7 10.6,1062.7C5.3,1054.4 2.2,1045.4 1.0,1034.8C0.2,1028.4 0.0,875.8 0.2,540.0L0.5,54.5L2.8,47.5C6.8,35.8 10.9,29.1 19.6,20.4C26.3,13.6 29.2,11.4 37.1,7.7C42.8,4.9 49.7,2.5 54.5,1.5C61.7,0.1 132.3,-0.0 804.0,0.2L1545.5,0.5L1553.5,3.3C1564.5,7.2 1573.8,12.9 1581.2,20.4C1588.6,27.9 1593.1,35.1 1596.8,45.2L1599.5,52.5L1599.8,543.3C1600.0,1090.1 1600.7,1041.0 1592.9,1057.0C1584.9,1073.3 1568.2,1086.5 1549.0,1091.7C1542.8,1093.4 1507.1,1093.5 804.5,1093.6C398.6,1093.7 63.5,1093.4 59.8,1093.0ZM1533.2,1047.3C1544.9,1041.8 1552.6,1031.9 1554.9,1019.5C1555.7,1015.3 1556.0,878.6 1556.0,544.4C1556.0,90.8 1555.9,75.0 1554.2,69.2C1550.7,58.2 1543.8,50.6 1532.3,45.2L1526.5,42.5L803.5,42.2C323.8,42.1 78.9,42.3 75.8,43.0C64.0,45.5 54.0,53.1 48.8,63.8L45.5,70.5L45.5,546.5L45.5,1022.5L48.3,1028.5C52.9,1038.3 60.6,1045.2 71.2,1049.0C76.4,1050.9 91.4,1050.9 801.5,1050.7L1526.5,1050.5L1533.2,1047.3ZM117.0,716.0L117.0,462.0L161.5,462.0L206.0,462.0L206.0,581.8L206.0,701.5L285.7,581.7L365.4,461.9L454.4,462.3C529.8,462.6 545.1,462.9 554.0,464.3C596.2,470.7 625.9,483.4 649.2,505.0C680.2,533.6 695.6,579.6 692.0,632.8C688.3,687.9 665.6,724.8 622.5,746.0C610.2,752.0 593.4,757.9 582.2,760.0C578.8,760.7 576.0,761.7 576.0,762.1C576.0,763.0 658.1,884.1 660.8,887.2C661.6,888.2 663.5,889.0 665.0,889.0C667.5,889.0 668.0,888.3 670.5,881.8C672.0,877.8 707.3,782.5 749.0,670.0C790.7,557.5 825.1,464.7 825.5,463.8C826.2,462.1 843.2,462.0 1162.6,462.0L1499.0,462.0L1499.0,502.5L1499.0,543.0L1428.0,543.0L1357.0,543.0L1357.0,756.5L1357.0,970.0L1313.0,970.0L1269.0,970.0L1269.0,756.5L1269.0,543.0L1116.9,543.0C995.6,543.0 964.9,543.3 965.2,544.2C965.5,544.9 976.2,574.0 989.1,608.7L1012.4,672.0L1081.0,672.2L1149.5,672.5L1149.5,713.0L1149.5,753.5L1096.1,753.8C1046.0,754.0 1042.8,754.1 1043.3,755.8C1043.5,756.7 1060.3,801.8 1080.5,856.0C1100.7,910.2 1118.5,958.0 1120.1,962.2L1122.9,970.0L1076.1,970.0L1029.3,970.0L955.0,769.4C901.6,625.6 880.4,569.3 879.8,570.6C879.4,571.7 845.8,661.8 805.1,771.0L731.2,969.5L670.8,969.7L610.5,970.0L541.2,869.1L472.0,768.2L472.0,728.6L472.0,689.0L498.3,689.0C524.9,689.0 536.7,688.1 547.5,685.4C582.5,676.4 602.0,652.2 602.2,617.5C602.4,589.1 588.2,566.1 562.5,553.4C543.2,543.9 533.3,542.8 466.5,543.2L414.5,543.5L390.0,580.0C376.5,600.1 351.3,637.7 333.8,663.7L302.2,710.8L389.1,840.1C436.9,911.2 476.0,969.5 476.0,969.7C476.0,969.9 452.7,970.0 424.2,970.0L372.5,970.0L289.5,844.6L206.5,719.2L206.2,844.6L206.0,970.0L161.5,970.0L117.0,970.0L117.0,716.0ZM208.0,344.5C207.2,344.3 203.1,343.6 199.0,343.0C156.4,336.1 121.7,304.6 110.2,262.2C107.8,253.1 107.6,251.1 107.6,231.0C107.6,210.9 107.8,208.9 110.2,199.8C113.3,188.5 119.0,175.9 125.0,166.9C130.5,158.7 142.6,146.2 151.0,140.0C174.0,123.0 204.7,114.9 235.0,117.9C263.5,120.8 284.3,129.9 302.9,147.6C311.0,155.3 324.9,173.4 323.7,174.6C323.0,175.4 256.7,200.0 255.4,200.0C254.8,200.0 253.1,198.3 251.6,196.1C245.8,187.7 235.6,183.0 223.5,183.0C200.3,183.0 186.0,201.5 186.0,231.5C186.0,259.3 198.0,276.4 219.4,279.0C235.4,280.9 249.0,274.9 251.5,264.7L252.2,262.0L235.4,261.8L218.5,261.5L218.2,236.2L218.0,211.0L277.9,211.0L337.8,211.0L338.4,213.2C340.5,221.0 337.9,251.8 334.0,265.8C329.4,282.5 319.6,298.5 305.5,312.5C289.6,328.5 273.1,337.3 249.5,342.6C243.1,344.0 211.9,345.5 208.0,344.5ZM357.2,230.8L357.5,122.5L430.2,122.2L503.0,122.0L503.0,151.5L503.0,181.0L468.5,181.0L434.0,181.0L434.0,191.5L434.0,202.0L465.0,202.0L496.0,202.0L496.0,230.0L496.0,258.0L465.0,258.0L434.0,258.0L434.0,269.0L434.0,280.0L469.0,280.0L504.0,280.0L504.0,309.5L504.0,339.0L430.5,339.0L357.0,339.0L357.2,230.8ZM525.0,230.4L525.0,121.9L583.8,122.3C645.2,122.7 649.3,123.0 663.2,127.5C675.3,131.5 683.3,136.2 691.6,144.5C705.1,157.8 710.3,171.7 710.4,194.5C710.4,213.8 706.2,226.6 696.2,237.2C690.5,243.3 685.0,246.6 676.0,249.4L669.2,251.5L697.6,294.8C713.2,318.6 726.0,338.3 726.0,338.5C726.0,338.8 706.5,339.0 682.6,339.0L639.2,339.0L621.6,305.7C611.9,287.4 603.3,271.5 602.5,270.4C601.2,268.7 601.1,272.6 601.0,303.8L601.0,339.0L563.0,339.0L525.0,339.0L525.0,230.4ZM733.0,338.6C733.0,337.8 769.0,126.6 769.5,124.2L770.0,122.0L810.3,122.2L850.5,122.5L859.7,154.5C870.6,192.3 876.3,214.7 878.6,228.8C879.6,234.4 880.6,238.7 881.0,238.3C881.3,237.9 882.4,232.6 883.4,226.7C886.1,210.5 889.8,196.2 901.6,157.2L912.3,122.0L952.7,122.0C974.9,122.0 993.0,122.3 993.0,122.7C993.0,123.4 1025.8,331.0 1026.6,335.8L1027.2,339.0L988.9,338.8L950.5,338.5L947.3,309.5C944.6,284.7 941.2,252.7 938.4,223.0L937.7,215.5L936.3,223.1C934.4,234.1 931.9,243.3 916.9,293.8L903.5,339.0L880.0,338.8L856.5,338.5L843.8,296.0C830.3,251.1 823.0,223.8 823.0,218.7C823.0,217.1 822.7,215.9 822.4,216.2C822.1,216.6 821.0,226.9 819.9,239.2C818.8,251.4 816.0,278.8 813.7,300.0L809.5,338.5L771.2,338.8C750.2,338.9 733.0,338.8 733.0,338.6ZM1036.3,330.2C1038.1,325.4 1055.5,276.7 1075.0,222.0L1110.5,122.5L1153.4,122.2C1177.1,122.1 1196.7,122.3 1197.2,122.8C1197.8,123.4 1273.0,337.5 1273.0,338.6C1273.0,338.8 1254.2,339.0 1231.2,339.0L1189.5,339.0L1186.0,325.5L1182.6,312.0L1153.1,312.2L1123.6,312.5L1121.0,323.0C1119.5,328.8 1118.0,334.7 1117.7,336.2L1117.0,339.0L1075.1,339.0L1033.2,339.0L1036.3,330.2ZM1282.0,230.5L1282.0,122.0L1320.2,122.0L1358.5,122.0L1391.9,178.5C1410.3,209.5 1425.5,234.8 1425.6,234.7C1425.7,234.6 1425.3,231.3 1424.8,227.5C1424.3,223.7 1423.8,198.4 1423.7,171.5L1423.5,122.5L1461.2,122.2L1499.0,122.0L1499.0,230.5L1499.0,339.0L1460.2,339.0L1421.4,339.0L1388.5,283.5C1370.4,253.0 1355.5,228.2 1355.3,228.4C1355.1,228.5 1355.4,232.0 1356.0,236.1C1356.5,240.2 1357.0,265.0 1357.0,291.2L1357.0,339.0L1319.5,339.0L1282.0,339.0L1282.0,230.5ZM1168.6,258.2C1168.3,257.3 1166.0,248.8 1163.5,239.5C1157.9,218.4 1155.0,204.7 1154.3,195.2C1153.7,187.7 1152.0,185.2 1152.0,191.8C1152.0,198.6 1148.1,218.0 1142.5,238.9C1139.5,250.1 1137.0,259.4 1137.0,259.6C1137.0,259.8 1144.2,260.0 1153.1,260.0C1167.9,260.0 1169.1,259.9 1168.6,258.2ZM625.7,218.1C634.3,213.7 638.2,204.9 636.0,194.5C633.6,183.0 625.6,178.0 609.3,178.0L601.0,178.0L601.0,198.8C601.0,210.3 601.3,220.0 601.8,220.4C602.2,220.9 606.8,221.0 612.1,220.7C619.0,220.3 622.8,219.6 625.7,218.1Z"/></svg>
<svg x="74" y="148" width="38" height="38" viewBox="0 0 600 600"><path fill="currentColor" stroke="none" fill-rule="evenodd" d="M274.5 598.9C202.7 592.2 138.1 562.1 88.0 512.0C54.7 478.7 30.4 439.3 15.5 394.5C-13.7 306.7 -1.0 211.4 50.3 134.0C80.9 87.7 126.3 49.3 177.0 26.4C244.9 -4.1 322.8 -8.2 393.0 15.0C486.7 45.9 558.7 119.5 587.0 213.3C596.0 243.2 599.4 266.6 599.4 300.0C599.4 326.2 598.2 338.5 593.5 361.5C582.0 417.5 553.5 470.2 512.5 511.4C455.4 568.7 378.0 600.6 298.0 599.9C290.0 599.8 279.4 599.4 274.5 598.9ZM319.9 589.0C371.8 585.0 417.6 569.5 460.3 541.3C492.3 520.2 525.3 486.3 545.8 453.4C594.8 374.8 603.2 276.8 568.4 191.0C553.9 155.4 533.3 124.3 505.5 96.4C497.3 88.0 485.9 77.6 480.3 73.2C402.9 12.2 301.5 -5.8 208.7 25.1C57.0 75.5 -25.3 239.7 25.1 391.3C47.6 459.1 94.4 516.2 156.7 551.7C206.0 580.0 264.2 593.2 319.9 589.0ZM267.4 570.4C142.6 555.3 44.1 456.4 29.5 331.4C27.6 314.9 27.6 285.1 29.5 268.6C43.2 151.7 130.6 56.5 245.9 33.0C279.1 26.3 321.3 26.3 354.3 33.1C456.2 54.1 538.1 131.8 563.5 231.5C573.1 269.0 574.7 308.1 568.4 346.0C548.6 464.2 451.2 556.5 331.3 570.5C315.6 572.3 282.8 572.3 267.4 570.4ZM330.4 565.5C378.4 559.9 421.5 542.6 460.9 513.3C476.1 502.0 502.0 476.1 513.3 460.9C548.9 413.2 567.0 358.8 567.0 300.0C567.0 241.2 548.9 186.8 513.3 139.1C502.0 123.9 476.1 98.0 460.9 86.7C421.2 57.1 378.3 40.1 329.2 34.4C312.4 32.4 277.0 33.0 261.0 35.4C208.0 43.6 158.3 67.3 120.0 102.7C80.1 139.6 54.0 183.1 41.0 234.5C34.7 259.4 33.5 269.7 33.5 300.0C33.5 330.3 34.7 340.6 41.0 365.5C53.2 413.7 75.5 452.6 111.4 488.6C157.4 534.5 207.9 558.3 276.5 566.3C285.2 567.4 318.9 566.8 330.4 565.5ZM168.0 421.0C168.0 409.0 168.1 408.0 169.8 408.0C171.1 408.0 172.1 409.2 172.9 412.2C173.6 414.6 174.8 417.6 175.5 418.9C176.7 421.2 176.8 421.0 179.1 414.6C180.8 409.9 182.0 408.0 183.2 408.0C184.8 408.0 185.0 409.3 185.0 421.0C185.0 433.3 184.9 434.0 183.0 434.0C181.2 434.0 181.0 433.3 180.9 428.2L180.8 422.5L179.4 426.0C178.6 427.9 177.6 430.4 177.1 431.5C176.5 433.1 176.0 432.5 174.4 428.0L172.5 422.5L172.2 428.2C171.9 433.2 171.6 434.0 170.0 434.0C168.1 434.0 168.0 433.2 168.0 421.0ZM189.0 421.0L189.0 408.0L195.0 408.0C200.3 408.0 201.0 408.2 201.0 410.0C201.0 411.7 200.3 412.0 197.0 412.0C193.1 412.0 193.0 412.1 193.0 415.5C193.0 418.9 193.1 419.0 197.0 419.0C200.3 419.0 201.0 419.3 201.0 421.0C201.0 422.7 200.3 423.0 197.0 423.0C193.1 423.0 193.0 423.1 193.0 426.5C193.0 429.9 193.1 430.0 197.0 430.0C200.3 430.0 201.0 430.3 201.0 432.0C201.0 433.8 200.3 434.0 195.0 434.0L189.0 434.0L189.0 421.0ZM212.0 423.0L212.0 412.0L208.5 412.0C205.7 412.0 205.0 411.6 205.0 410.0C205.0 408.2 205.7 408.0 213.5 408.0C221.3 408.0 222.0 408.2 222.0 410.0C222.0 411.6 221.3 412.0 219.0 412.0L216.0 412.0L216.0 423.0C216.0 433.3 215.9 434.0 214.0 434.0C212.1 434.0 212.0 433.3 212.0 423.0ZM226.0 421.0L226.0 408.0L229.9 408.0C237.8 408.0 242.2 415.5 238.2 422.3C236.3 425.6 236.3 425.7 238.1 429.1C240.4 433.4 240.4 434.0 238.2 434.0C237.2 434.0 235.6 432.5 234.6 430.5C233.5 428.6 232.1 427.0 231.3 427.0C230.5 427.0 230.0 428.2 230.0 430.5C230.0 433.3 229.6 434.0 228.0 434.0C226.1 434.0 226.0 433.3 226.0 421.0ZM252.3 432.5C242.9 428.4 242.8 414.2 252.1 409.4C261.8 404.4 273.8 413.6 271.0 423.9C268.8 432.1 260.3 436.0 252.3 432.5ZM276.0 421.0L276.0 408.0L279.6 408.0C284.6 408.0 289.0 412.5 289.0 417.5C289.0 420.2 288.2 421.9 286.1 424.1C284.5 425.7 282.4 427.0 281.6 427.0C280.4 427.0 280.0 428.0 280.0 430.5C280.0 433.3 279.6 434.0 278.0 434.0C276.1 434.0 276.0 433.3 276.0 421.0ZM300.5 432.2C294.8 428.7 292.5 423.5 294.1 417.7C297.1 406.8 312.2 404.7 318.0 414.3C324.9 425.6 311.7 439.0 300.5 432.2ZM324.0 421.0C324.0 408.7 324.1 408.0 326.0 408.0C327.9 408.0 328.0 408.7 328.0 419.0L328.0 430.0L332.0 430.0C335.3 430.0 336.0 430.3 336.0 432.0C336.0 433.8 335.3 434.0 330.0 434.0L324.0 434.0L324.0 421.0ZM341.0 421.0C341.0 409.6 341.2 407.9 342.6 408.2C343.9 408.4 344.1 410.4 344.1 421.0C344.1 431.6 343.9 433.6 342.6 433.8C341.2 434.1 341.0 432.4 341.0 421.0ZM355.0 423.0L355.0 412.0L352.0 412.0C349.7 412.0 349.0 411.6 349.0 410.0C349.0 408.2 349.7 408.0 357.5 408.0C365.3 408.0 366.0 408.2 366.0 410.0C366.0 411.6 365.3 412.0 362.5 412.0L359.0 412.0L359.0 423.0C359.0 433.3 358.9 434.0 357.0 434.0C355.1 434.0 355.0 433.3 355.0 423.0ZM365.0 432.9C365.0 432.3 366.5 426.5 368.2 419.9C371.3 408.7 373.1 405.6 374.4 409.8C374.7 410.7 376.1 415.8 377.5 421.0C378.9 426.2 380.3 431.3 380.6 432.2C381.4 434.8 377.3 434.6 376.5 432.0C376.0 430.5 375.0 430.0 372.4 430.0C369.7 430.0 369.0 430.4 369.0 432.0C369.0 433.3 368.3 434.0 367.0 434.0C365.9 434.0 365.0 433.5 365.0 432.9ZM385.0 421.0C385.0 408.8 385.1 408.0 386.9 408.0C388.3 408.0 390.0 410.1 392.7 415.1L396.5 422.2L396.8 415.1C397.1 408.8 397.3 408.0 399.0 408.0C400.9 408.0 401.0 408.8 401.0 421.0C401.0 436.8 400.1 437.5 393.8 426.2L389.5 418.5L389.2 426.2C388.9 433.2 388.7 434.0 387.0 434.0C385.1 434.0 385.0 433.2 385.0 421.0ZM412.5 432.2C406.8 428.7 404.5 423.5 406.1 417.7C409.1 406.8 424.2 404.7 430.0 414.3C436.9 425.6 423.7 439.0 412.5 432.2ZM263.9 427.4C266.3 425.4 267.0 424.0 267.0 421.2C266.9 412.6 257.9 409.0 251.8 415.0C249.2 417.7 248.8 418.6 249.3 421.8C250.5 429.4 258.1 432.3 263.9 427.4ZM312.5 427.8C314.0 426.4 315.3 424.0 315.7 421.8C316.2 418.6 315.8 417.7 313.2 415.0C307.1 409.0 298.1 412.6 298.0 421.2C298.0 428.4 307.0 432.5 312.5 427.8ZM424.5 427.8C426.0 426.4 427.3 424.0 427.7 421.8C428.2 418.6 427.8 417.7 425.2 415.0C419.1 409.0 410.1 412.6 410.0 421.2C410.0 428.4 419.0 432.5 424.5 427.8ZM374.0 423.1C374.0 421.4 373.6 419.8 373.0 419.5C372.4 419.2 372.0 419.5 372.0 420.2C372.0 420.9 371.7 422.5 371.4 423.8C370.9 425.4 371.2 426.0 372.4 426.0C373.5 426.0 374.0 425.1 374.0 423.1ZM234.2 421.3C236.4 419.3 236.5 415.7 234.4 413.6C231.3 410.5 230.0 411.6 230.0 417.5C230.0 423.4 231.0 424.3 234.2 421.3ZM283.4 421.7C286.7 419.3 285.1 412.0 281.4 412.0C280.4 412.0 280.0 413.5 280.0 417.5C280.0 423.3 280.5 423.8 283.4 421.7ZM136.0 280.5L136.0 160.0L151.4 160.0L166.8 160.0L167.8 162.8C175.1 183.3 213.4 286.7 213.9 287.2C214.3 287.7 225.1 259.2 238.0 224.0L261.5 160.0L276.8 160.0L292.0 160.0L292.0 280.5L292.0 401.0L273.5 401.0L255.0 401.0L254.8 344.0L254.5 287.0L234.5 340.4C223.5 369.8 214.2 393.6 213.9 393.2C213.6 392.8 204.3 368.3 193.4 338.6L173.5 284.8L173.2 342.9L173.0 401.0L154.5 401.0L136.0 401.0L136.0 280.5ZM308.0 280.5L308.0 159.9L323.2 160.2L338.4 160.5L361.9 224.7C374.9 260.0 385.8 288.3 386.1 287.7C386.6 286.8 427.4 176.1 432.2 162.8L433.2 160.0L448.6 160.0L464.0 160.0L464.0 280.5L464.0 401.0L445.5 401.0L427.0 401.0L426.8 343.4L426.5 285.9L406.6 339.2C395.7 368.5 386.4 392.8 386.0 393.3C385.7 393.7 376.2 369.2 364.9 338.8L344.5 283.6L344.2 342.3L344.0 401.0L326.0 401.0L308.0 401.0L308.0 280.5ZM231.0 141.0C231.0 129.9 231.2 128.0 232.6 128.0C233.4 128.0 234.8 129.7 235.6 131.8C236.4 133.8 237.6 136.8 238.4 138.4L239.7 141.4L242.0 134.7C243.7 129.8 244.8 128.0 246.2 128.0C247.8 128.0 248.0 129.1 248.0 141.0C248.0 153.2 247.9 154.0 246.0 154.0C244.4 154.0 244.1 153.2 243.8 148.2L243.5 142.5L241.4 148.0L239.3 153.4L237.4 148.0L235.5 142.5L235.2 148.2C234.9 153.2 234.6 154.0 233.0 154.0C231.1 154.0 231.0 153.2 231.0 141.0ZM252.0 141.0L252.0 128.0L258.0 128.0C263.3 128.0 264.0 128.2 264.0 130.0C264.0 131.7 263.3 132.0 260.0 132.0C256.1 132.0 256.0 132.1 256.0 135.5C256.0 138.9 256.1 139.0 260.0 139.0C263.3 139.0 264.0 139.3 264.0 141.0C264.0 142.7 263.3 143.0 260.0 143.0C256.1 143.0 256.0 143.1 256.0 146.5C256.0 149.9 256.1 150.0 260.0 150.0C263.3 150.0 264.0 150.3 264.0 152.0C264.0 153.8 263.3 154.0 258.0 154.0L252.0 154.0L252.0 141.0ZM268.0 141.0L268.0 128.0L271.9 128.0C279.8 128.0 284.2 135.5 280.2 142.3C278.3 145.6 278.3 145.7 280.1 149.1C282.4 153.4 282.4 154.0 280.2 154.0C279.1 154.0 277.5 152.6 276.4 150.5C275.4 148.6 274.0 147.0 273.3 147.0C272.5 147.0 272.0 148.3 272.0 150.5C272.0 153.3 271.6 154.0 270.0 154.0C268.1 154.0 268.0 153.3 268.0 141.0ZM293.3 152.1C281.9 145.0 287.5 127.1 300.8 128.2C303.7 128.4 304.6 129.0 304.8 130.7C305.1 132.6 304.8 132.8 301.1 132.3C297.6 131.8 296.7 132.1 294.0 134.8C289.9 138.9 289.9 143.1 294.0 147.2C296.7 149.9 297.6 150.2 301.1 149.7C304.8 149.2 305.1 149.4 304.8 151.3C304.4 154.4 297.7 154.8 293.3 152.1ZM312.8 141.0C316.6 127.0 318.2 125.1 320.0 132.2C320.6 134.6 322.2 140.4 323.5 145.2C325.8 153.9 325.8 154.0 323.8 154.0C322.7 154.0 321.6 153.2 321.3 152.0C320.9 150.5 319.9 150.0 317.4 150.0C314.7 150.0 314.0 150.4 314.0 152.0C314.0 153.4 313.3 154.0 311.7 154.0L309.3 154.0L312.8 141.0ZM331.0 143.0L331.0 132.0L327.5 132.0C324.7 132.0 324.0 131.6 324.0 130.0C324.0 128.2 324.7 128.0 332.5 128.0C340.3 128.0 341.0 128.2 341.0 130.0C341.0 131.6 340.3 132.0 338.0 132.0L335.0 132.0L335.0 143.0C335.0 153.3 334.9 154.0 333.0 154.0C331.1 154.0 331.0 153.3 331.0 143.0ZM349.4 152.4C346.0 150.7 342.0 144.5 342.0 140.8C342.0 137.1 345.4 131.8 349.1 129.8C356.0 126.1 364.7 128.8 367.6 135.5C369.5 140.1 369.4 142.8 367.2 146.9C363.8 153.2 355.9 155.6 349.4 152.4ZM360.6 148.5C368.0 143.4 364.3 132.0 355.2 132.0C346.4 132.0 343.7 144.6 351.5 148.8C354.3 150.4 358.2 150.3 360.6 148.5ZM319.0 143.8C319.0 142.5 318.6 140.9 318.1 140.2C317.5 139.2 317.1 139.4 316.7 141.2C315.7 144.8 315.9 146.0 317.5 146.0C318.4 146.0 319.0 145.1 319.0 143.8ZM276.2 141.3C278.4 139.3 278.5 135.7 276.4 133.6C273.3 130.5 272.0 131.6 272.0 137.5C272.0 143.4 273.0 144.3 276.2 141.3Z"/></svg>
</svg>"""

def brewstats(b):
    L, malt, hops, rec, y0, y1 = b["litres"], b["malt_kg"], b["hops_kg"], b["recipes"], b["years_from"], b["years_to"]
    pints = L / 0.568
    dots = "".join('<i style="--i:%d"></i>' % k for k in range(rec))
    yrs = "".join('<li style="--i:%d"><span>%s</span></li>' % (k, "’%02d" % (y % 100)) for k, y in enumerate(range(y0, y1 + 1)))
    HERD = "".join('<svg style="--i:%d"><use href="#eleph"/></svg>' % k for k in range(round(malt / 6000)))
    GLASS = GKGLASS
    nc = hops / 1500
    CARS = "".join('<svg class="car" style="--i:%d;--f:%.1f%%"><use href="#gkcar" class="co"/><use href="#gkcar" class="cf"/></svg>' % (k, min(1, nc - k) * 100) for k in range(int(nc) + (1 if nc % 1 else 0)))
    return f"""<section class="blk gks" data-gks><span class="lbl">In numbers</span><h2 class="big rv">{br(b.get("heading"))}</h2>
<div class="gkg">
<div class="gkc beer"><div class="glass" aria-hidden="true">{GLASS}</div>
<div><b class="num" data-to="{L/1e6}" data-dec="1" data-suf="m">0</b><span class="u">litres of beer brewed</span><span class="sm">≈ {pints/1e6:.1f} million pints</span></div></div>
<div class="gkc ing"><svg width="0" height="0" style="position:absolute"><defs><symbol id="eleph" viewBox="0 0 100 72"><g class="eb"><ellipse cx="62" cy="35" rx="29" ry="20"/><circle cx="30" cy="27" r="14"/><path d="M18 30c-3 8-4 18-3 26 0 4-2 6-5 6-2 0-3 2-1 3 5 1 11-2 12-8 1-7 1-15 4-21z"/><path d="M38 44h11l1 24h-11zM53 47h9l1 21h-10zM74 47h9l1 21h-10zM84 42h7l1 26h-9z"/><path d="M90 30c3 3 5 8 5 13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></g><path class="ear" d="M33 16c9-3 17 3 17 13s-6 15-13 14c-5-1-6-6-6-11"/><circle class="eye" cx="25" cy="24" r="1.6"/><path class="tusk" d="M22 36c-3 2-6 2-8 1"/></symbol><symbol id="gkcar" viewBox="0 0 120 52"><path d="M6 38V30c0-4 3-7 7-8l14-3 14-11c3-2 6-3 10-3h26c4 0 7 1 10 4l12 12 11 2c4 1 6 4 6 8v7c0 2-2 4-4 4h-6a12 12 0 0 0-24 0H39a12 12 0 0 0-24 0h-5c-2 0-4-2-4-4z"/><path class="win" fill="var(--bg)" d="M33 20l11-9c2-1 4-2 7-2h10v11zM65 9h11c3 0 5 1 7 3l8 8H65z"/><circle cx="27" cy="42" r="9"/><circle cx="91" cy="42" r="9"/><circle class="hub" fill="var(--bg)" cx="27" cy="42" r="3.5"/><circle class="hub" fill="var(--bg)" cx="91" cy="42" r="3.5"/></symbol></defs></svg>
<span class="u">Ingredients, by weight</span>
<div class="ele"><div class="eh"><b class="num" data-to="{malt}" data-sep="1">0</b><span>kg of malt ≈ <b>{malt/6000:.0f}</b> elephants</span></div><div class="herd">{HERD}</div></div>
<div class="ele hop"><div class="eh"><b class="num" data-to="{hops}" data-sep="1">0</b><span>kg of hops ≈ <b>{hops/1500:.1f}</b> family cars</span></div><div class="cars">{CARS}</div></div>
<span class="sm">An adult elephant weighs around 6 tonnes, a family car around 1.5.</span></div>
<div class="gkc rec"><div class="top"><b class="num" data-to="{rec}">0</b><span class="u">recipes</span></div><div class="dots" aria-hidden="true">{dots}</div></div>
<div class="gkc yrs"><div class="top"><b class="num" data-to="{y1 - y0}">0</b><span class="u">years and going</span></div><ol aria-hidden="true">{yrs}</ol></div>
</div></section>"""

def pills(items):
    return "".join('<li style="--i:%d">%s</li>' % (k, esc(x)) for k, x in enumerate(items))

def stats(st):
    st = [s for s in (st or []) if s.get("figure")]
    return '<div class="stats">' + "".join(f'<div><b>{esc(s["figure"])}</b><span>{esc(s.get("label"))}</span></div>' for s in st) + "</div>" if st else ""

def gfig(i):
    cap = i.get("caption") or ""; c = (" c" if i.get("cutout") else "") + (" b" if i.get("bare") else ""); src = esc(i["image"])
    th = esc(i.get("thumb") or i["image"]); ty = ' data-type="scroll"' if i.get("scroll") else ""
    if i.get("scroll"): c += " nl"
    return f'<a href="{src}" data-lb{ty} data-cap="{esc(cap)}"><figure><div class="t{c}"><img data-src="{th}" alt="{esc(cap)}"></div><figcaption>{esc(cap)}</figcaption></figure></a>'

def vfig(v):
    cap = v.get("caption") or ""; poster = v.get("poster") or ""
    th = f'<img data-src="{esc(poster)}" alt="{esc(cap)}">' if poster else f'<video muted playsinline preload="metadata" src="{esc(v["video"])}#t=0.5"></video>'
    return f'<a href="{esc(v["video"])}" data-lb data-type="video" data-cap="{esc(cap)}"><figure><div class="t">{th}</div><figcaption>▶ {esc(cap)}</figcaption></figure></a>'

def tvlink(t):
    cap = "%s: %s" % (t.get("channel") or "", t.get("title") or "")
    if t.get("youtube"):
        return '<a hidden href="https://www.youtube.com/watch?v=%s" data-lb data-type="youtube" data-yt="%s" data-cap="%s"></a>' % (esc(t["youtube"]), esc(t["youtube"]), esc(cap))
    return '<a hidden href="%s" data-lb data-type="video" data-cap="%s"></a>' % (esc(t.get("video")), esc(cap))

def navlogo(w):
    m = '<span class="m">%s</span>' % (mono(w["logo"], w["name"]) if HASLOGO(w["logo"]) else '<span class="lgt">%s</span>' % esc(w.get("card_name") or w["name"]))
    c = '<img class="c" src="/l/%s-colour.webp" alt="" loading="lazy">' % w["logo"] if HASCOL(w["logo"]) else ""
    return m + c
def cardcol(p):
    return '<img class="col" src="/l/%s-colour.webp" alt="" loading="lazy">' % p["logo"] if HASCOL(p["logo"]) else ""

# ---------- home ----------
cards = []
for i, p in enumerate(P):
    cards.append(f'''<a class="vc rv" href="/work/{p['slug']}/" style="--cb:{esc(p['card'])};--cf:{esc(p['text_colour'])};transition-delay:{(i%3)*70}ms"><span class="ix">{i+1:02d}</span>
<div class="lg">{mono(p['logo'], p.get('card_name') or p['name'])}{cardcol(p)}</div><div class="meta"><b>{esc(p['name'])}</b><span>{esc(p['city'])}</span></div></a>''')
disc = "".join(f'<div class="rv"><span class="lbl mute">{n+1:02d}</span><h3>{esc(d["title"])}</h3><p>{esc(d["text"])}</p><ul>{"".join(f"<li>{esc(x)}</li>" for x in d.get("items", []))}</ul></div>' for n, d in enumerate(HOME["disciplines"]))
nums = "".join(f'<div><b>{esc(n["figure"])}</b><span>{esc(n["label"])}</span></div>' for n in HOME.get("numbers", []))
also = "".join(f'<li><b>{esc(a["name"])}</b><span>{esc(a["text"])}</span><em>{esc(a.get("tag"))}</em></li>' for a in HOME.get("also", []))
abt = "".join(f"<p>{esc(x)}</p>" for x in HOME.get("about", []))
dets = "".join(f'<div><dt class="lbl">{esc(d["label"])}</dt><dd>{esc(d["value"])}</dd></div>' for d in HOME.get("details", []))
dl = "".join(f'<li><details><summary>{esc(d["title"])}<span></span></summary><div class="dd"><p>{esc(d["text"])}</p><ul>{pills(d.get("items", []))}</ul></div></details></li>' for n, d in enumerate(HOME["disciplines"]))
opts = "".join(f"<option>{esc(d['title'])}</option>" for d in HOME["disciplines"]) + "<option>All of the above</option>"
IMAP = f'<script type="importmap">{{"imports":{{"three":"/js/three.module.min.js"}}}}</script><script type="module" src="/home3d.js?{VER}"></script>'
ACCJS = "<script>(function(){var h=document.querySelector('.hero'),t=h.querySelector('.tx');\nfunction pin(){h.classList.remove('pin');t.style.marginTop='';if(innerWidth<=860)return;var a=t.getBoundingClientRect().top;h.classList.add('pin');var b=t.getBoundingClientRect().top;t.style.marginTop=Math.max(0,a-b)+'px'}\naddEventListener('load',pin);var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){if(!h.querySelector('details[open]'))pin()},150)});\nvar M=matchMedia('(prefers-reduced-motion:reduce)').matches;\nh.querySelectorAll('.dsc details').forEach(function(d){var s=d.querySelector('summary'),c=d.querySelector('.dd');\ns.addEventListener('click',function(e){e.preventDefault();if(d._a)d._a.cancel();\nif(!d.open){d.open=true;var H=c.scrollHeight;if(M)return;d._a=c.animate([{height:'0px',opacity:0},{height:H+'px',opacity:1}],{duration:520,easing:'cubic-bezier(.22,.61,.36,1)'})}\nelse{var H=c.offsetHeight;if(M){d.open=false;return}d.classList.add('cl');d._a=c.animate([{height:H+'px',opacity:1},{height:'0px',opacity:0}],{duration:420,easing:'cubic-bezier(.22,.61,.36,1)'});d._a.onfinish=function(){d.open=false;d.classList.remove('cl');d._a=null}}})})})();</script>"
home = head(HOME.get("seo_title") or HOME["title"], HOME.get("seo_description") or HOME["description"], "/", extra=IMAP, ld=seo.home_ld(HOME, P, MEDIA, [x for f_ in sorted(glob.glob(os.path.join(ROOT, "content/press-*.json"))) for x in json.load(open(f_, encoding="utf-8")).get("items", [])]), alts={"en": "/", "de": "/de/", "x-default": "/"}) + header() + f'''
<main id="top">
<section class="hero"><div class="mark"><div class="stk"><svg class="main" viewBox="{fvb}" aria-hidden="true"><path fill-rule="evenodd" d="{fp}"/></svg></div><button class="gyro" type="button">Tap to move with your phone</button></div>
<div class="tx rv"><h1>{"<br>".join(esc(w) for w in HOME["name"].split(" ", 1))}</h1><p>{esc(HOME["intro"])}</p><ul class="dsc">{dl}</ul><a class="scroll lbl mute" href="#work">Scroll<i aria-hidden="true"></i></a></div>{ACCJS}</section>
<section class="sec" id="work"><div class="sh rv"><h2>Selected works</h2><span class="lbl mute">{len(P):02d}</span></div><div class="vg">{"".join(cards)}</div></section>
{f'<section class="sec"><div class="sh rv"><h2>In numbers</h2></div><div class="nm rv">{nums}</div></section>' if nums else ""}
{f'<section class="sec al"><div class="sh rv"><h2>Also</h2></div><ul class="rv">{also}</ul></section>' if also else ""}
<section class="sec" id="about"><div class="sh rv"><h2>About</h2></div><div class="ab">
<div class="abl"><h3 class="rv">{br(HOME.get("about_heading"))}</h3>{('<figure class="abp rv"><img src="%s" alt="%s" loading="lazy"></figure>' % (esc(HOME["about_image"]), esc(HOME.get("about_image_alt")))) if HOME.get("about_image") else ""}</div><div class="rv">{abt}<dl>{dets}</dl></div></div></section>
<section class="ct" id="contact"><h2 class="rv">{br(HOME.get("contact_heading"))}</h2>
<div class="cg"><div class="rv"><span class="lbl mute">Write to me</span><br><br><a class="ml" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>
<p>{esc(HOME.get("contact_text"))}</p><p><a class="ml2" href="/services/">Services &amp; how I work →</a></p></div>
<div class="rv"><form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot" id="cf"><input type="hidden" name="form-name" value="contact"><p class="hp"><label>Leave empty <input name="bot"></label></p>
<div class="fr"><div><label class="lbl" for="n">Name</label><input id="n" name="name" required></div><div><label class="lbl" for="e">Email</label><input id="e" type="email" name="email" required></div></div>
<div><label class="lbl" for="t">Interested in</label><select id="t" name="topic">{opts}</select></div>
<div><label class="lbl" for="m">Project</label><textarea id="m" name="message" required></textarea></div>
<button class="bt" type="submit">Send message →</button></form><p class="ty">Thank you. I'll be in touch shortly.</p></div></div></section>
</main>''' + FOOT
open(OUT + "/index.html", "w", encoding="utf-8").write(home)


def fest_block(s):
    if not s.get("fest_heading"): return ""
    v = s.get("fest_video") or {}; r = s.get("fest_report") or {}; ch = s.get("fest_chart") or {}
    uid = "rep-" + slugify(s["fest_heading"])
    fs = "".join('<div><b>%s</b><span>%s</span></div>' % (esc(x["figure"]), esc(x["label"])) for x in s.get("fest_stats", []))
    vid = ('<div class="fv"><video autoplay muted loop playsinline preload="metadata" poster="%s" src="%s"></video><button type="button" class="snd" aria-label="Sound on">Sound on</button></div>' % (esc(v.get("poster")), esc(v["video"]))) if v.get("video") else ""
    bars = ch.get("bars", []); mx = max([b.get("value") or 0 for b in bars] or [1])
    chart = ('<div class="fchart"><span class="lbl">%s</span><div class="fb">%s</div><p class="fn">%s</p></div>' % (esc(ch.get("title")), "".join(
        '<div class="bar" style="--h:%.1f%%"><em>%s</em><i></i><b>%s</b><small>%s</small></div>' % (100 * (b.get("value") or 0) / mx, esc(b.get("text")), esc(b.get("label")), esc(b.get("sub"))) for b in bars), esc(ch.get("note")))) if bars else ""
    rep = ('<figure class="frep"><img data-src="%s" alt="%s"></figure>' % (esc(r["image"]), esc(r.get("caption")))) if r.get("image") else ""
    dl = ('<a class="fdl" href="%s" target="_blank" rel="noopener">Download PDF ↓</a>' % esc(r["pdf"])) if r.get("pdf") else ""
    more = ('<button type="button" class="fmore" data-open="%s">%s <span>→</span></button>' % (uid, esc(s.get("fest_more_label") or "More info")))
    ov = ('<div class="lbg frpt" id="%s"><button class="x" aria-label="Close">✕</button><span class="lbl">Report</span><h2>%s</h2><p class="frt">%s</p>%s%s%s</div>' % (uid, esc(s["fest_heading"]), esc(s.get("fest_text")), chart, rep, dl))
    gl = [g for g in s.get("fest_gallery", []) if g.get("image")]
    gal = ('<div class="fgal"><span class="lbl">%s</span><div class="gal5" data-lbg>%s</div></div>' % (esc(s.get("fest_gallery_title") or "Campaign"), "".join(gfig(g) for g in gl))) if gl else ""
    return '<div class="fest"><div class="fh"><span class="lbl">Highlight</span><h4>%s</h4></div><div class="fs">%s</div>%s%s%s%s</div>' % (esc(s["fest_heading"]), fs, more, vid, gal, ov)

def photos_block(s):
    ph = [x for x in s.get("photos", []) if x.get("image")]
    if not ph: return ""
    vids = [v for v in s.get("videos", []) if v.get("video")]
    vt = "".join('<a href="%s" data-lb data-type="video" data-cap="%s" class="mv"><img data-src="%s" alt=""></a>' % (esc(v["video"]), esc(v.get("caption")), esc(v.get("poster"))) for v in vids)
    items = vt + "".join('<a href="%s" data-lb data-cap="%s"><img data-src="%s" alt="%s"%s></a>' % (esc(x["image"]), esc(x.get("caption")), esc(x["image"]), esc(x.get("caption") or ""), (' width="%d" height="%d"' % (x["w"], x["h"])) if x.get("w") else "") for x in ph)
    return '<div class="phg"><div class="rh"><span class="lbl">%s</span><span class="lbl mute">%d photos</span></div><div class="mas" data-lbg>%s</div></div>' % (esc(s.get("photos_title") or "Photography"), len(ph), items)

def ig_grid(s):
    g = s.get("ig") or {}
    its = [x for x in g.get("items", []) if x.get("image")]
    if not its: return ""
    h = esc(g.get("handle"))
    eye = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5C6.5 5 2.7 9.4 1.5 12c1.2 2.6 5 7 10.5 7s9.3-4.4 10.5-7C21.3 9.4 17.5 5 12 5zm0 11.5A4.5 4.5 0 1 1 12 7.5a4.5 4.5 0 0 1 0 9zm0-7a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z" fill="currentColor"/></svg>'
    reel = '<svg class="rl" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5zm2 3v11h14V8H5zm1.6-3 2 2h2.6l-2-2H6.6zm6 0 2 2h2.6l-2-2h-2.6zM10 10.5l5 3-5 3v-6z" fill="currentColor"/></svg>'
    cells = "".join('<a class="igc" href="%s" target="_blank" rel="noopener"><img data-src="%s" alt="">%s%s</a>' % (esc(x.get("url")), esc(x["image"]), reel if x.get("type") == "reel" else "", ('<span class="igv">%s%s</span>' % (eye, esc(x["views"]))) if x.get("views") else "") for x in its)
    return ('<div class="igm"><div class="igh"><img data-src="%s" alt=""><div><b>%s</b><span>%s</span><ul><li><b>%s</b> posts</li><li><b>%s</b> followers</li><li><b>%s</b> following</li></ul><p>%s</p></div><a class="igf2" href="https://www.instagram.com/%s/" target="_blank" rel="noopener">Follow</a></div><div class="igg">%s</div></div>') % (esc(g.get("avatar")), h, esc(g.get("name")), esc(g.get("posts")), esc(g.get("followers")), esc(g.get("following")), esc(g.get("bio")), h, cells)

def insta_block(s):
    h = (s.get("instagram") or "").strip().lstrip("@")
    if not h: return ""
    return ('<div class="igf"><div class="rh"><span class="lbl">Instagram</span><a class="lbl" href="https://www.instagram.com/%s/" target="_blank" rel="noopener">@%s ↗</a></div>'
            '<div class="igw"><iframe data-src="https://www.instagram.com/%s/embed/" title="@%s on Instagram" scrolling="no" loading="lazy"></iframe></div>'
            '<a class="fdl" href="https://www.instagram.com/%s/" target="_blank" rel="noopener">Follow on Instagram ↗</a></div>') % (h, h, h, h, h)

def press_teaser(s, p):
    pt = s.get("press_teaser") or {}
    if not pt.get("link"): return ""
    try: items = json.load(open("content/" + (pt.get("source") or "press-gleisgarten.json"), encoding="utf-8"))["items"]
    except Exception: items = []
    items = [i for i in items if i.get("image") and i.get("title")][:int(pt.get("count") or 9)]
    cards = "".join('<div class="pc"><div class="pi"><img data-src="%s" alt=""></div><span class="po">%s</span><b>%s</b></div>' % (esc(i["image"]), esc(" · ".join(x for x in [i.get("outlet"), i.get("reach") or i.get("date")] if x)), esc(i["title"])) for i in items)
    hd = ('<p class="pth">%s</p>' % esc(pt["heading"])) if pt.get("heading") else ""
    return hd + '<div class="ptz"><a class="ptg" href="%s">%s</a><div class="pfade"><a class="fmore" href="%s">%s <span>→</span></a></div></div>' % (esc(pt["link"]), cards, esc(pt["link"]), esc(pt.get("label") or "All press coverage"))

def site_teaser(s):
    st = s.get("site_teaser") or {}
    if not st.get("image"): return ""
    url = st.get("url") or "#"
    return ('<a class="stz" href="%s" target="_blank" rel="noopener"><div class="sbar"><i></i><i></i><i></i><span>%s</span></div>'
            '<div class="svw"><img data-src="%s" alt="%s"></div><span class="sgo">%s ↗</span></a>') % (esc(url), esc(st.get("display") or url), esc(st["image"]), esc(st.get("display") or "Website"), esc(st.get("label") or "Visit website"))

def reels_block(s):
    rl = [r for r in s.get("reels", []) if r.get("video")]
    if not rl: return ""
    items = "".join('<a class="reel" href="%s" data-lb data-type="video" data-cap="%s"><video muted loop playsinline preload="none" poster="%s" data-src="%s"></video><span class="rp">▶</span></a>' % (esc(r["video"]), esc(r.get("caption")), esc(r.get("poster")), esc(r["video"])) for r in rl)
    return '<div class="reels"><div class="rh"><span class="lbl">%s</span><span class="lbl mute">%d videos · swipe →</span></div><div class="rr" data-lbg>%s</div></div>' % (esc(s.get("reels_title") or "Videos"), len(rl), items)

# ---------- case-study pages (one-pagers) ----------
def vnav(p, pv, nx):
    nav = "".join(f'<a href="/work/{w["slug"]}/"{" class=cu aria-current=page" if w is p else ""} style="--cb:{esc(w["card"])}" aria-label="{esc(w["name"])}" title="{esc(w["name"])}">{navlogo(w)}</a>' for w in P)
    return f'''<section class="vn"><div class="row">{nav}</div><div class="pn"><a href="/work/{pv['slug']}/"><small class="lbl">← Previous</small><b>{esc(pv['name'])}</b></a>
<a href="/work/{nx['slug']}/" style="text-align:right"><small class="lbl">Next →</small><b>{esc(nx['name'])}</b></a></div></section>'''

def render_case(i, p, pv, nx):
    H = p.get("hero") or {}; hero = H.get("image", ""); wide = H.get("shape") == "wide"
    if wide:
        herofig = '<figure class="cwide rvc" data-lbg><a href="%s" data-lb data-cap="%s"><img src="%s" alt=""></a>%s</figure>' % (esc(hero), esc(H.get("caption")), esc(hero), ('<figcaption>%s</figcaption>' % esc(H.get("caption"))) if H.get("caption") else "")
    else:
        herofig = '<div class="tiltw"><div class="tilt" data-lbg><a href="%s" data-lb data-cap="%s"><img src="%s" alt=""></a><span class="sheen"></span></div></div>' % (esc(hero), esc(p["name"]), esc(hero))
    lists = "".join('<div class="cl rv"><span class="lbl">%s</span><ul>%s</ul></div>' % (esc(L.get("heading")), "".join('<li><b>%s</b><span>%s</span></li>' % (esc(it.get("a")), esc(it.get("b"))) for it in L.get("items", []))) for L in p.get("lists", []))
    title = p["name"].split(":")[-1].strip(); artist = p["name"].split(":")[0].strip() if ":" in p["name"] else ""
    facts = "".join(f'<div><dt class="lbl">{esc(f["label"])}</dt><dd>{esc(f["value"])}</dd></div>' for f in p.get("facts", []))
    chs = ""
    for j, c in enumerate(p.get("chapters", [])):
        paras = "".join(f"<p>{esc(t)}</p>" for t in (c.get("text") or []))
        fig = ('<figure class="cfig rvc"><a href="%s" data-lb data-cap="%s"><img src="%s" alt="%s" loading="lazy"></a><figcaption>%s</figcaption></figure>' % (esc(c["image"]), esc(c.get("caption")), esc(c["image"]), esc(c.get("caption")), esc(c.get("caption")))) if c.get("image") else ""
        chs += f'''<section class="ch{" rev" if j % 2 else ""}{"" if fig else " solo"}" data-lbg><div class="ct2 rv"><span class="lbl">{esc(c.get("label"))}</span><h2>{br(c.get("heading"))}</h2>{paras}</div>{fig}</section>'''
    apps = "".join('<a class="ap rv" style="transition-delay:%dms" href="%s" data-lb data-cap="%s"><div class="ai"><img src="%s" alt="%s" loading="lazy"></div><span>%s</span></a>' % ((k%3)*80, esc(a["image"]), esc(a.get("caption")), esc(a["image"]), esc(a.get("caption")), esc(a.get("caption"))) for k, a in enumerate(p.get("applications", [])))
    def dval(d):
        return '<a href="%s" target="_blank" rel="noopener">%s ↗</a>' % (esc(d["url"]), esc(d["value"])) if d.get("url") else esc(d["value"])
    dets = "".join('<div><dt class="lbl">%s</dt><dd>%s</dd></div>' % (esc(d["label"]), dval(d)) for d in p.get("details", []))
    page = head(p.get("seo_title") or f"{p['name']}: Felix Bollen", p.get("seo_description") or p.get("intro", ""), f"/work/{p['slug']}/", ld=seo.project_ld(p, MEDIA), ogimg=f"/og/{p['slug']}.jpg", ogtype="article") + header() + f'''
<main id="top" class="case">
<section class="chero{' wide' if wide else ''}"><div class="cht"><span class="lbl rv">Case study · {esc(p.get("kind"))} · {esc(p.get("years"))}</span><h1 class="rv">{esc(title)}</h1>{f'<div class="art rv">{esc(artist)}</div>' if artist else ""}<p class="lead rv">{esc(p.get("intro"))}</p></div>
{herofig}</section>
<dl class="facts rv">{facts}</dl>
{chs}
<section class="apps{' wide' if p.get('apps_shape')=='wide' else ''}" data-lbg><div class="ah rv"><span class="lbl">{esc(p.get("apps_label"))}</span><h2>{br(p.get("apps_heading"))}</h2>{f'<p class="lede">{esc(p.get("apps_text"))}</p>' if p.get("apps_text") else ""}</div><div class="ag">{apps}</div></section>
{f'<section class="clists">{lists}</section>' if lists else ""}
<dl class="facts dets rv">{dets}</dl>
{f'<p class="ccr">{esc(p["credit"])}</p>' if p.get("credit") else ""}
{vnav(p, pv, nx)}</main>
<script>
(function(){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}})}},{{threshold:.1}});document.querySelectorAll('.rvc').forEach(function(e){{io.observe(e)}});
var w=document.querySelector('.tilt');if(!w)return;var tx=0,ty=0,cx=0,cy=0,last=0,RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
function set(x,y){{tx=Math.max(-1,Math.min(1,x));ty=Math.max(-1,Math.min(1,y));last=performance.now()}}
addEventListener('pointermove',function(e){{if(e.pointerType==='mouse')set((e.clientX/innerWidth-.5)*2,(e.clientY/innerHeight-.5)*2)}});
var b0=null,g0=null;function ori(e){{if(e.gamma==null)return;if(b0==null){{b0=e.beta;g0=e.gamma}}set((e.gamma-g0)/20,(e.beta-b0)/20)}}
if(window.DeviceOrientationEvent){{if(typeof DeviceOrientationEvent.requestPermission==='function'){{document.addEventListener('touchend',function(){{DeviceOrientationEvent.requestPermission().then(function(s){{if(s==='granted')addEventListener('deviceorientation',ori)}}).catch(function(){{}})}},{{once:true}})}}else addEventListener('deviceorientation',ori)}}
(function loop(t){{requestAnimationFrame(loop);var x=tx,y=ty;if(t-last>2500&&!RM){{x=Math.sin(t/2600)*.5;y=Math.cos(t/3300)*.35}}cx+=(x-cx)*.07;cy+=(y-cy)*.07;
var sy=Math.min(1,scrollY/innerHeight);w.style.transform='rotateY('+(cx*14)+'deg) rotateX('+(-cy*10)+'deg) translateY('+(sy*-40)+'px) scale('+(1-sy*.06)+')';w.style.setProperty('--sx',(50+cx*40)+'%');w.style.setProperty('--sy',(50+cy*40)+'%')}})(0);
}})();
</script>''' + FOOT
    _alt = esc(f"{p['name']}, {p.get('kind')}, {p.get('city')} – work by Felix Bollen")
    page = re.sub(r'(<img (?:data-)?src="[^"]+" )alt=""(?![^>]*class="c")', lambda m: m.group(1) + f'alt="{_alt}"', page)
    page = re.sub(r'(<a href="[^"]+" data-lb[^>]*?) data-cap=""', r'\1 data-cap="" aria-label="' + _alt + '"', page)
    os.makedirs(f"{OUT}/work/{p['slug']}", exist_ok=True)
    open(f"{OUT}/work/{p['slug']}/index.html", "w", encoding="utf-8").write(page)

# ---------- project pages ----------
N = len(P)
for i, p in enumerate(P):
    pv, nx = P[(i-1) % N], P[(i+1) % N]
    if p.get("template") == "case":
        render_case(i, p, pv, nx); continue
    style = f"--bg:{p['background']};--fg:{p['text_colour']};--tile:{p.get('tile') or p['background']}"; extra = ""
    h = p.get("hero") or {}; ht = h.get("type", "image"); og = "/v/gk-home.jpg"
    lgo = "" if (p.get("hero") or {}).get("hide_logo") else f'<div class="lgo">{mono(p["logo"], p["name"])}</div>'
    if ht == "video" and h.get("video"):
        og = h.get("poster") or og
        hero = f'<section class="vh vid"><video autoplay muted loop playsinline webkit-playsinline disablepictureinpicture disableremoteplayback preload="auto" poster="{esc(h.get("poster"))}"><source src="{esc(h["video"])}" type="video/mp4"></video>{lgo}'
    elif ht == "vimeo":
        og = h.get("poster") or og
        hero = f'<section class="vh vid vim"><img class="po" src="{esc(h.get("poster"))}" alt=""><iframe src="https://player.vimeo.com/video/{esc(h.get("vimeo_id"))}?background=1&autoplay=1&loop=1&muted=1&dnt=1" allow="autoplay; fullscreen" title="{esc(p["name"])}" loading="eager"></iframe>{lgo}'
    elif ht == "slides":
        sl = [s["image"] for s in h.get("slides", [])]; og = sl[0] if sl else og
        imgs = "".join(f'<img {"src" if j==0 else "data-src"}="{esc(s)}" alt="">' for j, s in enumerate(sl))
        spin = h.get("spin_logo")
        coin = f'<div class="spin3d"><div class="coin"><img src="{esc(spin)}" alt="{esc(p["name"])}"><img class="b" src="{esc(spin)}" alt=""></div></div>' if spin else lgo
        hero = f'<section class="vh"><div class="slides">{imgs}</div>{coin}'
    elif ht == "lottie":
        extra = '<script src="/js/lottie_light.min.js" defer></script>'
        hero = f'<section class="vh lot"><div id="lot" data-src="{esc(h.get("animation"))}" aria-label="{esc(p["name"])} animation"></div>'
    else:
        og = h.get("image") or og
        hero = f'<section class="vh"><img class="po img" src="{esc(h.get("image"))}" alt="">{lgo}'
    first = rest = ""
    # bricks story
    br_ = [b for b in p.get("bricks", []) if b.get("image")]
    if br_:
        steps = "".join(f'<div class="step"><span class="n">{j+1:02d} / {len(br_):02d}</span><p>{esc(b.get("text"))}</p></div>' for j, b in enumerate(br_))
        pics = "".join(f'<img {"src" if j==0 else "data-src"}="{esc(b["image"])}" alt="">' for j, b in enumerate(br_))
        first = f'''<section class="bricks" style="--n:{len(br_)}" data-to="{int(p.get("bricks_counter") or 0)}"><div class="stage"><span class="hd2">{esc(p.get("bricks_heading"))}</span><div class="txt">{steps}</div><div class="pics">{pics}</div>
<div class="meter"><b>0</b><span class="lbl">bricks</span></div><span class="bar"></span></div></section>'''
    # TV clips
    tv = p.get("tv", [])
    if tv:
        nw = "".join(f'<button type="button" data-lbn="{j}"><img src="{esc(t.get("poster"))}" alt="{esc(t.get("channel"))}" loading="lazy"><span class="pl">▶</span><span class="cap"><b>{esc(t.get("channel"))}</b>{esc(t.get("title"))}</span></button>' for j, t in enumerate(tv))
        hid = "".join(tvlink(t) for t in tv)
        rest += f'<section class="blk" data-lbg><span class="lbl">On TV</span><h2 class="big rv">{br(p.get("tv_heading"))}</h2><div class="news rv">{nw}</div>{hid}</section>'
    # labels
    labs = [l for l in p.get("labels", []) if l.get("image")]
    if labs:
        spin = "".join(f'<img {"class=on " if j==0 else ""}src="{esc(l["image"])}" alt="{esc(l.get("name"))}" loading="lazy">' for j, l in enumerate(labs))
        grid = "".join(f'<a href="{esc(l["image"])}" data-lb data-cap="{esc(l.get("name"))}"><img data-src="{esc(l["image"])}" alt="">{esc(l.get("name"))}</a>' for l in labs)
        lh = br((p.get("labels_heading") or "").replace("{n}", str(len(labs))))
        rest += f'''<section class="blk"><div class="labs"><div class="spinlab" data-open="labgrid" role="button" aria-label="Open all beer labels">{spin}<span class="tag lbl"></span></div>
<div><span class="lbl">Beer labels</span><h2 class="big rv">{lh}</h2><p class="lede">{esc(p.get("labels_text"))}</p>
<button class="btn" type="button" data-open="labgrid">See all labels →</button></div></div></section>
<div class="lbg" id="labgrid" data-lbg><button class="x" aria-label="Close">✕</button><span class="lbl">{esc(p["name"])}</span><h2 style="font-size:clamp(34px,5vw,80px);font-weight:900;text-transform:uppercase;letter-spacing:-.05em;line-height:.9;margin-top:10px">All beer labels</h2><div class="g">{grid}</div></div>'''
    bs = p.get("brew_stats")
    if bs:
        rest += brewstats(bs)
    # sections
    secs = []
    for n, s in enumerate(p.get("sections", [])):
        title, sub = SEC.get(s.get("type"), (s.get("type", "").title(), ""))
        if s.get("title"): title = s["title"]
        ims = [x for x in s.get("images", []) if x.get("image")]; vids = [] if s.get("photos") else [x for x in s.get("videos", []) if x.get("video")]
        deck = [x for x in s.get("deck", []) if x.get("image")]
        dk = ""
        if deck:
            dk = f'<div class="deck"><span class="lbl">{esc(s.get("deck_title") or "Presentation")}</span><div class="rail">' + "".join(
                f'<figure><img data-src="{esc(d["image"])}" alt=""><figcaption><b>{j+1:02d} / {len(deck):02d}</b>{esc(d.get("caption"))}</figcaption></figure>' for j, d in enumerate(deck)) + '</div><div class="nv"><button type="button" data-d="0" aria-label="Previous">←</button><button type="button" data-d="1" aria-label="Next">→</button></div></div>'
        cv = s.get("case") or {}
        csl = [x["image"] for x in cv.get("slides", []) if x.get("image")]
        csh = ""
        if csl:
            _m = lambda u: (MEDIA + u) if u.startswith("/") else u
            csh = ('<div class="csv" tabindex="0"%s aria-label="%s"><div class="csv-h"><span class="lbl">%s</span><b>%s</b></div>'
                   '<div class="csv-st"><img data-src="%s" alt="%s · slide 1"><button type="button" class="csv-p" aria-label="Previous slide">←</button><button type="button" class="csv-n" aria-label="Next slide">→</button></div>'
                   '<div class="csv-c"><span class="csv-i lbl">01 / %02d</span><span class="csv-b"><button type="button" class="csv-f">Full screen ⤢</button>%s</span></div>'
                   '<script type="application/json" class="csv-d">%s</script></div>') % (
                (' data-live="%s"' % esc(_m(cv["live"]))) if cv.get("live") else "", esc(cv.get("title")), esc(cv.get("kicker") or "Case study"), esc(cv.get("title")), esc(csl[0]), esc(cv.get("title")), len(csl),
                ('<a class="csv-dl" href="%s" download>Download PDF ↓</a>' % esc(cv["pdf"])) if cv.get("pdf") else "",
                json.dumps([_m(u) for u in csl]).replace("</", "<\\/"))
        body = csh + stats(s.get("stats")) + f'<p class="lede">{esc(s.get("text"))}</p>'
        pts = [x for x in s.get("points", []) if x.get("title")]
        if pts:
            body += '<ol class="pts">' + "".join('<li><span class="pn">%02d</span><div><b>%s</b>%s</div></li>' % (j + 1, esc(x["title"]), ('<p>%s</p>' % esc(x["text"])) if x.get("text") else "") for j, x in enumerate(pts)) + '</ol>'
        if s.get("plan"):
            body += '<figure class="fpl"><span class="lbl">%s</span><img data-src="%s" alt="Floor plan"></figure>' % (esc(s.get("plan_label") or ""), esc(s["plan"]))
        if s.get("strip"):
            body += '<div class="strip"><span class="lbl">%s</span><img data-src="%s" alt=""></div>' % (esc(s.get("strip_label") or ""), esc(s["strip"]))
        if s.get("logos"):
            def _lp(x):
                return ('<span class="lgt">%s</span>' % esc(x["text"])) if x.get("text") else ('<img data-src="%s" alt="">' % esc(x["image"]))
            body += '<div class="lgw"><span class="lbl">%s</span><ul>%s</ul></div>' % (esc(s.get("logos_label") or ""), "".join('<li%s><div class="lgm">%s</div><span>%s</span></li>' % (' class="w2"' if len(it["parts"])>2 else '', '<i>×</i>'.join(_lp(x) for x in it["parts"]), esc(it["name"])) for it in s["logos"]))
        if s.get("chips"):
            body += '<div class="chips"><span class="lbl">%s</span><ul>%s</ul></div>' % (esc(s.get("chips_label") or ""), "".join("<li>%s</li>" % esc(c) for c in s["chips"]))
        body += fest_block(s) + reels_block(s) + photos_block(s) + insta_block(s) + ig_grid(s) + press_teaser(s, p) + site_teaser(s)
        lk = f'<p class="sl"><a class="btn" href="{esc(s["link"])}">{esc(s.get("link_label") or "More")}</a></p>' if s.get("link") else ""
        pano = [x for x in s.get("pano", []) if x.get("image")]
        if pano:
            pj = json.dumps([{"image": MEDIA + x["image"] if x["image"].startswith("/") else x["image"], "thumb": (MEDIA + x["thumb"] if (x.get("thumb") or "").startswith("/") else x.get("thumb") or ""), "caption": x.get("caption", ""), "vto": x.get("vto") or 1} for x in pano]).replace("</", "<\\/")
            lk += f'<p class="sl"><a class="btn" href="#" data-pano-open>Open the 360° tour ↗</a></p><script type="application/json" class="pano-data" data-title="{esc(s.get("pano_title") or "360°")}">{pj}</script>'
            extra += '<script type="importmap">{"imports":{"three":"/js/three.module.min.js"}}</script><script type="module" src="/js/pano.js?' + VER + '"></script>'

        pres = [x for x in s.get("pres", []) if x.get("image")]
        if pres:
            lk += '<div class="prs" data-lbg><button type="button" class="prb" data-lbf"><img src="%s" alt="" loading="lazy"><span><small class="lbl">Presentation · %d slides</small><b>%s</b><i>View slides →</i></span></button>%s%s</div>' % (esc(pres[0]["image"]), len(pres), esc(s.get("pres_title") or "Presentation"), "".join('<a hidden href="%s" data-lb data-cap="%s · %d / %d"></a>' % (esc(x["image"]), esc(s.get("pres_title") or ""), j + 1, len(pres)) for j, x in enumerate(pres)), ('<a class="prp lbl" href="%s" target="_blank" rel="noopener">Download PDF ↓</a>' % esc(s["pres_pdf"])) if s.get("pres_pdf") else "")
        for dk_ in [x for x in s.get("decks", []) if x.get("slides")]:
            sl = [x for x in dk_["slides"] if x.get("image")]
            lk += '<div class="prs" data-lbg><button type="button" class="prb" data-lbf"><img src="%s" alt="" loading="lazy"><span><small class="lbl">%s · %d slides</small><b>%s</b><i>View slides →</i></span></button>%s</div>' % (esc(sl[0]["image"]), esc(dk_.get("kicker") or "Presentation"), len(sl), esc(dk_.get("title")), "".join('<a hidden href="%s" data-lb data-cap="%s · %d / %d"></a>' % (esc(x["image"]), esc(dk_.get("title")), j + 1, len(sl)) for j, x in enumerate(sl)))
        bf = s.get("before") or {}
        if bf.get("image") and pano:
            cards = "".join('<button type="button" class="b4p" data-pano="%d"><img data-src="%s" alt=""><span>%s</span><em>360°</em></button>' % (j, esc(x.get("thumb") or x["image"]), esc(x.get("caption"))) for j, x in enumerate(pano))
            body = body.replace('<p class="lede">', '<div class="b4"><div class="b4m"><figure class="old"><div><img data-src="%s" alt=""></div><figcaption>%s</figcaption></figure><p><span class="lbl">%s</span><b>%s</b><i>→</i></p></div><div class="rr"><figure class="old"><div><img data-src="%s" alt="%s"></div><figcaption>%s</figcaption></figure><div class="b4c"><span class="lbl">%s</span><b>%s</b><i>→</i></div>%s</div></div><p class="lede">' % (esc(bf["image"]), esc(bf.get("caption")), esc(bf.get("cta_kicker") or "Then"), esc(bf.get("cta") or "Swipe to step inside"), esc(bf["image"]), esc(bf.get("caption")), esc(bf.get("caption")), esc(bf.get("cta_kicker") or "Then"), esc(bf.get("cta") or "Swipe to step inside"), cards), 1)
            lk = lk.replace('<p class="sl"><a class="btn" href="#" data-pano-open>Open the 360° tour ↗</a></p>', '')
        body += lk
        gal = f'<div class="gal5" data-lbg>{"".join(vfig(v) for v in vids)}{"".join(gfig(x) for x in ims)}</div>' if (ims or vids) else ""
        bk = [x for x in s.get("book", []) if x.get("image")]
        if bk:
            body += '<div class="book" data-lbg><a class="bkc" href="%s" data-lb data-cap="1 / %d"><div class="pg"><img src="%s" alt="" loading="lazy"></div><div class="lf"><img src="%s" alt=""></div></a>%s<span class="lbl bkh">Hover to leaf through · click to open · %d pages</span><script type="application/json" class="bkd">%s</script></div>' % (esc(bk[0]["image"]), len(bk), esc(bk[0]["image"]), esc(bk[0]["image"]), "".join('<a hidden href="%s" data-lb data-cap="%d / %d"></a>' % (esc(x["image"]), j + 2, len(bk)) for j, x in enumerate(bk[1:])), len(bk), json.dumps([x["image"] for x in bk]))
        if s.get("gal_after_plan") and gal and '</figure>' in body and 'class="fpl"' in body:
            i_ = body.index('</figure>', body.index('class="fpl"')) + len('</figure>'); body = body[:i_] + gal + body[i_:]; gal = ""
        if s.get("gal_first") and gal:
            body = body.replace('</p>', '</p>' + gal, 1) if '<p class="lede">' in body else gal + body; gal = ""
        subh = f"<small>{esc(sub)}</small>" if sub else ""
        mor = (f'<details class="more"><summary><span>{esc(s.get("more_label") or "More examples")}</span><i></i></summary><div class="more-in">{dk}{gal}</div></details>' if (dk or gal) else "") if s.get("more_label") else dk + gal
        secs.append(f'''<div class="sec5"><button type="button" aria-expanded="false"><span class="n">{n+1:02d}</span><h3>{esc(title)}{subh}</h3><span class="c">{(len(ims)+len(vids)) or ''}</span><span class="pm"></span></button>
<div class="bd"><div><div class="in">{body}{mor}</div></div></div></div>''')
    gl_ = [x for x in p.get("gallery", []) if x.get("image")]
    did = (f'<section class="sec" id="did"><div class="sh rv"><h2>What I did</h2><span class="lbl mute">{len(secs):02d}</span></div><div class="acc">{"".join(secs)}</div></section>' if secs else "") + (f'<section class="sec pgal" id="did"><div class="sh rv"><h2>What I did</h2><span class="lbl mute">{len(gl_):02d}</span></div><p class="lede rv">{esc(p.get("gallery_text"))}</p><div class="gal5 open" data-lbg>{"".join(gfig(x) for x in gl_)}</div></section>' if gl_ else "")
    meta = factsheet(p)
    walk = (f'<section class="walk" aria-label="Scroll-driven 3D walk-through of the Dufte ground floor"><div class="wh rv"><span class="lbl">Walk-through · Ground floor</span><p class="lede">From the floor plan, in through the front door, past the kitchens and bars and out into the beer garden. Keep scrolling.</p></div>'
            f'<div data-dufte-floorplan data-height="500vh" data-color="{esc(p.get("text_colour") or "#ffffff")}" data-bg="{esc(p.get("background") or "#3479e1")}" data-auto="off"></div></section>'
            '<script>(function(){var w=document.querySelector("[data-dufte-floorplan]");if(!w)return;var go=function(){var s=document.createElement("script");s.src="/a/dufte-walk/data.js";s.onload=function(){var m=document.createElement("script");m.type="module";m.src="/a/dufte-walk/walk.js";m.onload=note;document.body.appendChild(m)};var note=function(){var st=w.firstElementChild;if(!st||st.tagName!=="DIV")return setTimeout(note,200);var n=document.createElement("span");n.className="wnote";n.textContent="Animation by me";st.appendChild(n);var u=function(){var r=w.getBoundingClientRect(),h=w.offsetHeight-innerHeight,p=h>0?-r.top/h:0;n.classList.toggle("on",p>.93)};addEventListener("scroll",u,{passive:true});u()};document.body.appendChild(s)};if(!("IntersectionObserver" in window))return go();var io=new IntersectionObserver(function(e){if(e[0].isIntersecting){io.disconnect();go()}},{rootMargin:"1200px"});io.observe(w)})();</script>') if p.get("walkthrough") else ""
    nav = "".join(f'<a href="/work/{w["slug"]}/"{" class=cu aria-current=page" if w is p else ""} style="--cb:{esc(w["card"])}" aria-label="{esc(w["name"])}" title="{esc(w["name"])}">{navlogo(w)}</a>' for w in P)
    cr = '<p class="cr">' + esc(p["credit"]).replace("\n", "<br>") + '</p>' if p.get("credit") else ""
    cl = p.get("credit_logo")
    if cl:
        _svg = re.sub(r'<svg ', '<svg aria-hidden="true" ', open(os.path.join(ST, cl["svg"].lstrip("/")), encoding="utf-8").read().strip(), 1)
        _wm = ""
        if cl.get("wordmark"):
            _wm = re.sub(r'<svg ', '<svg class="wm" role="img" aria-label="%s" ' % esc(cl["label"]), open(os.path.join(ST, cl["wordmark"].lstrip("/")), encoding="utf-8").read().strip(), 1)
        cr += f'<a class="crl" href="{esc(cl["href"])}" target="_blank" rel="noopener" aria-label="{esc(cl["label"])} website">{_wm or _svg + "<span>" + esc(cl["label"]) + "</span>"}<i>↗</i></a>'

    page = head(p.get("seo_title") or f"{p['name']}: Felix Bollen", p.get("seo_description") or f"{p['name']}, {p.get('kind')}, {p.get('city')}. {p.get('intro')}", f"/work/{p['slug']}/", og, style, extra, ld=seo.project_ld(p, MEDIA), ogimg=f"/og/{p['slug']}.jpg", ogtype="article") + header(ov=(ht != "lottie"), lt=bool((p.get("hero") or {}).get("light"))) + f'''
<main id="top">{hero}
<div class="bot"><div><h1>{esc(p['name'])}</h1><div class="kd">{esc(p.get('kind'))} · {esc(p.get('city'))}{" · " + esc(p['years']) if p.get('years') else ""}</div></div><span class="lbl">{i+1:02d} / {N:02d}</span></div></section>
{first}
<section class="vi"><div class="rv"><p class="lead">{esc(p.get('intro'))}</p>{cr}</div>{meta}</section>
{rest}
{walk}
{did}
<section class="vn"><div class="row">{nav}</div><div class="pn"><a href="/work/{pv['slug']}/"><small class="lbl">← Previous</small><b>{esc(pv['name'])}</b></a>
<a href="/work/{nx['slug']}/" style="text-align:right"><small class="lbl">Next →</small><b>{esc(nx['name'])}</b></a></div></section></main>''' + FOOT
    _alt = esc(f"{p['name']}, {p.get('kind')}, {p.get('city')} – work by Felix Bollen")
    page = re.sub(r'(<img (?:data-)?src="[^"]+" )alt=""(?![^>]*class="c")', lambda m: m.group(1) + f'alt="{_alt}"', page)
    page = re.sub(r'(<a href="[^"]+" data-lb[^>]*?) data-cap=""', r'\1 data-cap="" aria-label="' + _alt + '"', page)
    os.makedirs(f"{OUT}/work/{p['slug']}", exist_ok=True)
    open(f"{OUT}/work/{p['slug']}/index.html", "w", encoding="utf-8").write(page)
# ---------- press pages ----------
for f in sorted(glob.glob(os.path.join(ROOT, "content/press-*.json"))):
    pr = json.load(open(f, encoding="utf-8"))
    proj = next((p for p in P if p["slug"] == pr.get("project")), None)
    base = f"/work/{pr.get('project')}/{pr.get('path') or 'presse'}/" if proj else f"/presse/{os.path.basename(f)[6:-5]}/"
    its = [x for x in pr.get("items", []) if x.get("outlet") or x.get("title")]
    def card(x):
        url = x.get("pdf") or x.get("url") or ""; ext = url.lower().endswith(".pdf"); tag = "PDF ↓" if ext else "Read article ↗"
        im = f'<div class="pt"><img src="{esc(x["image"])}" alt="" loading="lazy"></div>' if x.get("image") else '<div class="pt e"></div>'
        inner = f'{im}<div class="pc"><span class="lbl">{esc(x.get("outlet"))}</span>{("<h2>" + esc(x["title"]) + "</h2>") if x.get("title") else ""}<div class="pd"><span>{esc(" · ".join(v for v in [x.get("reach"), x.get("date")] if v))}</span><span>{tag if url else ""}</span></div></div>'
        return f'<a class="pi rv" href="{esc(url)}" target="_blank" rel="noopener">{inner}</a>' if url else f'<div class="pi rv">{inner}</div>'
    back = f'<a class="bk lbl" href="/work/{proj["slug"]}/">← {esc(proj["name"])}</a>' if proj else ""
    page = head(pr.get("seo_title") or pr.get("title") or "Press", pr.get("seo_description") or pr.get("intro") or "", base, ld=seo.press_ld(pr, proj, base, its), ogimg=(f"/og/{proj['slug']}.jpg" if proj else "/og.jpg"), lang=pr.get("lang") or "en-GB") + header() + f'''
<main id="top" class="press"><section class="ph">{back}<h1>{br(pr.get("heading") or "Press")}</h1><p class="lead">{esc(pr.get("intro"))}</p>
<div class="pm"><span class="lbl mute">{len(its)} articles</span><span class="lbl mute">{esc(pr.get("contact"))}</span></div></section>
<section class="pg">{"".join(card(x) for x in its)}</section></main>''' + FOOT
    os.makedirs(OUT + base, exist_ok=True); open(OUT + base + "index.html", "w", encoding="utf-8").write(page)
# ---------- services pages (EN + DE): keyword landing pages ----------
SV = json.load(open(os.path.join(ROOT, "content/services.json"), encoding="utf-8"))
SVALT = {"en": SV["en"]["path"], "de": SV["de"]["path"], "x-default": SV["en"]["path"]}
for lg, s in SV.items():
    sl = "".join(f'<li><span class="lbl mute">{n+1:02d}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for n, (a, b) in enumerate(s["services"]))
    wk = "".join(f'<li><a href="/work/{p["slug"]}/"><b>{esc(p["name"])}</b><span>{esc(p.get("kind"))} · {esc(p.get("city"))}</span><em>{esc(p.get("role"))}</em></a></li>' for p in P)
    hw = "".join(f'<div><dt class="lbl">{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in s["how"])
    fq = "".join(f'<details><summary>{esc(q)}<span></span></summary><p>{esc(a)}</p></details>' for q, a in s["faq"])
    crumb = [("Felix Bollen", "/"), (s["services_h"], s["path"])]
    page = head(s["seo_title"], s["seo_description"], s["path"], lang=s["lang"], alts=SVALT,
                ld=seo.faq_ld(seo.SITE + s["path"], s["faq"], s["lang"], s["seo_title"], s["seo_description"], crumb)) + header() + f'''
<main id="top" class="sv"><section class="svh"><span class="lbl mute">{esc(s["kicker"])}</span><h1>{esc(s["h1"])}</h1><p class="lead">{esc(s["lead"])}</p>
<p class="svc"><a class="bt" href="/#contact">{esc(s["cta"])} →</a><a class="ml2" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a><a class="lng lbl" href="{s["alt_path"]}" hreflang="{"de" if lg == "en" else "en"}">{esc(s["alt_label"])}</a></p></section>
<section class="sec"><div class="sh"><h2>{esc(s["services_h"])}</h2><span class="lbl mute">{len(s["services"]):02d}</span></div><ol class="svl">{sl}</ol></section>
<section class="sec"><div class="sh"><h2>{esc(s["who_h"])}</h2></div><p class="svp">{esc(s["who"])}</p></section>
<section class="sec"><div class="sh"><h2>{esc(s["work_h"])}</h2><span class="lbl mute">{len(P):02d}</span></div><ul class="svw">{wk}</ul></section>
<section class="sec"><div class="sh"><h2>{esc(s["how_h"])}</h2></div><dl class="svd">{hw}</dl></section>
<section class="sec"><div class="sh"><h2>{esc(s["faq_h"])}</h2></div><div class="faq">{fq}</div></section>
<section class="ct"><h2>{esc(s["contact_h"])}</h2><p class="svc"><a class="bt" href="/#contact">{esc(s["cta"])} →</a><a class="ml2" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p></section></main>''' + FOOT
    os.makedirs(OUT + s["path"], exist_ok=True); open(OUT + s["path"] + "index.html", "w", encoding="utf-8").write(page)

# ---------- 404 ----------
open(OUT + "/404.html", "w", encoding="utf-8").write(head("Page not found | Felix Bollen", "This page does not exist. See the work of graphic designer and marketing consultant Felix Bollen.", "/404.html", noindex=True) + header() +
     '<main id="top" class="sv"><section class="svh"><span class="lbl mute">404</span><h1>This page doesn’t exist.</h1><p class="lead">Maybe it moved. Start with the <a href="/#work">selected works</a>, the <a href="/services/">services</a> or <a href="/#contact">get in touch</a>.</p></section></main>' + FOOT)

# ---------- sitemap, robots, llms.txt ----------
today = date.today().isoformat()
SM = [("/", today, "1.0", [(HOME.get("about_image"), "Felix Bollen")] if HOME.get("about_image") else [], {"en": "/", "de": "/de/", "x-default": "/"}),
      (SV["en"]["path"], today, "0.9", [], SVALT), (SV["de"]["path"], today, "0.9", [], SVALT)]
for p in P: SM.append((f"/work/{p['slug']}/", today, "0.8", seo.project_images(p), None))
PRESSPAGES = []
for f in sorted(glob.glob(os.path.join(ROOT, "content/press-*.json"))):
    pr = json.load(open(f, encoding="utf-8")); proj = next((p for p in P if p["slug"] == pr.get("project")), None)
    if not proj: continue
    base = f"/work/{proj['slug']}/{pr.get('path') or 'presse'}/"
    SM.append((base, today, "0.6", [(x["image"], x.get("title") or "") for x in pr.get("items", []) if x.get("image")], None)); PRESSPAGES.append((proj, pr, base))
open(OUT + "/sitemap.xml", "w", encoding="utf-8").write(seo.sitemap(SM, MEDIA))
open(OUT + "/robots.txt", "w", encoding="utf-8").write(seo.robots())

def md(t): return re.sub(r"\s+", " ", str(t or "")).strip()
L = ["# Felix Bollen", "", "> Felix Bollen is a freelance graphic designer, art director and marketing consultant based in Berlin and London. "
     "He co-founded German Kraft Brewery (London, 2017) and Gleis//Garten (also written Gleisgarten or Gleis Garten), Vienna's first food market, "
     "and builds brands from scratch for hospitality, drinks, culture and small businesses. Available for freelance, part-time and remote work in English and German.", "",
     f"- Website: {seo.SITE}/", "- LinkedIn: https://www.linkedin.com/in/felix-bollen-426014123/", f"- Contact: {EMAIL} or {seo.SITE}/#contact", "- Based in: Berlin, Germany and London, United Kingdom (works remotely)",
     "- Disciplines: Marketing & Sales, Art Direction, Graphic Design", "- Education: BA (Hons) Graphic & Media Design, UAL London College of Communication",
     "- Languages: German (native), English (fluent)", "", "## Services", "", f"- [Services (English)]({seo.SITE}/services/): " + "; ".join(a for a, _ in SV["en"]["services"]),
     f"- [Leistungen (Deutsch)]({seo.SITE}/de/): freiberuflicher Grafikdesigner, Art Director und Marketing-Berater in Berlin", "", "## Work", ""]
for p in P:
    L.append(f"- [{p['name']}]({seo.SITE}/work/{p['slug']}/): {md(p.get('kind'))}, {md(p.get('city'))}{', ' + md(p.get('years')) if p.get('years') else ''}. Role: {md(p.get('role'))}. {md(p.get('intro'))}" + (f" Also known as: {', '.join(p['aka'])}." if p.get("aka") else ""))
L += ["", "## Press about Felix Bollen", ""] + [f"- [{x.get('title')}]({x['url']}) ({x.get('outlet')})" for f_ in sorted(glob.glob(os.path.join(ROOT, "content/press-*.json"))) for x in json.load(open(f_, encoding="utf-8")).get("items", []) if x.get("about_felix") and x.get("url")]
L += ["", "## Press", ""] + [f"- [{proj['name']} press coverage]({seo.SITE}{b}): {len(pr.get('items', []))} articles" for proj, pr, b in PRESSPAGES]
L += ["", "## Optional", "", f"- [Full text of the site for language models]({seo.SITE}/llms-full.txt)", f"- [Sitemap]({seo.SITE}/sitemap.xml)", ""]
open(OUT + "/llms.txt", "w", encoding="utf-8").write("\n".join(L))
F = ["# Felix Bollen – full site text", "", md(HOME.get("seo_description")), "", "## About", ""] + [md(x) for x in HOME.get("about", [])] + [""]
F += [f"- {d['label']}: {d['value']}" for d in HOME.get("details", [])] + ["", "## Disciplines", ""]
for d in HOME["disciplines"]: F += [f"### {d['title']}", md(d["text"]), "Includes: " + ", ".join(d.get("items", [])), ""]
F += ["## In numbers", ""] + [f"- {n['figure']}: {n['label']}" for n in HOME.get("numbers", [])] + ["", "## Services", ""]
F += [f"- {a}: {b}" for a, b in SV["en"]["services"]] + ["", "## FAQ", ""] + [f"**{q}** {a}\n" for q, a in SV["en"]["faq"]] + ["## Projects", ""]
for p in P:
    F += [f"### {p['name']} ({seo.SITE}/work/{p['slug']}/)", f"{md(p.get('kind'))} · {md(p.get('city'))}{' · ' + md(p.get('years')) if p.get('years') else ''} · Role: {md(p.get('role'))}"]
    if p.get("aka"): F.append("Also known as: " + ", ".join(p["aka"]))
    F += [md(p.get("intro")), ""]
    for s in p.get("sections", []):
        t = s.get("text"); t = " ".join(t) if isinstance(t, list) else t
        pts = [md(x if isinstance(x, str) else (x.get("text") or x.get("title") or "")) for x in (s.get("points") or [])]
        st = [f"{x.get('figure')} {x.get('label')}" for x in (s.get("stats") or []) if x.get("figure")]
        if t or pts or st:
            F.append(f"#### {s.get('title') or s.get('type')}")
            if t: F.append(md(t))
            F += [f"- {x}" for x in pts + st if x.strip()]
            F.append("")
    for c in p.get("chapters", []):
        F += [f"#### {md(c.get('heading'))}"] + [md(x) for x in (c.get("text") or [])] + [""]
F += ["## Contact", "", f"Email: {EMAIL}", f"Contact form: {seo.SITE}/#contact", ""]
open(OUT + "/llms-full.txt", "w", encoding="utf-8").write("\n".join(F))
INDEXNOW = "f3b1c9d27a4e4c8e9b6a0d5e1c2f7a84"
open(f"{OUT}/{INDEXNOW}.txt", "w").write(INDEXNOW)
# ---------- serve media from GitHub Pages (free bandwidth) ----------
if MEDIA:
    rx = re.compile(r'((?:src|href|data-src|poster)=")/((?:v|a|ds|media|press)/)')
    for f in glob.glob(OUT + "/**/*.html", recursive=True):
        if "/admin/" in f: continue
        t = open(f, encoding="utf-8").read(); t2 = rx.sub(lambda m: m.group(1) + MEDIA + "/" + m.group(2), t)
        if t2 != t: open(f, "w", encoding="utf-8").write(t2)
print("built", N, "projects")

# --- Content-Security-Policy: allow only our own scripts (inline ones by hash) ---
import hashlib, base64
_hashes, _routes = set(), {"/", "/index.html"}
for _f in glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True):
    _rel = os.path.relpath(_f, OUT).replace(os.sep, "/")
    _top = _rel.split("/")[0]
    if _top in ("admin", "a", "v"):
        continue
    if "/" in _rel:
        _routes.add("/%s/*" % _top)
    else:
        _routes.add("/" + _rel)
    for _m in re.finditer(r'<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)</script>', open(_f, encoding="utf-8").read()):
        if re.search(r'type="application/(ld\+)?json"', _m.group(1)):
            continue
        _hashes.add("'sha256-%s'" % base64.b64encode(hashlib.sha256(_m.group(2).encode("utf-8")).digest()).decode())
# Name our own script files explicitly instead of 'self', so nothing else served from this domain
# (e.g. a platform-injected /.netlify/scripts/* widget) is allowed to run.
_own = " ".join("https://%s%s" % (_d, _p) for _d in ("felixbollen.com", "www.felixbollen.com")
                for _p in ["/js/", "/a/"] + ["/" + os.path.basename(_j) for _j in glob.glob(os.path.join(OUT, "*.js"))])
if MEDIA:
    _own += " %s/a/ %s/js/" % (MEDIA.rstrip("/"), MEDIA.rstrip("/"))
_csp = "script-src %s https://www.googletagmanager.com %s; object-src 'none'; base-uri 'self'" % (_own, " ".join(sorted(_hashes)))
with open(os.path.join(OUT, "_headers"), "a", encoding="utf-8") as _h:
    for _r in sorted(_routes):
        _h.write("%s\n  Content-Security-Policy: %s\n" % (_r, _csp))
