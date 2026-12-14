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

GKGLASS = """<svg viewBox="0 0 170 250" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
<defs><clipPath id="gkin"><rect x="25" y="30" width="96" height="184" rx="6"/></clipPath></defs>
<g clip-path="url(#gkin)"><rect class="liq" x="20" y="20" width="110" height="200" fill="currentColor" stroke="none"/>
<g class="bub" stroke="none" fill="currentColor"><circle cx="52" cy="190" r="1.6"/><circle cx="88" cy="170" r="1.3"/><circle cx="70" cy="150" r="1.8"/><circle cx="100" cy="120" r="1.2"/><circle cx="45" cy="110" r="1.4"/><circle cx="80" cy="200" r="1.2"/></g></g>
<path class="head" d="M22 44c-6-10-2-24 10-25 2-9 16-12 22-5 7-8 22-7 26 2 8-6 22-2 22 8 12-1 20 10 14 20v8c-3 5-6 2-6 10 0 6-6 6-6 0v-8c-6 2-12 2-16 0-4 5-10 4-12-1-5 4-12 3-15-1-3 6-10 6-12 0v12c0 6-7 6-7 0z" fill="var(--bg)"/>
<path d="M21 30v182c0 10 4 16 14 16h76c10 0 14-6 14-16V30"/>
<path d="M21 212h104M27 222h92" stroke-width="2"/>
<path d="M125 60c22-2 34 6 34 26v60c0 18-12 26-34 26"/><path d="M125 72c15-1 23 5 23 18v52c0 13-8 19-23 19"/>
<rect x="31" y="82" width="60" height="40" rx="2" stroke-width="2.4"/>
<text x="61" y="98" text-anchor="middle" stroke="none" fill="currentColor" font-size="12.5" font-weight="900" font-family="Hanken Grotesk,sans-serif" letter-spacing="-.3">GERMAN</text>
<text x="61" y="117" text-anchor="middle" stroke="none" fill="currentColor" font-size="18" font-weight="900" font-family="Hanken Grotesk,sans-serif" letter-spacing="-.5">KRAFT</text>
<text x="33" y="140" stroke="none" fill="currentColor" font-size="10" font-weight="600" font-family="Hanken Grotesk,sans-serif">Bier.</text>
<circle cx="40" cy="196" r="9" stroke-width="1.6"/><text x="40" y="199.5" text-anchor="middle" stroke="none" fill="currentColor" font-size="8" font-weight="800" font-family="Hanken Grotesk,sans-serif">MM</text>
</svg>"""

def brewstats(b):
    L, malt, hops, rec, y0, y1 = b["litres"], b["malt_kg"], b["hops_kg"], b["recipes"], b["years_from"], b["years_to"]
    pints = L / 0.568
    dots = "".join('<i style="--i:%d"></i>' % k for k in range(rec))
    yrs = "".join('<li style="--i:%d"><span>%s</span></li>' % (k, "’%02d" % (y % 100)) for k, y in enumerate(range(y0, y1 + 1)))
    HERD = "".join('<svg style="--i:%d"><use href="#eleph"/></svg>' % k for k in range(round(malt / 6000)))
    GLASS = GKGLASS
    return f"""<section class="blk gks" data-gks><span class="lbl">In numbers</span><h2 class="big rv">{br(b.get("heading"))}</h2>
<div class="gkg">
<div class="gkc beer"><div class="glass" aria-hidden="true">{GLASS}</div>
<div><b class="num" data-to="{L/1e6}" data-dec="1" data-suf="m">0</b><span class="u">litres of beer brewed</span><span class="sm">≈ {pints/1e6:.1f} million pints</span></div></div>
<div class="gkc ing"><svg width="0" height="0" style="position:absolute"><defs><symbol id="eleph" viewBox="0 0 100 72"><g class="eb"><ellipse cx="62" cy="35" rx="29" ry="20"/><circle cx="30" cy="27" r="14"/><path d="M18 30c-3 8-4 18-3 26 0 4-2 6-5 6-2 0-3 2-1 3 5 1 11-2 12-8 1-7 1-15 4-21z"/><path d="M38 44h11l1 24h-11zM53 47h9l1 21h-10zM74 47h9l1 21h-10zM84 42h7l1 26h-9z"/><path d="M90 30c3 3 5 8 5 13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></g><path class="ear" d="M33 16c9-3 17 3 17 13s-6 15-13 14c-5-1-6-6-6-11"/><circle class="eye" cx="25" cy="24" r="1.6"/><path class="tusk" d="M22 36c-3 2-6 2-8 1"/></symbol></defs></svg>
<span class="u">Ingredients · measured in elephants</span>
<div class="ele"><div class="eh"><b class="num" data-to="{malt}" data-sep="1">0</b><span>kg of malt ≈ <b>{malt/6000:.0f}</b> elephants</span></div><div class="herd">{HERD}</div></div>
<div class="ele hop"><div class="eh"><b class="num" data-to="{hops}" data-sep="1">0</b><span>kg of hops ≈ <b>{hops/6000:.1f}</b> of an elephant</span></div><div class="herd one"><svg class="eo"><use href="#eleph"/></svg><svg class="ef" style="--f:{hops/6000*100:.1f}%"><use href="#eleph"/></svg></div></div>
<span class="sm">One adult elephant weighs around 6 tonnes.</span></div>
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
        nw = "".join(f'<button type="button" onclick="this.closest(\'section\').querySelectorAll(\'a[data-lb]\')[{j}].click()"><img src="{esc(t.get("poster"))}" alt="{esc(t.get("channel"))}" loading="lazy"><span class="pl">▶</span><span class="cap"><b>{esc(t.get("channel"))}</b>{esc(t.get("title"))}</span></button>' for j, t in enumerate(tv))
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
            lk += '<div class="prs" data-lbg><button type="button" class="prb" onclick="this.parentNode.querySelector(\'a[data-lb]\').click()"><img src="%s" alt="" loading="lazy"><span><small class="lbl">Presentation · %d slides</small><b>%s</b><i>View slides →</i></span></button>%s%s</div>' % (esc(pres[0]["image"]), len(pres), esc(s.get("pres_title") or "Presentation"), "".join('<a hidden href="%s" data-lb data-cap="%s · %d / %d"></a>' % (esc(x["image"]), esc(s.get("pres_title") or ""), j + 1, len(pres)) for j, x in enumerate(pres)), ('<a class="prp lbl" href="%s" target="_blank" rel="noopener">Download PDF ↓</a>' % esc(s["pres_pdf"])) if s.get("pres_pdf") else "")
        for dk_ in [x for x in s.get("decks", []) if x.get("slides")]:
            sl = [x for x in dk_["slides"] if x.get("image")]
            lk += '<div class="prs" data-lbg><button type="button" class="prb" onclick="this.parentNode.querySelector(\'a[data-lb]\').click()"><img src="%s" alt="" loading="lazy"><span><small class="lbl">%s · %d slides</small><b>%s</b><i>View slides →</i></span></button>%s</div>' % (esc(sl[0]["image"]), esc(dk_.get("kicker") or "Presentation"), len(sl), esc(dk_.get("title")), "".join('<a hidden href="%s" data-lb data-cap="%s · %d / %d"></a>' % (esc(x["image"]), esc(dk_.get("title")), j + 1, len(sl)) for j, x in enumerate(sl)))
        bf = s.get("before") or {}
        if bf.get("image") and pano:
            cards = "".join('<button type="button" class="b4p" onclick="window.openPano&&openPano(%d)"><img data-src="%s" alt=""><span>%s</span><em>360°</em></button>' % (j, esc(x.get("thumb") or x["image"]), esc(x.get("caption"))) for j, x in enumerate(pano))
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
    cr = f'<p class="cr">{esc(p["credit"])}</p>' if p.get("credit") else ""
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
