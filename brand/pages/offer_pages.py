#!/usr/bin/env python3
"""Offer pages: one page per productized service, built from one JSON file each (brand/pages/offers/<slug>.json).

    python3 brand/pages/offer_pages.py            # build every offer page, then run the checks
    python3 brand/pages/offer_pages.py --check    # checks only; writes nothing; exit 1 on a problem
    python3 brand/pages/offer_pages.py --only king-cake-desk

An offer page is the link we put in a cold email or a walk-in follow-up. It uses the site's own chrome (trust.css +
site.css, the shared top bar and forest footer, the same as /assessment/), so it looks like the rest of autoants.com.

Listed or unlisted (the "listed" key in the JSON):
  false (the default)  noindex, not in sitemap.xml, not in llms.txt, linked from no other page. Reachable only by the
                       direct link. Every new offer starts here.
  true                 indexable; the generator adds the page to sitemap.xml. Set it only after Lane says so, once
                       the page has proof behind it (see brand/pages/offers/README.md).

Sections are typed blocks, in the order the JSON lists them: always_never, audio, sample, steps, list, price, faq,
contact. Text is escaped; **double stars** make bold. Each FAQ answer is printed on the page and in the FAQPage
JSON-LD from the same string, so the two can't drift.

Audio: an "audio" block shows a player only once its clip is in the page folder (<slug>/<file>). If the clip isn't
there, the generator looks in "import_from" (a local folder) for a file whose name contains "sample" and copies it in.
Until a clip exists the player is left out (the written example, if any, still shows), so the page never shows an
empty slot. Listen to an imported clip before committing it.

Copy rules (Lane's, for every autoants page): plain words; "autoants" lowercase; Title Case headings and buttons; no
"#1", "best", "guarantee", "never miss", "compliant", "risk-free" or "attorney"; no rank, result or timing promises; no
price ending in 9; a price only when Lane has set one ("one flat price for the season" / "a flat monthly price, set
with you" otherwise); done for you: we run it. If tle-main is on this Mac, its house_rules.py also checks every page.
Standard library only.
"""
import glob, html, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dark_palette  # noqa: E402  (the site's dark look, applied to what this file builds)

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, "..", ".."))
OFFERS = os.path.join(HERE, "offers")
BASE = "https://autoants.com/"
EMAIL = "hello@autoants.com"
PHONE, PHONE_E164 = "(504) 499-1194", "+15044991194"
HOUSE_RULES = os.path.expanduser(os.environ.get("HOUSE_RULES", "~/tle-main/scripts/house_rules.py"))
AUDIO_TYPES = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".wav": "audio/wav", ".ogg": "audio/ogg"}
E = html.escape

BANNED = [r"#1\b", r"\bbest\b", r"\bguarantee", r"\bnever miss", r"\brisk[- ]free", r"\bcompliant\b", r"\bcompliance\b",
          r"\battorney\b", r"\blawyer\b", r"\bsame[- ]day\b", r"\bwithin (?:an? |\d+ )?(?:seconds?|minutes?|hours?|days?)\b",
          r"\bin seconds\b", r"\blive in \d+ days\b", r"\bpage one\b", r"\btop of google\b"]
MONEY = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?")


def rich(s):
    """Escape, then **bold**."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(s, quote=False))


def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", s)


def mailto(subject, body):
    from urllib.parse import quote
    return f"mailto:{EMAIL}?subject={quote(subject)}&amp;body={quote(body)}"


def callback_href(interest):
    from urllib.parse import quote
    return f"/?interest={quote(interest)}#contact"


def ctas(o, where):
    c = o["contact"]
    return (f'    <div class="ctas">\n'
            f'      <a class="btn" href="{mailto(c["email_subject"], c["email_body"])}" data-cta>{E(c["email_label"])}</a>\n'
            f'      <a class="btn ghost2" href="{callback_href(c["interest"])}" data-cta>{E(c["callback_label"])}</a>\n'
            f'    </div>')


# ------------------------------------------------------------------ section renderers

def sec_always_never(b, o):
    al = "".join(f"<li>{rich(x)}</li>" for x in b["always"])
    nv = "".join(f"<li>{rich(x)}</li>" for x in b["never"])
    return (f'    <h2>{E(b["heading"])}</h2>\n'
            f'    <div class="an" role="group" aria-label="{E(b["heading"])}">\n'
            f'      <div class="yes"><h3>{E(b.get("always_label", "It Always"))}</h3><ul>{al}</ul></div>\n'
            f'      <div class="no"><h3>{E(b.get("never_label", "It Never"))}</h3><ul>{nv}</ul></div>\n'
            f'    </div>')


def find_clip(o, b, write):
    """The clip in the page folder, or one imported from b["import_from"]. Returns the file name or None."""
    folder = os.path.join(SITE, o["slug"])
    stem = os.path.splitext(b["file"])[0]
    for ext in AUDIO_TYPES:
        if os.path.exists(os.path.join(folder, stem + ext)):
            return stem + ext
    src = os.path.expanduser(b.get("import_from", ""))
    if not src or not os.path.isdir(src):
        return None
    found = sorted(p for p in glob.glob(os.path.join(src, "*"))
                   if os.path.splitext(p)[1].lower() in AUDIO_TYPES and "sample" in os.path.basename(p).lower())
    found.sort(key=lambda p: (os.path.splitext(p)[1].lower() != ".mp3", p))   # mp3 first: plays everywhere
    if not found:
        return None
    name = stem + os.path.splitext(found[0])[1].lower()
    if write:
        os.makedirs(folder, exist_ok=True)
        shutil.copyfile(found[0], os.path.join(folder, name))
        print(f"imported {found[0]} -> {o['slug']}/{name}  (listen to it before you commit)")
    return name


def sec_audio(b, o, write):
    clip = find_clip(o, b, write)
    out = [f'    <h2>{E(b["heading"] if clip else b.get("heading_no_audio", b["heading"]))}</h2>']
    if clip:
        mime = AUDIO_TYPES[os.path.splitext(clip)[1]]
        out.append(f'    <figure class="hear">\n'
                   f'      <audio controls preload="none" src="/{o["slug"]}/{clip}" type="{mime}"></audio>\n'
                   f'      <figcaption>{rich(b["caption"])}</figcaption>\n'
                   f'    </figure>')
    else:
        out.append(f'    <!-- offer-pages: audio slot for /{o["slug"]}/{E(b["file"])}; the player shows once the clip is in this folder -->')
    if b.get("transcript"):
        rows = "".join(f'<p><span class="who">{E(t["who"])}</span>{rich(t["says"])}</p>' for t in b["transcript"])
        out.append(f'    <div class="call" aria-label="{E(b.get("transcript_label", "An example call, written out"))}">'
                   f'<p class="small">{E(b.get("transcript_label", "An example call, written out"))}</p>{rows}</div>')
    if b.get("after"):
        out.append(f'    <p>{rich(b["after"])}</p>')
    return "\n".join(out)


def sec_sample(b, o):
    s = o["slug"]
    out = [f'    <h2>{E(b["heading"])}</h2>']
    if b.get("intro"):
        out.append(f'    <p>{rich(b["intro"])}</p>')
    out.append(f'    <figure class="sample">\n'
               f'      <a href="/{s}/{b["pdf"]}"><img src="/{s}/{b["image"]}" alt="{E(b["alt"])}" width="{b["width"]}" height="{b["height"]}" loading="lazy"></a>\n'
               f'      <figcaption>{rich(b["caption"])} <a href="/{s}/{b["pdf"]}">{E(b.get("pdf_label", "Open the full sample (PDF)"))}</a></figcaption>\n'
               f'    </figure>')
    if b.get("after"):
        out.append(f'    <p>{rich(b["after"])}</p>')
    return "\n".join(out)


def sec_steps(b, o):
    items = "\n".join(f"      <li>{rich(x)}</li>" for x in b["items"])
    intro = f'    <p>{rich(b["intro"])}</p>\n' if b.get("intro") else ""
    after = f'\n    <p>{rich(b["after"])}</p>' if b.get("after") else ""
    return f'    <h2>{E(b["heading"])}</h2>\n{intro}    <ol class="steps">\n{items}\n    </ol>{after}'


def sec_list(b, o):
    items = "\n".join(f"      <li>{rich(x)}</li>" for x in b["items"])
    intro = f'    <p>{rich(b["intro"])}</p>\n' if b.get("intro") else ""
    after = f'\n    <p>{rich(b["after"])}</p>' if b.get("after") else ""
    return f'    <h2>{E(b["heading"])}</h2>\n{intro}    <ul class="gets">\n{items}\n    </ul>{after}'


def sec_price(b, o):
    paras = "".join(f"<p>{rich(x)}</p>" for x in b["text"])
    return f'    <div class="card price"><h2>{E(b["heading"])}</h2>{paras}</div>'


def sec_faq(b, o):
    rows = "\n".join(f'      <details><summary>{E(q["q"])}</summary><p>{rich(q["a"])}</p></details>' for q in b["items"])
    return f'    <h2>{E(b["heading"])}</h2>\n    <div class="faq">\n{rows}\n    </div>'


def sec_contact(b, o):
    paras = "\n".join(f"    <p>{rich(x)}</p>" for x in b["text"])
    return (f'    <h2 id="start">{E(b["heading"])}</h2>\n{paras}\n{ctas(o, "end")}\n'
            f'    <p class="sign">Lane Davis II<br><span class="small">Founder, autoants · New Orleans · '
            f'<a href="tel:{PHONE_E164}">{PHONE}</a></span></p>')


def sec_examples(b, o):
    cards = "".join(f'<div class="ex"><h3>{E(x["who"])}</h3><p>{rich(x["text"])}</p></div>' for x in b["items"])
    after = f'\n    <p class="small">{rich(b["after"])}</p>' if b.get("after") else ""
    return f'    <h2>{E(b["heading"])}</h2>\n    <p>{rich(b["intro"])}</p>\n    <div class="exs">{cards}</div>{after}'


def sec_two_step(b, o):
    """The closing section as two cards (the free talk, then the paid assessment), so nobody mistakes one for the other."""
    cards = ""
    for c in b["cards"]:
        ask = f'<ul>{"".join(f"<li>{rich(x)}</li>" for x in c["ask"])}</ul>' if c.get("ask") else ""
        after = f'<p>{rich(c["after"])}</p>' if c.get("after") else ""
        cards += f'<div class="ts{" free" if c.get("free") else ""}"><span class="tag">{E(c["tag"])}</span><h3>{E(c["title"])}</h3><p>{rich(c["text"])}</p>{ask}{after}</div>'
    return (f'    <h2 id="start">{E(b["heading"])}</h2>\n    <p>{rich(b["intro"])}</p>\n    <div class="tss">{cards}</div>\n{ctas(o, "end")}\n'
            f'    <p class="sign">Lane Davis II<br><span class="small">Founder, autoants · New Orleans · '
            f'<a href="tel:{PHONE_E164}">{PHONE}</a></span></p>')


RENDER = {"examples": sec_examples, "two_step": sec_two_step, "always_never": sec_always_never, "sample": sec_sample, "steps": sec_steps, "list": sec_list,
          "price": sec_price, "faq": sec_faq, "contact": sec_contact}


# ------------------------------------------------------------------ the page

CSS = """<style>
  .ctas{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 8px}
  .btn.ghost2{background:transparent;color:var(--accent-ink);border:2px solid var(--accent)}
  .oneline{border-left:4px solid var(--accent);background:var(--soft);border-radius:0 12px 12px 0;padding:12px 16px;margin:16px 0 8px;font-weight:700;max-width:62ch}
  .steps{list-style:none;padding:0;margin:0 0 12px;counter-reset:s;display:flex;flex-direction:column;gap:10px}
  .steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px 14px 52px;margin:0;position:relative;max-width:none}
  .steps li::before{content:counter(s);position:absolute;left:14px;top:14px;width:26px;height:26px;border-radius:50%;background:var(--accent);color:var(--on-accent);font:800 14px/26px Onest,system-ui,sans-serif;text-align:center}
  .gets li{margin:.5em 0}
  .an{display:grid;grid-template-columns:1fr;gap:12px;margin:12px 0 8px}
  @media(min-width:640px){.an{grid-template-columns:1fr 1fr}}
  .an>div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;min-width:0}
  .an h3{margin:0 0 8px;font-size:17px}
  .an ul{list-style:none;padding:0;margin:0}
  .an li{position:relative;padding-left:26px;margin:.55em 0;max-width:none}
  .an li::before{position:absolute;left:0;top:0;font-weight:800;color:var(--forest)}
  .an .yes li::before{content:"\\2713"}
  .an .no li::before{content:"\\2715";color:var(--muted)}
  .hear{margin:12px 0 10px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
  .hear audio{display:block;width:100%}
  .hear figcaption{font-size:14px;color:var(--muted);margin-top:8px}
  .call{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0 10px;max-width:760px}
  .call p{margin:0 0 10px}
  .call p:last-child{margin:0}
  .call .who{display:block;font:700 11px/1.4 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--forest)}
  .call p.small{font-size:14px;color:var(--muted)}
  .sample{margin:12px 0 10px;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;max-width:820px}
  .sample img{display:block;width:100%;height:auto;border-bottom:1px solid var(--line)}
  .sample figcaption{font-size:14px;color:var(--muted);padding:10px 14px}
  .card.price{margin:28px 0 8px;max-width:820px}
  .card.price h2{margin:0 0 8px}
  .faq details{border-top:1px solid var(--line);padding:4px 0}
  .faq summary{cursor:pointer;font-weight:800;min-height:44px;display:flex;align-items:center}
  .faq details p{margin:4px 0 12px}
  .sign{margin-top:24px;font-weight:700}
</style>"""

# A page whose JSON has "photo" opens on a dark band with Lane's portrait and sets its heads in the home page's display
# face (Lane, 2026-12-17). Pages without it render exactly as before.
PHOTO_CSS = """<style>
  h1,h2,.ts h3,.ex h3{font-family:"Unbounded",system-ui,sans-serif;font-weight:700;letter-spacing:-.02em}
  main h2{font-size:clamp(21px,5.4vw,28px);line-height:1.2;margin-top:56px}
  .hero{background:#0b1712;color:#ebe8e2}
  .hero-in{max-width:1680px;margin:0 auto;padding:36px 20px 40px;display:grid;gap:28px}
  .hero .eyebrow{color:#3ddcae;margin:0}
  .hero h1{font-size:clamp(30px,8.4vw,54px);line-height:1.1;margin:14px 0 16px;max-width:13em;color:#fff}
  .hero .lede{color:rgba(235,232,226,.86);max-width:54ch;margin:0}
  .hero .btn{background:#3ddcae;color:#0b1712}
  .hero .btn.ghost2{background:transparent;color:#ebe8e2;border-color:rgba(235,232,226,.4)}
  .hero figure{margin:0;max-width:260px}
  .hero figure img{display:block;width:100%;height:auto;border-radius:14px}
  .hero figcaption{margin-top:10px;font:500 11px/1.5 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:rgba(235,232,226,.72)}
  @media(min-width:860px){.hero-in{padding:64px 64px 68px;grid-template-columns:minmax(0,1fr) minmax(240px,360px);align-items:center;gap:64px}.hero figure{max-width:none}}
  .exs,.tss{display:grid;gap:14px;margin:16px 0 10px}
  .ex,.ts{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px}
  .ex h3,.ts h3{font-size:16px;line-height:1.3;margin:0 0 8px}.ex p,.ts p{margin:0 0 8px}
  @media(min-width:700px){.exs,.tss{grid-template-columns:1fr 1fr}}
  @media(min-width:1180px){.exs{grid-template-columns:repeat(4,1fr)}}
  .ts.free{border:2px solid var(--forest);background:var(--soft)}
  .ts .tag{display:inline-block;font:700 12px/1 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;border:1px solid currentColor;border-radius:99px;padding:6px 10px;margin:0 0 12px;color:var(--muted)}
  .ts.free .tag{background:var(--forest);border-color:var(--forest);color:#fff}
  .ts ul{margin:4px 0 10px;padding-left:20px}.ts li{margin:.25em 0}
  .card.price h2{margin-top:0}
  #main{padding-top:0}
</style>"""

NAV = """<div class="sn"><div class="sn-in">
  <nav aria-label="Main">
    <a class="logo" href="/"><img class="wm" src="/brand/2026/autoants-logo.svg" alt="autoants home" width="193" height="30"></a>
    <div class="links"><a href="/about-lane/">About Lane</a><a href="/#services">Services</a><a href="/prices/">Pricing</a><a href="/faq/">FAQ</a></div>
    <a class="navphone" href="tel:+15044991194">(504) 499-1194</a>
    <details class="mmenu"><summary>Menu</summary><div class="mpanel"><a href="/about-lane/">About Lane</a><a href="/#services">Services</a><a href="/prices/">Pricing</a><a href="/faq/">FAQ</a><a href="/#contact" data-interest="Coffee or lunch">Get in touch</a></div></details>
  </nav>
</div></div>"""

MORE = """  <nav class="more" aria-label="Straight answers">
    <p class="small">More straight answers</p>
    <ul>
      <li><a href="/never/">What it never does</a></li>
      <li><a href="/tested/">How we test it</a></li>
      <li><a href="/your-data/">Your data</a></li>
      <li><a href="/plain-terms/">Terms</a></li>
      <li><a href="/about-lane/">About Lane</a></li>
    </ul>
  </nav>"""

FOOT = """<footer class="sf"><div class="sf-in">
  <div class="cols">
    <div><img src="/brand/2026/autoants-logo-reverse.svg" alt="autoants" width="154" height="24" style="height:24px;width:auto;display:block;margin-bottom:14px"><p>autoants · AI consulting &amp; implementation · New Orleans.</p></div>
    <div><h4>Work with me</h4><a href="/services.html">Services</a><a href="/prices/">Prices</a><a href="/assessment/">AI Opportunity Assessment</a><a href="/who-we-help.html">Who I help</a><a href="/larger-companies/">Larger companies</a><a href="/buyers/">Business buyers</a><a href="/refer/">Refer a business</a></div>
    <div><h4>Straight answers</h4><a href="/how-it-works/">How it works</a><a href="/faq/">Questions</a><a href="/never/">What it never does</a><a href="/your-data/">Your data</a><a href="/works-with/">What it connects to</a><a href="/plain-terms/">Terms</a></div>
    <div><h4>Built here</h4><a href="/ai-index/">AI Recommendation Index</a><a href="/nola/">New Orleans guides</a><a href="/hvac/">For HVAC companies</a><a href="/plumbing/">For plumbers</a><a href="/roofing/">For roofers</a><a href="/electrical/">For electricians</a></div>
  </div>
  <div class="base"><span>Call <a href="tel:+15044991194">(504) 499-1194</a> · <a href="mailto:hello@autoants.com">hello@autoants.com</a></span><span><a href="/about-lane/">About Lane</a> · <a href="/privacy.html">Privacy</a> · <a href="/facts/">Facts</a> · <a href="/follow/">Follow</a> · <a href="https://www.instagram.com/autoants/" rel="me noopener" target="_blank">Instagram</a></span></div>
</div></footer>"""


def schema(o):
    faq = next((b for b in o["sections"] if b["type"] == "faq"), None)
    graph = [{
        "@type": "Service", "name": o["name"], "serviceType": o["service_type"], "url": BASE + o["slug"] + "/",
        "description": o["description"],
        "provider": {"@type": "Organization", "@id": BASE + "#business", "name": "autoants", "legalName": "AutoAnts LLC",
                     "url": BASE, "email": EMAIL, "telephone": PHONE_E164,
                     "founder": {"@type": "Person", "@id": BASE + "about-lane/#lane", "name": "Lane Davis II"}},
        "areaServed": [{"@type": "City", "name": "New Orleans"}, {"@type": "State", "name": "Louisiana"}],
        "audience": {"@type": "BusinessAudience", "audienceType": o["audience"]},
    }]
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": plain(q["a"])}}
            for q in faq["items"]]})
    return {"@context": "https://schema.org", "@graph": graph}


def build(o, write):
    s = o["slug"]
    listed = bool(o.get("listed", False))
    robots = "" if listed else '\n<meta name="robots" content="noindex, follow">'
    og_img = BASE + (f'{s}/{o["og_image"]}' if o.get("og_image") else "brand/2026/web/og-image.png")
    parts = []
    for b in o["sections"]:
        parts.append(sec_audio(b, o, write) if b["type"] == "audio" else RENDER[b["type"]](b, o))
    oneline = f'\n    <p class="oneline">{rich(o["one_line"])}</p>' if o.get("one_line") else ""
    body = "\n\n".join(parts)
    top = (f'<div class="wrap">\n  <main id="main">\n    <p class="eyebrow">{E(o["eyebrow"])}</p>\n    <h1>{E(o["h1"])}</h1>\n'
           f'    <p class="lede">{rich(o["lede"])}</p>{oneline}\n{ctas(o, "top")}\n\n')
    css, fonts, ph = CSS, "", o.get("photo")
    if ph:
        css, fonts = CSS + "\n" + PHOTO_CSS, "&family=Unbounded:wght@700"
        top = (f'<main id="main">\n<section class="hero"><div class="hero-in">\n  <div>\n    <p class="eyebrow">{E(o["eyebrow"])}</p>\n'
               f'    <h1>{E(o["h1"])}</h1>\n    <p class="lede">{rich(o["lede"])}</p>\n{ctas(o, "top")}\n  </div>\n'
               f'  <figure><img src="{E(ph["src"])}" alt="{E(ph["alt"])}" width="{ph["width"]}" height="{ph["height"]}"><figcaption>{E(ph["caption"])}</figcaption></figure>\n'
               f'</div></section>\n<div class="wrap">\n')
    end = "</main>" if not ph else ""
    close = "</div>" if not ph else "</div></main>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(o["title"])} · autoants</title>
<meta name="description" content="{E(o["description"])}">{robots}
<link rel="canonical" href="{BASE}{s}/">
<meta property="og:title" content="{E(o["title"])} · autoants">
<meta property="og:description" content="{E(o["og_description"])}">
<meta property="og:url" content="{BASE}{s}/">
<meta property="og:type" content="website">
<meta property="og:image" content="{og_img}">
<meta name="theme-color" content="#f7f5f0">
<link rel="icon" href="/brand/2026/web/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/brand/2026/web/apple-touch-icon.png">
<link rel="icon" href="/brand/2026/web/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300..500;1,6..72,300..500&family=Onest:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700{fonts}&display=swap">
<link rel="stylesheet" href="/assets/trust.css">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{json.dumps(schema(o), ensure_ascii=False)}</script>
{css}
<!-- Built by brand/pages/offer_pages.py from brand/pages/offers/{s}.json; edit that, not this file. -->
</head>
<body>
{NAV}
{top}{body}
{"  " + end if end else ""}
{MORE}
{close}
<script src="/assets/v.js" defer></script>
{FOOT}
</body>
</html>
"""


# ------------------------------------------------------------------ sitemap and checks

def sitemap_sync(offers, write):
    p = os.path.join(SITE, "sitemap.xml")
    sm = open(p, encoding="utf-8").read()
    new = sm
    for o in offers:
        url = f"{BASE}{o['slug']}/"
        line = f"  <url><loc>{url}</loc><priority>0.6</priority></url>\n"
        has = f"<loc>{url}</loc>" in new
        if o.get("listed") and not has:
            new = new.replace("</urlset>", line + "</urlset>")
        elif not o.get("listed") and has:
            new = re.sub(r"[ \t]*<url><loc>" + re.escape(url) + r"</loc>.*?</url>\n?", "", new)
    if write and new != sm:
        open(p, "w", encoding="utf-8").write(new)
        print("sitemap.xml updated")
    return new


def visible_text(src):
    src = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", src)
    src = re.sub(r"(?s)<!--.*?-->", " ", src)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", src)))


def target_exists(href, pending):
    p = href.split("#")[0].split("?")[0].lstrip("/")
    cands = [p + "index.html"] if (not p or p.endswith("/")) else [p, p + "/index.html"]
    return any(c in pending or os.path.exists(os.path.join(SITE, c)) for c in cands)


def check(offers, outputs, sitemap_text):
    errs = []
    llms = open(os.path.join(SITE, "llms.txt"), encoding="utf-8").read()
    others = [p for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True)
              if "/node_modules/" not in p]
    for o in offers:
        rel = f"{o['slug']}/index.html"
        src = outputs[rel]
        text = visible_text(src)
        url = f"{BASE}{o['slug']}/"
        # listed / unlisted
        noindex = '<meta name="robots" content="noindex' in src
        if o.get("listed"):
            if noindex:
                errs.append(f"{rel}: listed but still noindex")
            if f"<loc>{url}</loc>" not in sitemap_text:
                errs.append(f"{rel}: listed but not in sitemap.xml")
        else:
            if not noindex:
                errs.append(f"{rel}: unlisted but missing noindex")
            if f"<loc>{url}</loc>" in sitemap_text:
                errs.append(f"{rel}: unlisted but in sitemap.xml")
            if f"/{o['slug']}/" in llms:
                errs.append(f"{rel}: unlisted but named in llms.txt")
            for p in others:
                r = os.path.relpath(p, SITE)
                if r == rel or r.startswith(o["slug"] + "/") or r.startswith("brand/pages/offers/"):
                    continue
                if re.search(r'href="(?:https://autoants\.com)?/' + re.escape(o["slug"]) + r'/', open(p, encoding="utf-8", errors="ignore").read()):
                    errs.append(f"{rel}: unlisted but linked from {r}")
        # copy rules
        for pat in BANNED:
            for m in re.finditer(pat, text, re.I):
                errs.append(f"{rel}: {pat!r} in ...{text[max(0, m.start() - 50): m.end() + 50]}...")
        for m in MONEY.finditer(text):
            errs.append(f"{rel}: a dollar amount ({m.group(0)}); offer pages carry no number until Lane sets one "
                        f"and it is on /prices/")
        # JSON-LD parses and the FAQ matches the page
        for m in re.finditer(r'(?s)<script type="application/ld\+json">(.*?)</script>', src):
            try:
                ld = json.loads(m.group(1))
            except ValueError as e:
                errs.append(f"{rel}: JSON-LD does not parse: {e}")
                continue
            for node in ld.get("@graph", []):
                if node.get("@type") == "FAQPage":
                    for q in node["mainEntity"]:
                        if html.unescape(q["name"]) not in text or q["acceptedAnswer"]["text"] not in text:
                            errs.append(f"{rel}: FAQ JSON-LD and page differ on {q['name']!r}")
        # links and files
        for href in re.findall(r'(?:href|src)="(/[^"]*)"', src):
            if not target_exists(href, outputs):
                errs.append(f"{rel}: link to a missing page or file: {href}")
        # headings in Title Case (small words may stay lower)
        small = {"a", "an", "the", "and", "or", "of", "for", "to", "in", "on", "at", "by", "it", "is", "as", "from", "with"}
        for h in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", src):
            words = re.findall(r"[A-Za-z][\w'’-]*", html.unescape(re.sub(r"<[^>]+>", "", h)))
            low = [w for i, w in enumerate(words) if w[0].islower() and (i == 0 or w.lower() not in small)]
            if low:
                errs.append(f"{rel}: heading not in Title Case: {h!r} ({', '.join(low)})")
    return errs


def house_rules(paths):
    if not os.path.exists(HOUSE_RULES):
        print(f"note: {HOUSE_RULES} not found; house rules not run (set HOUSE_RULES=/path/to/house_rules.py)")
        return []
    r = subprocess.run([sys.executable, HOUSE_RULES, "check", "--scope", "customer", *paths],
                       capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out)
    return [] if r.returncode == 0 else [f"house_rules.py blocked (exit {r.returncode}); see above"]


def main():
    args = sys.argv[1:]
    only_check = "--check" in args
    only = args[args.index("--only") + 1] if "--only" in args else None
    offers = []
    for p in sorted(glob.glob(os.path.join(OFFERS, "*.json"))):
        o = json.load(open(p, encoding="utf-8"))
        if os.path.splitext(os.path.basename(p))[0] != o["slug"]:
            sys.exit(f"{p}: file name and slug differ")
        offers.append(o)
    if only:
        offers = [o for o in offers if o["slug"] == only] or sys.exit(f"no offer called {only}")
    outputs, errs = {}, []
    for o in offers:
        rel = f"{o['slug']}/index.html"
        path = os.path.join(SITE, rel)
        outputs[rel] = dark_palette.convert_html(build(o, write=not only_check), path)
        if only_check:
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != outputs[rel]:
                errs.append(f"{rel} is out of date: run brand/pages/offer_pages.py")
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8").write(outputs[rel])
            print(f"wrote {rel} ({'listed' if o.get('listed') else 'unlisted'})")
    sm = sitemap_sync(offers, write=not only_check)
    errs += check(offers, outputs, sm)
    errs += house_rules([os.path.join(SITE, r) for r in outputs] +
                        [p for p in glob.glob(os.path.join(OFFERS, "samples", "*.html"))])
    for e in errs:
        print("PROBLEM:", e)
    print("checks:", "FAILED" if errs else "passed", f"({len(errs)} problems, {len(offers)} offer pages)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
