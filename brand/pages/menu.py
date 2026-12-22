#!/usr/bin/env python3
"""Put the one site menu on every public page: About Lane, AI Opportunity Assessment, Prices, FAQs.

    python3 brand/pages/menu.py          # write
    python3 brand/pages/menu.py --check  # list pages whose menu differs

Run it after any page builder. Pages marked noindex keep their own menus. Safe to run twice.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MENU = [("about-lane/", "About Lane"), ("assessment/", "AI Opportunity Assessment"), ("prices/", "Prices"), ("faq/", "FAQs")]
BOOK = "/?interest=AI%20Opportunity%20Assessment#contact"
CSS = '<link rel="stylesheet" href="/assets/menu.css">\n'


def links(page, base="/"):
    cur = ' aria-current="page"'
    return "".join(f'<a href="{base}{h}"{cur if page == h + "index.html" else ""}>{t}</a>' for h, t in MENU)


def apply(page, t):
    base = "" if page == "index.html" else "/"
    m = re.search(r"<nav\b.*?</nav>", t, re.S)
    if not m:
        return t
    if 'class="sn"' in t or page == "index.html":
        t = re.sub(r'(<(div|nav) class="links"[^>]*>).*?(</\2>)', lambda k: k[1] + links(page, base) + k[3], t, count=1, flags=re.S)
        t = re.sub(r'(<div class="mpanel">)(?:<a href="[^"]*(?:about-lane|assessment|prices|faq)/"[^>]*>[^<]*</a>)+',
                   lambda k: k[1] + links(page, base), t, count=1)
    elif "ghost" in m[0]:
        logo = re.search(r"<a\b(?![^>]*ghost).*?</a>", m[0], re.S)
        if not logo:
            return t
        head = re.match(r"<nav[^>]*>", m[0])[0]
        nav = (f'{head}\n    {logo[0]}\n    <div class="m4">{links(page)}</div>\n    <details class="mmenu"><summary>Menu</summary>'
               f'<div class="mpanel">{links(page)}<a href="{BOOK}">Book the assessment</a>'
               f'<a href="tel:+15044991194">Call (504) 499-1194</a></div></details>\n  </nav>')
        t = t.replace(m[0], nav, 1)
        if "assets/menu.css" not in t:
            t = t.replace("</head>", CSS + "</head>", 1)
    return re.sub(r'(<a href="[^"]*faq/">)Questions</a>', r"\1FAQs</a>", t)


def main():
    check, n = "--check" in sys.argv, 0
    for f in sorted(glob.glob(os.path.join(ROOT, "**/*.html"), recursive=True)):
        page = os.path.relpath(f, ROOT)
        t = open(f, encoding="utf-8").read()
        if page.startswith("brand/") or re.search(r'name="robots"[^>]*noindex', t):
            continue
        new = apply(page, t)
        if new != t:
            n += 1
            if check:
                print("differs:", page)
            else:
                open(f, "w", encoding="utf-8").write(new)
    print(f"menu: {n} page(s) {'differ' if check else 'updated'}")
    return 1 if check and n else 0


if __name__ == "__main__":
    sys.exit(main())
