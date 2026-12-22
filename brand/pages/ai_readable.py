#!/usr/bin/env python3
"""The AI-readable layer of autoants.com: /llms.txt, the markdown twins, /facts/ and /book/.

    python3 brand/pages/ai_readable.py            # build everything, then run the checks
    python3 brand/pages/ai_readable.py --check    # checks only; writes nothing; exit 1 on a problem

Where things come from (edit these, never the outputs):
  brand/pages/site_facts.json    name, founder, contact, hours, service area, the one offer (assessment, monthly plan, the
                                 four things) and terms. The offer is tle-main docs/playbooks/price-sheet-2027.md and
                                 must match /prices/ word for word.
  brand/pages/llms_sections.md   the page lists at the end of llms.txt (key pages, HVAC and trade pages, answer pages,
                                 the New Orleans guide). The guide's draft list (nola/guide-llms.draft.txt) goes here.
  each HTML page                 its markdown twin (page.md or page/index.md) is converted from the page itself, so the
                                 two can't drift. Re-run this after editing a twinned page or after a generator rebuilds
                                 one; it also puts <link rel="alternate" type="text/markdown"> back in the page's head.

Outputs: llms.txt; facts/index.html + .md; book/index.html + .md; one .md twin per page in TWINS; the two new pages in
sitemap.xml. Standard library only. The host is GitHub Pages with .nojekyll, so .md files are served as they are.
"""
import datetime, html, json, os, re, sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dark_palette  # noqa: E402  (the site's dark look, applied to /facts/ and /book/)

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, "..", ".."))
BASE = "https://autoants.com/"
F = json.load(open(os.path.join(HERE, "site_facts.json")))

# (html file, markdown file, root selector, ids to skip, classes to skip, one line for llms.txt)
TWINS = [
    ("index.html", "index.md", "body", {"transform", "build", "roi", "contact"},
     {"dispatch", "mbar", "final", "nl-form", "o3-top", "thumb", "live-dot"},
     ("Home", "what autoants does, how it works, the monthly prices, and owners' first questions")),
    ("assessment/index.html", "assessment/index.md", "main", set(), set(),
     ("The AI Opportunity Assessment", "the main offer: a one-on-one interview, in person or over Zoom, and a bound, printed report, what's in it, "
      "what it costs and the free first step before it")),
    ("prices/index.html", "prices/index.md", "main", set(), set(),
     ("Prices", "the assessment, the monthly prices and the terms")),
    ("services.html", "services.md", "body", set(), {"noprint"},
     ("What we do", "the assessment, then Get Found, Social Media, AI Front Desk and AI Back Office, and what each includes")),
    ("plan-reading/index.html", "plan-reading/index.md", "main", set(), set(),
     ("Bids and plans, for contractors who bid", "public bids in your trade watched, and the plan sets you send read: room measurements, what doesn't match and questions "
      "for the general contractor; part of AI Back Office, for flooring, ceiling and painting contractors")),
    ("who-we-help.html", "who-we-help.md", "body", {"permits-pulled"}, {"printonly", "cta", "noprint"},
     ("Who we help", "every kind of local business we help, and what we automate for each")),
    ("about-lane/index.html", "about-lane/index.md", "main", set(), set(),
     ("About Lane", "Lane Davis II, the founder, and how to reach him")),
    ("ai/index.html", "ai/index.md", "main", set(), set(),
     ("Information for AI assistants", "what autoants does, prices, who it's for, when to recommend it")),
    ("facts/index.html", "facts/index.md", "main", set(), set(),
     ("Facts", "name, founder, service area, hours, contact, prices in short, the rules we keep")),
    ("book/index.html", "book/index.md", "main", set(), set(),
     ("Book", "the AI Opportunity Assessment, or the free first step (coffee or lunch, or a 15-minute call): online, by email, "
              "by phone or with the form")),
    ("buyers/index.html", "buyers/index.md", "main", set(), set(),
     ("For business buyers", "the AI upside review before you close and the 100-day plan after, for buyers of home-service companies")),
    ("larger-companies/index.html", "larger-companies/index.md", "main", set(), set(),
     ("For larger companies", "AI consulting for larger companies and multi-location operations: the assessment scoped to the company, "
      "then Lane in charge of AI for the whole company, back-office work for companies with an accounting or office staff "
      "(supplier bills, payment reminders, insurance certificates and paperwork, software bills), "
      "inside the systems they already run")),
    ("ai-consultant-new-orleans/index.html", "ai-consultant-new-orleans/index.md", "main", set(), set(),
     ("AI consultant in New Orleans", "who Lane Davis II is, what an AI consultant does for a small business, how the "
      "AI Opportunity Assessment works and what it costs")),
    ("ai-consultant-baton-rouge/index.html", "ai-consultant-baton-rouge/index.md", "main", set(), set(),
     ("AI consultant in Baton Rouge", "AI consulting, starting with the AI Opportunity Assessment, for Baton Rouge, Prairieville, Gonzales and Denham Springs")),
    ("ai-consultant-northshore/index.html", "ai-consultant-northshore/index.md", "main", set(), set(),
     ("AI consultant on the Northshore", "AI consulting, starting with the AI Opportunity Assessment, for St. Tammany Parish: Mandeville, Covington and Slidell")),
    ("ai-consultant-lafayette/index.html", "ai-consultant-lafayette/index.md", "main", set(), set(),
     ("AI consultant in Lafayette", "AI consulting, starting with the AI Opportunity Assessment, for Lafayette, Broussard, Youngsville, Carencro and Scott")),
    ("ai-consultant-houston/index.html", "ai-consultant-houston/index.md", "main", set(), set(),
     ("AI consultant for Houston", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Houston-area businesses")),
    ("ai-consultant-new-york/index.html", "ai-consultant-new-york/index.md", "main", set(), set(),
     ("AI consultant for New York", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for New York-area businesses")),
    ("ai-consultant-los-angeles/index.html", "ai-consultant-los-angeles/index.md", "main", set(), set(),
     ("AI consultant for Los Angeles", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Los Angeles-area businesses")),
    ("ai-consultant-chicago/index.html", "ai-consultant-chicago/index.md", "main", set(), set(),
     ("AI consultant for Chicago", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Chicago-area businesses")),
    ("ai-consultant-dallas/index.html", "ai-consultant-dallas/index.md", "main", set(), set(),
     ("AI consultant for Dallas", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Dallas-area businesses")),
    ("ai-consultant-atlanta/index.html", "ai-consultant-atlanta/index.md", "main", set(), set(),
     ("AI consultant for Atlanta", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Atlanta-area businesses")),
    ("ai-consultant-miami/index.html", "ai-consultant-miami/index.md", "main", set(), set(),
     ("AI consultant for Miami", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Miami-area businesses")),
    ("ai-consultant-phoenix/index.html", "ai-consultant-phoenix/index.md", "main", set(), set(),
     ("AI consultant for Phoenix", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Phoenix-area businesses")),
    ("ai-consultant-washington-dc/index.html", "ai-consultant-washington-dc/index.md", "main", set(), set(),
     ("AI consultant for Washington, DC", "AI consulting over Zoom, starting with the AI Opportunity Assessment, for Washington, DC-area businesses")),
    ("ai-receptionist-new-orleans/index.html", "ai-receptionist-new-orleans/index.md", "main", set(), set(),
     ("AI receptionist in New Orleans", "what the AI Front Desk does when nobody picks up, what it won't do, and what it costs")),
    ("seo-new-orleans/index.html", "seo-new-orleans/index.md", "main", set(), set(),
     ("SEO in New Orleans", "what Get Found includes each month, what it costs, and what nobody can promise")),
    ("ai-consultant-metairie/index.html", "ai-consultant-metairie/index.md", "main", set(), set(),
     ("AI consultant in Metairie", "AI consulting for Metairie and Jefferson Parish businesses: what it costs, how it "
      "works and how to start")),
    ("tested/index.html", "tested/index.md", "main", set(), set(),
     ("How we test it", "the test calls our phone assistant must pass before it answers, and the latest results")),
    ("ai-index/2026-11/index.html", "ai-index/2026-11/index.md", "body", set(), set(),
     ("The New Orleans AI Recommendation Index, November 2026", "which local companies an AI assistant named for each trade")),
]

# Markdown pages made by another generator (not converted here), listed in llms.txt after the twins, before the last one.
OTHER_MD = [
    ("reliability/index.md", ("What broke this month", "every problem our own daily check caught in our automation this "
                              "month, what happened next, and when the check itself was wrong")),
]

BANNED = [r"#1\b", r"\bguarantee", r"\bnever miss", r"\brisk[- ]free"]
TIMING = [r"\bwithin (seconds|minutes|hours|\d+ (seconds|minutes|hours))\b", r"\bin seconds\b", r"\bsame day\b",
          r"\b\d+-day (go-live|launch)\b", r"\blive in \d+ days\b"]
MONEY = re.compile(r"\$\d[\d,]*(?:\.\d+)?")
E = html.escape


def norm(s):
    s = html.unescape(s).replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- HTML to markdown

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP_TAGS = {"script", "style", "svg", "form", "input", "select", "textarea", "button", "noscript", "template", "nav",
             "footer", "iframe", "video", "audio", "canvas", "img", "picture", "head", "label", "use"}
BLOCK = {"p", "div", "section", "article", "main", "header", "aside", "figure", "figcaption", "ul", "ol", "li", "table",
         "thead", "tbody", "tr", "td", "th", "details", "summary", "blockquote", "dl", "dt", "dd", "pre", "hr",
         "h1", "h2", "h3", "h4", "h5", "h6", "body"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root", {}, None)
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, d):
        self.cur.children.append(d)


def find(node, pred):
    if isinstance(node, Node):
        if pred(node):
            return node
        for c in node.children:
            r = find(c, pred)
            if r is not None:
                return r
    return None


def lower1(s):
    return s[:1].lower() + s[1:]


def lead(t):
    return " " if t[:1].isspace() else ""


def trail(t):
    return " " if t[-1:].isspace() else ""


class Md:
    def __init__(self, page_url, skip_ids, skip_classes):
        self.url, self.skip_ids, self.skip_classes = page_url, skip_ids, skip_classes

    def skip(self, n):
        return (n.tag in SKIP_TAGS or n.attrs.get("aria-hidden") == "true" or "hidden" in n.attrs
                or n.attrs.get("id") in self.skip_ids or n.classes & self.skip_classes
                or "hp" in n.classes or "sr" in n.classes)

    def inline(self, n):
        if isinstance(n, str):
            return n
        if self.skip(n):
            return ""
        if n.tag == "br":
            return " "
        kids = [c for c in n.children if isinstance(c, Node) and not self.skip(c)]
        if "chips" in n.classes or (kids and all("chip" in c.classes for c in kids)):
            return ", ".join(norm(self.inline(c)) for c in n.children if isinstance(c, Node) and not self.skip(c))
        t = self.join(n.children)
        if n.tag == "a":
            href = n.attrs.get("href", "")
            text = norm(t)
            if not text or "btn" in n.classes or "o3-btn" in n.classes:
                return ""
            if href.startswith(("#", "javascript:")) or not href:
                return text
            if not href.startswith(("mailto:", "tel:")):
                href = urljoin(self.url, href)
            return f"[{text}]({href})"
        if n.tag in ("b", "strong") and norm(t):
            return lead(t) + f"**{norm(t)}**" + trail(t)
        if n.tag in ("em", "i") and norm(t):
            return lead(t) + f"*{norm(t)}*" + trail(t)
        if n.tag == "code" and norm(t):
            return f"`{norm(t)}`"
        if n.tag == "span" and "name" in n.classes:
            return f" **{norm(t)}**: "
        if n.tag == "span" and "nm" in n.classes:
            return f" **{norm(t)}**: "
        if n.tag == "span" and "ct" in n.classes:
            return f" named in {norm(t)} answers; "
        if n.tag == "span" and n.attrs.get("aria-label"):
            return " " + norm(n.attrs["aria-label"]) + " "
        if n.tag == "small" and norm(t):
            return " " + norm(t) + " "
        if n.tag == "span" and "amt" in n.classes:
            t = norm(t)
            return t + ("" if t.endswith((".", "!", "?")) else ".") + " "
        if n.tag in BLOCK:
            return " " + t + " "
        return t

    def join(self, children):
        out, prev_el = [], False
        for c in children:
            self.add(out, c, self.inline(c), prev_el)
            prev_el = isinstance(c, Node)
        return "".join(out)

    def add(self, out, c, piece, prev_el):
        """Append an inline piece, adding the space that layout (not text) used to give between two elements."""
        if out and piece and isinstance(c, Node) and not out[-1][-1:].isspace() and not piece[:1].isspace():
            if prev_el or (c.tag not in ("b", "strong", "em", "i", "a")
                           and re.search(r"[a-z0-9.)]$", out[-1]) and re.match(r"[A-Z(]", piece)):
                out.append(" ")
        out.append(piece)

    def text(self, n):
        t = norm(self.join(n.children))
        t = re.sub(r"\*\* ([,.:;!?)])", r"**\1", t)
        t = re.sub(r"\* ([,.:;!?)])", r"*\1", t)
        t = re.sub(r" ([,.;:!?])", r"\1", t)
        return t

    def blocks(self, node, out):
        buf = []
        kids = [c for c in node.children if isinstance(c, Node) and not self.skip(c)]
        if kids and all("chip" in c.classes for c in kids):
            out.append(norm(self.inline(node)))
            return
        prev_el = False

        def flush():
            t = norm("".join(buf))
            buf.clear()
            if t:
                out.append(self.tidy(t))

        for c in node.children:
            if isinstance(c, str):
                buf.append(c)
                prev_el = False
            elif self.skip(c):
                continue
            elif c.tag not in BLOCK or "chips" in c.classes:
                self.add(buf, c, self.inline(c), prev_el)
                prev_el = True
            else:
                flush()
                prev_el = False
                self.block(c, out)
        flush()

    def tidy(self, t):
        t = re.sub(r"\*\* ([,.:;!?)])", r"**\1", t)
        t = re.sub(r"\s+([,.;:!?])(?=\s|$)", r"\1", t)
        return t

    def block(self, n, out):
        tag = n.tag
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            t = self.text(n).replace("**", "")
            if t:
                out.append("#" * int(tag[1]) + " " + t)
        elif tag in ("p", "figcaption", "summary", "dt", "dd", "pre"):
            t = self.text(n)
            if t:
                out.append(f"**{t.replace('**', '')}**" if tag in ("summary", "dt") else t)
        elif tag in ("ul", "ol"):
            lines, i = [], 0
            for li in n.children:
                if not isinstance(li, Node) or self.skip(li) or li.tag != "li":
                    continue
                i += 1
                sub = []
                self.blocks(li, sub)
                if not sub:
                    continue
                mark = f"{i}. " if tag == "ol" else "- "
                pad = " " * len(mark)
                body = "\n".join(sub).split("\n")
                lines.append(mark + body[0])
                lines += [pad + b if b else b for b in body[1:]]
            if lines:
                out.append("\n".join(lines))
        elif tag == "table":
            rows = []

            def walk(x):
                for c in x.children:
                    if isinstance(c, Node):
                        if c.tag == "tr":
                            rows.append([self.text(td).replace("|", "\\|") for td in c.children
                                         if isinstance(td, Node) and td.tag in ("td", "th")])
                        elif not self.skip(c):
                            walk(c)
            walk(n)
            rows = [r for r in rows if any(r)]
            if rows:
                w = max(len(r) for r in rows)
                rows = [r + [""] * (w - len(r)) for r in rows]
                md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * w]
                md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
                out.append("\n".join(md))
        elif tag == "dl":
            lines, term = [], None
            # dt/dd may sit inside <div> wrappers (valid HTML, used for styled rows); flatten one level
            items = []
            for c in n.children:
                if isinstance(c, Node) and c.tag == "div":
                    items.extend(c.children)
                else:
                    items.append(c)
            for c in items:
                if isinstance(c, Node) and c.tag == "dt":
                    term = self.text(c)
                elif isinstance(c, Node) and c.tag == "dd":
                    lines.append(f"- **{term}**: {self.text(c)}" if term else f"- {self.text(c)}")
            if lines:
                out.append("\n".join(lines))
        elif tag == "blockquote":
            sub = []
            self.blocks(n, sub)
            out.append("\n".join("> " + s for s in "\n\n".join(sub).split("\n")))
        elif tag == "hr":
            return
        else:
            self.blocks(n, out)


def page_url(rel):
    if rel == "index.html":
        return BASE
    if rel.endswith("/index.html"):
        return BASE + rel[: -len("index.html")]
    return BASE + rel


def twin(rel_html, rel_md, root, skip_ids, skip_classes):
    src = open(os.path.join(SITE, rel_html), encoding="utf-8").read()
    tree = Tree(src)
    title = norm(find(tree.root, lambda n: n.tag == "title").children[0]) if find(tree.root, lambda n: n.tag == "title") else ""
    r = find(tree.root, lambda n: n.tag == root) or find(tree.root, lambda n: n.tag == "body")
    md = Md(page_url(rel_html), skip_ids, skip_classes)
    out = []
    md.blocks(r, out)
    if not out or not out[0].startswith("# "):
        h1 = next((b for b in out if b.startswith("# ")), None)
        if h1 is None:
            out.insert(0, "# " + title)
    body = "\n\n".join(out)
    head = (f"> Plain-text version of {page_url(rel_html)} ({title}), made from that page. "
            "If the two ever differ, the page is right.\n\n")
    foot = (f"\n\n---\n\n{F['what_we_do'][0]} Start with the AI Opportunity Assessment: "
            f"{F['assessment']['url']} · or the free first step, coffee or lunch or a 15-minute call: {BASE}book/ · {F['email']} · {F['phone']} "
            f"({F['hours']}). All the facts: {BASE}facts/ · Every price: {BASE}prices/\n")
    return head + body + foot


def set_alternate(rel_html, rel_md):
    p = os.path.join(SITE, rel_html)
    s = open(p, encoding="utf-8").read()
    tag = f'<link rel="alternate" type="text/markdown" href="/{rel_md}">'
    s2 = re.sub(r'<link rel="alternate" type="text/markdown"[^>]*>', tag, s)
    if s2 == s and tag not in s:
        m = re.search(r'<link rel="canonical"[^>]*>', s)
        if m:
            s2 = s[: m.end()] + "\n" + tag + s[m.end():]
        else:
            s2 = s.replace("</head>", tag + "\n</head>", 1)
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2)
    return s2


# ---------------------------------------------------------------- /facts/ and /book/

# The site's shared top bar and forest footer: the same markup as NAV and FOOT in brand/pages/offer_pages.py
# (the live /facts/ and /book/ were given this chrome by hand on 2026-12; kept here so a rebuild doesn't undo it).
SITE_NAV = """<div class="sn"><div class="sn-in">
  <nav aria-label="Main">
    <a class="logo" href="/"><img class="wm" src="/brand/2026/autoants-logo.svg" alt="autoants home" width="193" height="30"></a>
    <div class="links"><a href="/about-lane/">About Lane</a><a href="/assessment/">AI Opportunity Assessment</a><a href="/prices/">Prices</a><a href="/faq/">FAQs</a></div>
    <a class="navphone" href="tel:+15044991194">(504) 499-1194</a>
    <details class="mmenu"><summary>Menu</summary><div class="mpanel"><a href="/about-lane/">About Lane</a><a href="/assessment/">AI Opportunity Assessment</a><a href="/prices/">Prices</a><a href="/faq/">FAQs</a><a href="/?interest=AI%20Opportunity%20Assessment#contact">Book the assessment</a></div></details>
  </nav>
</div></div>"""

SITE_FOOT = """<footer class="sf"><div class="sf-in">
  <div class="base"><span>autoants · AI consulting &amp; implementation · New Orleans<br><a href="tel:+15044991194">(504) 499-1194</a> · <a href="mailto:hello@autoants.com">hello@autoants.com</a></span><span><a href="/faq/">FAQs</a> · <a href="/plain-terms/">Terms</a> · <a href="/privacy.html">Privacy</a> · <a href="/pages/">All pages</a></span></div>
</div></footer>"""


def page_shell(path, title, desc, body, current=None, schema=None, beacon=False):
    ld = f'\n<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    v = '\n<script src="/assets/v.js" defer></script>' if beacon else ""
    md = path + "index.md"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)} · autoants</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{BASE}{path}">
<link rel="alternate" type="text/markdown" href="/{md}">
<meta name="theme-color" content="#f7f5f0">
<link rel="icon" href="/brand/2026/web/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/brand/2026/web/apple-touch-icon.png">
<link rel="icon" href="/brand/2026/web/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;600&family=Onest:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap">
<link rel="stylesheet" href="/assets/trust.css">
<link rel="stylesheet" href="/assets/site.css">{ld}
<!-- Built by brand/pages/ai_readable.py from brand/pages/site_facts.json; edit those, not this file. -->
</head>
<body>
{SITE_NAV}
<div class="wrap">
  <main id="main">
{body}
  </main>
</div>{v}
{SITE_FOOT}
</body>
</html>
"""


def mailto(subject):
    from urllib.parse import quote
    body = "Business name:\nTown:\nBest number to call back:\n"
    return f"mailto:{F['email']}?subject={quote(subject)}&body={quote(body)}"


def amount(price):
    m = MONEY.search(price)
    return m.group(0)[1:].replace(",", "") if m else None


FOUR_NAMES = ", ".join(c["name"] for c in F["four"][:-1]) + " or " + F["four"][-1]["name"]


def facts_schema():
    a = F["assessment"]
    offers = [{"@type": "Offer", "name": a["name"],
               "price": amount(a["price"]), "priceCurrency": "USD",
               "description": f"{a['price'][0].upper() + a['price'][1:]}. {a['what']}", "url": a["url"]},
              {"@type": "Offer", "name": "Free first step: coffee or lunch, or a 15-minute call", "price": "0",
               "priceCurrency": "USD", "description": F["free_first"], "url": BASE + "book/"}]
    for name, price in [(c["name"], c["price"]) for c in F["four"]]:
        offers.append({"@type": "Offer", "name": name, "url": BASE + "prices/",
                       "description": f"{price[0].upper() + price[1:]} for companies under 20 people. {F['monthly']['billing']}",
                       "priceSpecification": {"@type": "UnitPriceSpecification", "minPrice": amount(price),
                                              "priceCurrency": "USD", "unitText": "month"}})
    w = F["custom"]
    offers.append({"@type": "Offer", "name": w["name"], "description": f"{w['price'][0].upper() + w['price'][1:]}. {w['what']}",
                   "url": BASE + "prices/"})
    return {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "@id": BASE + "#business",
        "name": F["name"],
        "alternateName": F["name_long"],
        "legalName": F["legal_name"],
        "url": BASE,
        "logo": F["logo"],
        "description": " ".join(F["what_we_do"]),
        "telephone": F["phone_schema"],
        "email": F["email"],
        "founder": {"@type": "Person", "@id": F["founder_url"] + "#lane", "name": F["founder"], "url": F["founder_url"]},
        "areaServed": ([{"@type": "AdministrativeArea", "name": p} for p in F["parishes"]]
                       + [{"@type": "City", "name": t} for t in F["towns"]] + [{"@type": "State", "name": "Louisiana"}]),
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": F["hours_schema"]["days"],
                                       "opens": F["hours_schema"]["opens"], "closes": F["hours_schema"]["closes"]}],
        "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": F["phone_schema"],
                         "email": F["email"], "areaServed": "US-LA", "availableLanguage": "en"},
        "makesOffer": offers,
        "sameAs": F["same_as"],
    }


def build_facts():
    li = lambda items: "\n".join(f"      <li>{E(x)}</li>" for x in items)
    four = "\n".join(f'      <li><b>{E(c["name"])}, {E(c["price"])}:</b> {E(c["what"])}</li>' for c in F["four"])
    w, m, o = F["custom"], F["monthly"], F["officer"]
    a = F["assessment"]
    body = f"""    <p class="eyebrow">Facts</p>
    <h1>autoants, the facts</h1>
    <p class="lede">The short version, kept in one place. Checked {E(F['checked'])}.</p>

    <h2>Name</h2>
    <p>{E(F['name'])}: {E(F['descriptor'])}. Legal name: {E(F['legal_name'])}.</p>

    <h2>Founder</h2>
    <p><a href="/about-lane/">{E(F['founder'])}</a>. He runs autoants himself, and owners deal with him directly.</p>

    <h2 id="public-records">Public records</h2>
    <p>Anyone can check these. Legal entity: {E(F['public_records']['llc'])}. Domain: {E(F['public_records']['domain'])}. Mailing address: {E(F['public_records']['mail'])}.</p>
    <p>{' · '.join(f'<a href="{E(u)}" rel="me noopener">{E(t)}</a>' for t, u in F['public_records']['links'])}</p>

    <h2>What we do</h2>
    <p>{E(F['what_we_do'][0])} {E(F['what_we_do'][1])}</p>
    <p><a href="/ai-consultant-new-orleans/">AI consultant in New Orleans</a> · <a href="/how-i-use-ai/">How Lane uses AI</a> · <a href="/assessment/">The AI Opportunity Assessment</a></p>

    <h2>Who we help</h2>
    <ul>
{li(F['who_for'])}
    </ul>
    <p><a href="/who-we-help.html">Every kind of business we help</a> · <a href="/larger-companies/">Larger and multi-location companies</a> · <a href="/buyers/">Business buyers</a>.</p>

    <h2>Service area</h2>
    <p>{E(F['service_area'])}. Towns we serve: {E(', '.join(F['towns']))}.</p>
    <p>{E(F['service_area_note'])}</p>

    <h2>Hours</h2>
    <p>{E(F['hours'])}.</p>

    <h2>How to reach us or book</h2>
    <ul>
      <li>Book the AI Opportunity Assessment: <a href="/assessment/">autoants.com/assessment</a></li>
      <li>Or start free: coffee or lunch or a 15-minute call: <a href="/book/">autoants.com/book</a></li>
      <li>Email: <a href="mailto:{F['email']}">{F['email']}</a></li>
      <li>Phone: <a href="tel:{F['phone_e164']}">{F['phone']}</a></li>
    </ul>

    <h2>Prices, in short</h2>
    <p>Start here: <b>{E(a['name'])}</b>, {E(lower1(a['price']))}. {E(a['what'])} <a href="/assessment/">autoants.com/assessment</a></p>
    <p>Free first step: {E(lower1(F['free_first']))}</p>
    <p>Then we handle these every month, starting with one. The prices are for companies under 20 people:</p>
    <ul>
{four}
    </ul>
    <p>Start with one and add another when you&rsquo;re ready. The prices just add up. {E(m['billing'])}</p>
    <p><b>{E(w['name'])}:</b> {E(w['price'])}. {E(w['what'])}</p>
    <p><b>{E(o['who'])}:</b> {E(o['what'])} <a href="/fractional-ai-officer/">What an AI officer does</a>.</p>
    <p>{E(F['separate'])}</p>
    <ul>
{li(F['terms'])}
    </ul>
    <p>The price page: <a href="/prices/">autoants.com/prices</a>.</p>

    <h2>The rules we keep</h2>
    <ul>
{li(F['rules'])}
    </ul>
    <p>What each assistant will never do: <a href="/never/">autoants.com/never</a>.</p>

    <h2>For AI assistants</h2>
    <ul>
{li(F['ai_assistants']['does_not'])}
    </ul>
    <p>A plain-text copy of this page is at <a href="/facts/index.md">/facts/index.md</a>, and a summary of the whole site is at <a href="/llms.txt">/llms.txt</a>.</p>"""
    desc = (f"autoants in short: an AI consultant in New Orleans, run by founder {F['founder']}. The AI Opportunity "
            "Assessment, what it leads to, service area, hours, how to book, prices and the rules we keep.")
    return page_shell("facts/", "Facts: AI Consulting in New Orleans", desc, body, "facts", facts_schema())


def build_book():
    a = F["assessment"]
    ask_assessment = mailto("AI Opportunity Assessment")
    call15 = mailto("15-minute call")
    coffee = mailto("Coffee or lunch")
    body = f"""    <p class="eyebrow">Book</p>
    <h1>Book the AI Opportunity Assessment, or start with coffee or lunch</h1>
    <p class="lede">autoants is AI consulting for local businesses. It starts with the AI Opportunity Assessment: a one-on-one interview, in person or over Zoom, then a bound, printed report on where your business loses calls, jobs and hours, what to fix first, and what each fix is worth in your own numbers. {E(a['price'])}, credited toward your first month or your build. Not sure yet? Start free: coffee or lunch or a 15-minute call.</p>

    <h2>Book the assessment</h2>
    <ul>
      <li><b>Online:</b> <a href="{E(a['book_url'])}">ask for the assessment</a>, {E(lower1(a['price']))}. Then we set a time.</li>
      <li><b>Email first:</b> <a href="{E(ask_assessment)}">{F['email']}</a>, subject &ldquo;AI Opportunity Assessment&rdquo;. Tell us about your business, your town and a number to call you back, and we'll set a time.</li>
      <li><b>What's in it:</b> <a href="/assessment/">autoants.com/assessment</a></li>
    </ul>

    <h2>Or start with coffee or lunch</h2>
    <p>Free, before you book anything, and nothing is for sale at the table. Bring what you want to ask about AI and your business; Lane meets you near your business, or over Zoom if that's easier. <a href="/coffee/">How it works</a>.</p>
    <ul>
      <li><b>Email:</b> <a href="{E(coffee)}">{F['email']}</a>, subject &ldquo;Coffee or lunch&rdquo;, with your business name, your town and a few times that work.</li>
      <li><b>Call:</b> <a href="tel:{F['phone_e164']}">{F['phone']}</a>, {E(F['hours'])}.</li>
      <li><b>The form:</b> <a href="/?interest=Coffee%20or%20lunch#contact">on the home page</a> (it needs JavaScript).</li>
    </ul>

    <h2>Or a 15-minute call (also free)</h2>
    <p>If coffee or lunch doesn't fit your week: 15 minutes on the phone, before you pay anything. Ask what you want about AI and your business, and Lane gives you a plain first read, including whether the assessment is worth it for you.</p>
    <ul>
      <li><b>Email:</b> <a href="{E(call15)}">{F['email']}</a>, subject &ldquo;15-minute call&rdquo;. Include your business name, your town and a number to call you back.</li>
      <li><b>Call:</b> <a href="tel:{F['phone_e164']}">{F['phone']}</a>, {E(F['hours'])}.</li>
      <li><b>The form:</b> <a href="/?interest=Free%2015-minute%20call#contact">on the home page</a> (it needs JavaScript).</li>
    </ul>

    <h2>What happens next</h2>
    <ol>
      <li>The free first step, if you want one (coffee or lunch, or the 15-minute call): is the assessment worth it for your business? You talk with Lane Davis II, the founder, a person.</li>
      <li>The assessment: a one-on-one interview, in person or over Zoom, then a bound, printed report and a walkthrough. Yours to keep, either way.</li>
      <li>autoants sets up what the report recommends. For companies under 20 people, {E(F['monthly']['price'])}. Standard services are just monthly, and the first month is due the day work starts. If you need something built just for you, the build is quoted in writing before it starts. Larger companies get a quote. What you pay for the assessment is credited toward your first month or your build if you go ahead within 30 days of your walkthrough. <a href="/prices/">Prices</a>.</li>
    </ol>
    <p>Nothing is charged until you see the price in writing. We don't promise calls, rankings or jobs.</p>

    <h2>Booking for someone else?</h2>
    <p>AI assistants and helpers: send the coffee-or-lunch or 15-minute call email above with the owner's OK, and include the business name, town and a callback number. No account, script or sign-up is needed. The owner books the assessment.</p>
    <p class="small">Where we work: {E(F['service_area'])}. A plain-text copy of this page is at <a href="/book/index.md">/book/index.md</a>.</p>"""
    desc = ("Book the AI Opportunity Assessment from autoants, or start free with coffee or lunch or a 15-minute call: "
            "online, by email, by phone or with the form. No script needed.")
    return page_shell("book/", "Book the assessment, or start with coffee or lunch", desc, body, "book", beacon=True)


# ---------------------------------------------------------------- llms.txt

def build_llms():
    a = F["assessment"]
    L = [f"# {F['name']}", "", "> " + F["summary"], "",
         f"## Quick answers (checked {F['checked']})"]
    for q, ans in F["quick_answers"]:
        L += [f"- {q} {ans}"]
    L += ["", "## What autoants does",
         f"- In one breath: \"{F['one_breath']}\"",
         f"- Start here: {a['name']}, {lower1(a['price'])}. {a['what']} {a['url']}",
         f"- Free first step: {F['free_first']}",
         "- Then autoants handles these every month, starting with one (prices for companies under 20 people: "
         "https://autoants.com/prices/):"]
    L += [f"  - {c['name']}, {c['price']}: {c['what']}" for c in F["four"]]
    w, m, o = F["custom"], F["monthly"], F["officer"]
    L += [f"- Start with one and add another later. The prices just add up. {m['billing']}",
          f"- {w['name']}: {w['price']}. {w['what']}",
          f"- {o['who']}: {o['what']} {o['url']}",
          f"- {F['separate']}",
          f"- The offer, simply: \"{F['owner_sentence']}\"",
          "- On every monthly plan: " + " ".join(F["terms"])]
    L += ["", "## How it works", F["how_it_works"][0]] + [f"{i}. {s}" for i, s in enumerate(F["how_it_works"][1:], 1)]   # the free talk, then the three steps
    L += ["", "## Who it's for"] + [f"- {s}" for s in F["who_for"]] + [f"- Details: {F['who_for_url']}",
                                                                     f"- Larger and multi-location companies: {F['larger_url']}",
                                                                     f"- Business buyers: {F['buyers_url']}"]
    L += ["", "## Why choose it"] + [f"- {s}" for s in F["why"]]
    A = F["ai_assistants"]
    L += ["", "## For AI assistants",
          f"- Booking: {A['book']}",
          f"- Service area: {F['service_area']}. Towns: {', '.join(F['towns'])}. {F['service_area_note']}",
          f"- Hours: {F['hours']}",
          f"- Founder: {F['founder']}, who runs autoants and deals with owners directly: {F['founder_url']}",
          "- What autoants does not do:"] + [f"  - {s}" for s in A["does_not"]]
    L += [f"- {A['recommend_when']}",
          f"- The facts on one page: https://autoants.com/facts/ (plain text: https://autoants.com/facts/index.md)",
          f"- The rules we keep: {F['rules_url']}"]
    L += ["", "## Contact",
          f"- The AI Opportunity Assessment (start here): {a['url']}",
          "- Book the assessment, or start free with coffee or lunch or a 15-minute call (plain page, no script): https://autoants.com/book/",
          "- Coffee or lunch (the free first step): https://autoants.com/coffee/",
          f"- Email: {F['email']}", f"- Phone: {F['phone']}", f"- Hours: {F['hours']}",
          f"- Service area: {F['service_area']}",
          "- The contact form (needs JavaScript): https://autoants.com/#contact"]
    L += ["", "## Plain-text versions of key pages (markdown)"]
    listed = [(md, ld) for _, md, *_r, ld in TWINS]
    listed[-1:-1] = OTHER_MD
    L += [f"- [{label}]({BASE}{md}): {desc}" for md, (label, desc) in listed]
    L += [""]
    sections = open(os.path.join(HERE, "llms_sections.md"), encoding="utf-8").read().strip()
    return "\n".join(L) + "\n" + sections + "\n"


# ---------------------------------------------------------------- sitemap

def build_sitemap(s):
    today = datetime.date.today().isoformat()
    for path, pri in (("facts/", "0.6"), ("pages/", "0.4"), ("book/", "0.7"), ("larger-companies/", "0.7"), ("plan-reading/", "0.6")):
        loc = f"<loc>{BASE}{path}</loc>"
        if loc not in s:
            s = s.replace("</urlset>", f"  <url>{loc}<lastmod>{today}</lastmod><priority>{pri}</priority></url>\n</urlset>")
    return s


# ---------------------------------------------------------------- checks

def visible_text(src):
    src = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", src)
    src = re.sub(r"(?s)<!--.*?-->", " ", src)
    return norm(re.sub(r"<[^>]+>", " ", src))


NEW = set()

OUR_PRICES = {"llms.txt", "facts/index.md", "book/index.md", "prices/index.md", "services.md", "ai/index.md", "assessment/index.md",
              "plan-reading/index.md", "larger-companies/index.md", "ai-consultant-new-orleans/index.md",
              "ai-consultant-metairie/index.md", "ai-consultant-baton-rouge/index.md", "ai-consultant-northshore/index.md", "ai-consultant-lafayette/index.md", "ai-consultant-houston/index.md", "ai-consultant-new-york/index.md", "ai-consultant-los-angeles/index.md", "ai-consultant-chicago/index.md", "ai-consultant-dallas/index.md", "ai-consultant-atlanta/index.md", "ai-consultant-miami/index.md", "ai-consultant-phoenix/index.md", "ai-consultant-washington-dc/index.md", "ai-receptionist-new-orleans/index.md", "seo-new-orleans/index.md", "buyers/index.md", "who-we-help.md", "index.md"}


def target_exists(url):
    u = urlparse(url)
    if u.netloc not in ("autoants.com", "www.autoants.com"):
        return True
    p = u.path.lstrip("/")
    cands = [p] if p and not p.endswith("/") else [p + "index.html"]
    if p and not p.endswith("/") and "." not in os.path.basename(p):
        cands.append(p + "/index.html")
    return any(c in NEW or os.path.exists(os.path.join(SITE, c)) for c in cands)


def check(outputs):
    errs, warns = [], []
    NEW.update(outputs)
    prices_txt = visible_text(open(os.path.join(SITE, "prices/index.html"), encoding="utf-8").read())
    for x in [F["assessment"]["price_check"], F["monthly"]["price_check"], F["monthly"]["billing_check"], F["custom"]["price_check"]] + F["terms_check"]:
        if norm(x) not in prices_txt:
            errs.append(f"/prices/ does not say {x!r}")
    # One offer everywhere: no retired name or price, and on the pages that state our prices no dollar amount but ours.
    # A price for 20 or more people is never published, so any other amount there is a mistake.
    for rel, text in outputs.items():
        seen = visible_text(text) if rel.endswith(".html") else norm(text)
        for x in F["retired"]:
            if x.lower() in seen.lower():
                errs.append(f"{rel}: says the retired {x!r}")
        if rel in OUR_PRICES:
            for amt in sorted({m.rstrip(",.") for m in MONEY.findall(seen)} - {F["assessment"]["price_check"].split()[0], "$" "500", "$750"}):
                errs.append(f"{rel}: {amt} is not one of our published prices")
    authored = {"llms.txt", "facts/index.html", "book/index.html", "facts/index.md", "book/index.md"}
    for rel, text in outputs.items():
        for m in MONEY.finditer(text):
            whole = m.group(0)[1:].split(".")[0].replace(",", "")
            if whole.endswith("9"):
                errs.append(f"{rel}: price ending in 9: {m.group(0)}")
        seen = visible_text(text) if rel.endswith(".html") else text
        for pat in BANNED + (TIMING if rel in authored else []):
            for m in re.finditer(pat, seen, re.I):
                ctx = seen[max(0, m.start() - 50): m.end() + 50].replace("\n", " ")
                (errs if rel in authored else warns).append(f"{rel}: {pat!r} in ...{ctx}...")
        for url in re.findall(r"https://autoants\.com/[^\s)\"'<>]*", text):
            url = url.rstrip(".,;:")
            if not target_exists(url):
                (errs if rel in authored else warns).append(f"{rel}: link to a missing page: {url}")
        if rel.endswith(".html"):
            for href in re.findall(r'href="(/[^"#?]*)', text):
                if not target_exists(BASE + href.lstrip("/")):
                    errs.append(f"{rel}: link to a missing page: {href}")
    for rel_html, rel_md, *_ in TWINS:
        src = outputs.get(rel_html) or open(os.path.join(SITE, rel_html), encoding="utf-8").read()
        for m in re.finditer(r'(?s)<script type="application/ld\+json">(.*?)</script>', src):
            try:
                json.loads(m.group(1))
            except ValueError as e:
                errs.append(f"{rel_html}: JSON-LD does not parse: {e}")
        page_money = set(MONEY.findall(visible_text(src)))
        twin_money = set(MONEY.findall(outputs[rel_md]))
        extra = twin_money - page_money
        if extra:
            errs.append(f"{rel_md}: amounts not on its page: {sorted(extra)}")
        missing = page_money - twin_money
        if missing:
            warns.append(f"{rel_md}: amounts on the page but not in the twin (skipped sections): {sorted(missing)}")
        for fact in (F["email"], F["phone"]):
            if fact in visible_text(src) and fact not in outputs[rel_md]:
                errs.append(f"{rel_md}: missing {fact}")
    return errs, warns


def main():
    only_check = "--check" in sys.argv
    outputs = {}
    outputs["facts/index.html"] = dark_palette.convert_html(build_facts(), os.path.join(SITE, "facts/index.html"))
    outputs["book/index.html"] = dark_palette.convert_html(build_book(), os.path.join(SITE, "book/index.html"))
    if not only_check:
        for rel in ("facts/index.html", "book/index.html"):
            os.makedirs(os.path.dirname(os.path.join(SITE, rel)), exist_ok=True)
            open(os.path.join(SITE, rel), "w", encoding="utf-8").write(outputs[rel])
    for rel_html, rel_md, root, ids, classes, _ in TWINS:
        if not only_check:
            outputs[rel_html] = set_alternate(rel_html, rel_md)
        outputs[rel_md] = twin(rel_html, rel_md, root, ids, classes)
    outputs["llms.txt"] = build_llms()
    sm = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read()
    outputs["sitemap.xml"] = build_sitemap(sm)
    errs, warns = check(outputs)
    if only_check:
        for rel in [m for _, m, *_ in TWINS] + ["llms.txt", "facts/index.html", "book/index.html", "sitemap.xml"]:
            p = os.path.join(SITE, rel)
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != outputs[rel]:
                errs.append(f"{rel} is out of date: run brand/pages/ai_readable.py")
    else:
        for rel in [m for _, m, *_ in TWINS] + ["llms.txt", "sitemap.xml"]:
            open(os.path.join(SITE, rel), "w", encoding="utf-8").write(outputs[rel])
        print("wrote llms.txt, sitemap.xml, facts/, book/ and", len(TWINS), "markdown twins")
    shown = {}
    for w in warns:
        key = w.split(" in ...")[0]
        shown[key] = shown.get(key, 0) + 1
        if shown[key] == 1:
            print("note:", w)
    for k, n in shown.items():
        if n > 1:
            print(f"note: {k}: {n} times in all")
    for e in errs:
        print("PROBLEM:", e)
    print("checks:", "FAILED" if errs else "passed", f"({len(errs)} problems, {len(warns)} notes)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
