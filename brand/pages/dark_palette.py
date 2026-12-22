#!/usr/bin/env python3
"""Move a page, a stylesheet or a generator's output onto the homepage's look: one near-black ground (#0b1712) with a
soft dark-green glow, stone (#ebe8e2) text and buttons, no cream and no mint.

Lane, 2026-12-22: "The other webpages on the website need to adjust colors. I don't want cream or mint."
The homepage (index.html, the block that starts "one background") is the reference; this file never touches it.

How it works: every CSS color is mapped by the property it sits in and the rule it sits in, not by a flat
find-and-replace, because the same forest green is text on one line and a button fill on the next.
  - custom properties are mapped by name (--bg, --card, --ink, --muted, --line, --accent ...), so every rule that
    reads a token follows; a --x-ink token is the text on --x and lands dark when --x lands on stone;
  - background: cream and white become dark surfaces (page-level blocks go transparent so the glow shows through),
    forest and mint fills on buttons and badges become stone, translucent bars become the dark blurred bar;
  - color: dark ink becomes light text, greys become the muted light, other hues are lightened to read on black;
  - borders and rules become faint light lines; focus outlines become stone;
  - a rule whose background ends up light (a stone button, a kept warning) gets dark text back;
  - @media print is left alone and a print block keeps printed pages dark ink on white paper;
  - inline logos and the wordmark image switch to the reverse (light) versions.
A page that already carries the look (a <style id="night"> block) is left unchanged, so running it twice is safe.

    python3 brand/pages/dark_palette.py <file.html|file.css> ...      # rewrite in place
    python3 brand/pages/dark_palette.py --check <file> ...             # exit 1 if a page is still light
Generators call convert_html() on what they build, so a rebuild keeps the look.
"""
import os, re, sys

BG = "#0b1712"
INK = "#f3f1ec"
STONE = "#ebe8e2"
MUTED = "rgba(235,232,226,.88)"
FAINT = "rgba(235,232,226,.8)"
LINE = "rgba(235,232,226,.14)"
LINE2 = "rgba(235,232,226,.22)"
SURF = "rgba(255,255,255,.05)"
SURF2 = "rgba(255,255,255,.07)"
BAR = "rgba(8,18,13,.8)"
SCREEN = "#111d18"
DARK_TEXT = "#0b1712"
MARK = '<style id="night">'
SITE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# ------------------------------------------------------------------ colors

NAMED = {"white": (255, 255, 255, 1.0), "black": (0, 0, 0, 1.0)}
COLOR_RE = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\([^()]*\)|\b(?:white|black)\b")


def parse(tok):
    t = tok.strip().lower()
    if t in NAMED:
        return NAMED[t]
    if t.startswith("#"):
        h = t[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (r, g, b, a)
    m = re.match(r"rgba?\(([^)]*)\)", t)
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
    if len(parts) < 3 or any("var" in p for p in parts):
        return None
    try:
        vals = [float(p[:-1]) * 2.55 if p.endswith("%") else float(p) for p in parts[:3]]
        a = parts[3] if len(parts) > 3 else "1"
        a = float(a[:-1]) / 100 if a.endswith("%") else float(a)
    except ValueError:
        return None
    return (round(vals[0]), round(vals[1]), round(vals[2]), a)


def fmt(c):
    r, g, b, a = c
    if a >= 0.999:
        return "#%02x%02x%02x" % (r, g, b)
    return "rgba(%d,%d,%d,%s)" % (r, g, b, ("%.2f" % a).rstrip("0").rstrip(".").lstrip("0") or "0")


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def over(c, base=(11, 23, 18)):
    a = c[3]
    return tuple(round(c[i] * a + base[i] * (1 - a)) for i in range(3)) + (1.0,)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def minty(c):
    r, g, b = c[:3]
    d = ((r - 61) ** 2 + (g - 220) ** 2 + (b - 174) ** 2) ** 0.5
    return d < 60 or (g - r > 40 and b - r > 20 and g > 110)


def greenish(c):
    r, g, b = c[:3]
    return g - r > 12 and g >= b - 4


def neutral(c):
    return max(c[:3]) - min(c[:3]) < 30


def lighten_to(c, target=4.8, base=(11, 23, 18, 1.0)):
    """Mix a hue toward white until it reads on the dark ground; keeps the hue (warnings stay warm, links stay blue)."""
    c = over(c) if c[3] < 1 else c
    for k in range(0, 101, 4):
        t = k / 100
        m = tuple(round(c[i] + (255 - c[i]) * t) for i in range(3)) + (1.0,)
        if contrast(m, base) >= target:
            return m
    return (255, 255, 255, 1.0)


def darken_to(c, keep=0.16):
    """A light status wash (warning yellow, stop pink) as a dark tint of the same hue."""
    return tuple(round(c[i] * keep + (11, 23, 18)[i] * (1 - keep)) for i in range(3)) + (1.0,)


# ------------------------------------------------------------------ selectors

PAGE_EL = re.compile(r"^(html|body|main|header|footer|section|article|aside)\b")
PAGE_CLS = re.compile(r"\.(sec|section|band|hero|strip|page|site|sf|stripe|panel-band|cta-band|foot|footer|masthead|intro)\b")
NOT_PAGE = re.compile(r"card|box|tile|item|note|callout|cell|row|chip|btn|button|badge|tag|pill|bubble|phone|screen|"
                      r"quote|alt\b|answer|price|tier|plan|step|day|q\b|faq|stat|sheet|modal|toast|dialog|menu|panel")
NAV = re.compile(r"(^|[\s>+~,(])(nav\b|\.sn\b|\.navbar\b|\.topbar\b|\.mbar\b|\.nav\b|\.tabs?\b|\.kit-tabs\b|\.sticky\b|\.bar\b|\.top\b)")
BTN = re.compile(r"btn|button|(^|[\s>+~,(.#])(cta|primary|go|book|submit|num|dot|count|kbd|play|toggle|switch|seg|avatar|"
                 r"knob|thumb|stepn|pay)\b|"
                 r"input\[type=.?(submit|button)|\[aria-(pressed|selected|current)|::?(-webkit-)?(slider|progress|meter)|"
                 r"::?selection|::?marker|:checked")
GHOST = re.compile(r"ghost|secondary|outline|\.alt\b|\.link\b|quiet|plain|text-btn|textbtn")
HOVER = re.compile(r":(hover|active|focus)")
BADGE = re.compile(r"(^|[\s>+~,(.#-])(badge|tag|tags|chip|chips|pill|pills|stamp|ribbon|sticker|kbd|flag|label|lbl)\b")


def last_compounds(sel):
    out = []
    for part in split_top(sel, ","):
        part = part.strip()
        if not part:
            continue
        comps = re.split(r"\s*[\s>+~]\s*", part)
        out.append(comps[-1] if comps else part)
    return out


def split_top(s, ch):
    parts, depth, cur, q = [], 0, [], None
    for c in s:
        if q:
            cur.append(c)
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif c == ch and depth == 0:
            parts.append("".join(cur))
            cur = []
            continue
        cur.append(c)
    parts.append("".join(cur))
    return parts


def kind(sel):
    """page | root | nav | btn | ghost | other, from the last compound of every selector in the list."""
    sel = re.sub(r"/\*.*?\*/", "", sel or "", flags=re.S).strip()
    if not sel:
        return "inline"
    lc = last_compounds(sel)
    if lc and all(re.match(r"^(html|body|:root)(\b|$|[.:\[])", c) for c in lc):
        return "root"
    if GHOST.search(sel) and BTN.search(sel):
        return "ghost"
    if BADGE.search(" " + " ".join(lc)) and not re.search(r"btn|button|cta|primary|submit", " ".join(lc)):
        return "badge"
    if BTN.search(" " + " ".join(lc)):
        return "btn"
    if NAV.search(" " + sel):
        return "nav"
    if lc and all((PAGE_EL.match(c) or PAGE_CLS.search(c)) and not NOT_PAGE.search(c) for c in lc):
        return "page"
    return "other"


# ------------------------------------------------------------------ per-property maps

def map_text(c):
    if c[3] == 0:
        return c
    if minty(c):
        return parse(STONE)[:3] + (c[3],)
    L = lum(over(c) if c[3] < 1 else c)
    if c[3] < 1 and L < 0.2:
        return parse(MUTED)
    if L < 0.2:
        if neutral(c) or greenish(c):
            if L < 0.03:
                return parse(INK)
            if greenish(c) and c[1] - c[0] > 30:
                return parse(STONE)
            return parse(MUTED) if L < 0.13 else parse(FAINT) if L < 0.2 else c
        return lighten_to(c, 6.0)
    if L <= 0.45:
        if contrast(c, (11, 23, 18, 1)) < 5.5:
            return lighten_to(c, 6.0)
        return c
    if c[1] - max(c[0], c[2]) >= 3:
        return parse(STONE)[:3] + (c[3],)
    return c


def map_bg(c, k, prop):
    n = map_bg_(c, k, prop)
    if OVERLAY_CTX[0] and n != c and fmt(n) in OPAQUE:
        return parse(OPAQUE[fmt(n)])
    return n


def map_bg_(c, k, prop):
    if c[3] == 0:
        return c
    if SMALL_CTX[0] and lum(c) > 0.45 and not minty(c):
        return c                                   # a hairline or icon stroke: light reads on the dark ground
    L = lum(c)
    if minty(c):
        if c[3] < 0.5:
            return parse(SURF2)
        if k == "btn":
            return (255, 255, 255, 1.0) if HOVER_CTX[0] else parse(STONE)
        return (0, 0, 0, 0.0) if k in ("page", "ghost") else parse(SURF2)
    if k == "badge" and c[3] >= 0.35 and (L > 0.45 or minty(c) or (L < 0.2 and greenish(c) and L > 0.016)):
        return parse(SURF2)                        # tags and chips are quiet films, never stone blocks
    if L > 0.45:
        if c[3] < 0.2 and neutral(c):            # already a faint light film on the dark ground
            return c
        if k == "root":
            return parse(BG)
        if k == "nav" or (c[3] < 0.97 and k in ("page",)):
            return parse(BAR)
        if k == "page":
            return (0, 0, 0, 0.0)
        if k == "ghost":
            return (0, 0, 0, 0.0)
        if k == "btn":
            if neutral(c) and L > 0.7 and c[3] > 0.9:
                return (255, 255, 255, 1.0) if HOVER_CTX[0] else parse(STONE)
            return parse(SURF2)
        if c[3] < 0.97:
            return parse(SURF)
        if not neutral(c):                         # mint, sage and other tinted washes
            return status_bg(c) if warmish(c) else parse(SURF2)
        return parse(SURF)
    # dark or mid
    if L < 0.2:
        if c[3] < 0.35:                            # a dark film on cream reads as a faint light film on black
            return parse(SURF) if c[3] < 0.12 else parse(SURF2)
        if c[3] < 1:
            return (0, 0, 0, min(0.85, c[3] + 0.1))
        if L < 0.016 and neutral(c) or (L < 0.016 and k in ("root", "page")):
            return c                               # near-black already
        if greenish(c) or neutral(c):
            if k == "root":
                return parse(BG)
            if k == "page":
                return (0, 0, 0, 0.0)
            if k == "btn":
                return (255, 255, 255, 1.0) if HOVER_CTX[0] else parse(STONE)
            if k == "ghost":
                return (0, 0, 0, 0.0)
            if k == "nav":
                return parse(BAR)
            if L < 0.03:
                return parse(SURF)
            return parse(SURF2)
        return c                                   # dark status fills (warning brown, stop red) stay
    return c                                       # mid hues: status colors stay


def warmish(c):
    r, g, b = c[:3]
    return r > g + 6 and r > b + 6


def status_bg(c):
    return status_tone(c)


def status_tone(c, line=False):
    """A light warning or stop wash as the dark tint the site's dark theme already used for it."""
    r, g, b = c[:3]
    if r - b > 18 and g - b > 8:
        return parse("#6b5420" if line else "#2e2410")
    if r - g > 15:
        return parse("#6e2a22" if line else "#331512")
    return darken_to(c, 0.45 if line else 0.18)


def map_line(c, outline=False):
    if c[3] == 0:
        return c
    if outline:
        return parse(STONE)
    if minty(c):
        return parse(STONE)[:3] + (min(1.0, c[3]),) if c[3] >= 0.6 else parse(LINE2)
    L = lum(c)
    if L > 0.45:
        if c[3] < 0.3 and neutral(c):
            return c
        return parse(LINE)
    if L < 0.2:
        if c[3] < 1:
            return parse(LINE2) if c[3] >= 0.3 else parse(LINE)
        if L < 0.016 and neutral(c):
            return c
        if greenish(c) or neutral(c):
            if L < 0.035:
                return parse(STONE)
            return (235, 232, 226, 0.42) if greenish(c) else (235, 232, 226, 0.3)
        return lighten_to(c, 3.0)
    return c


def map_shadow(c):
    if c[3] == 0:
        return c
    if minty(c):
        return (235, 232, 226, min(0.35, c[3]))
    L = lum(c)
    if L > 0.45:
        if c[3] < 0.2 and neutral(c):
            return c
        return (255, 255, 255, 0.06) if c[3] < 0.95 else parse(BG)
    if L < 0.2:
        return (0, 0, 0, round(min(0.6, max(0.25, c[3] * 2.2)), 2)) if c[3] < 1 else (0, 0, 0, 0.5)
    return c


def map_fill(c):
    if c[3] == 0:
        return c
    if minty(c):
        return parse(STONE)[:3] + (c[3],)
    L = lum(c)
    if L > 0.45:
        return c
    if L < 0.2 and (greenish(c) or neutral(c)):
        if L < 0.012:
            return c
        return parse(STONE)[:3] + (c[3],)
    if L < 0.2:
        return lighten_to(c, 3.5)
    return c


def map_gradient(c):
    if c[3] == 0:
        return c
    if minty(c):
        return (235, 232, 226, round(min(0.3, c[3] * 0.4), 2))
    L = lum(c)
    if L > 0.45:
        if c[3] < 0.2 and neutral(c):
            return c
        return parse(BG)[:3] + (c[3],)
    if L < 0.2 and (greenish(c) or neutral(c)):
        if c[3] < 0.35:
            return (255, 255, 255, round(min(0.08, c[3]), 2))
        if L > 0.016 and greenish(c) and c[1] - c[0] > 25:
            return (18, 96, 58, round(0.36 * c[3], 2))     # a forest wash becomes the homepage glow
        return parse(BG)[:3] + (c[3],) if L > 0.016 else c
    return c


HOVER_CTX = [False]
OVERLAY_CTX = [False]
SMALL_CTX = [False]
OVERLAY = re.compile(r"menu|mpanel|popover|dropdown|tooltip|modal|dialog|toast|drawer|lightbox|overlay")
OPAQUE = {SURF: "#16231d", SURF2: "#1a2822"}


def sub_colors(value, fn):
    def rep(m):
        c = parse(m.group(0))
        if c is None:
            return m.group(0)
        n = fn(c)
        return m.group(0) if n == c else fmt(n)
    return COLOR_RE.sub(rep, value)


# ------------------------------------------------------------------ custom properties

EXPLICIT = {
    "bg": BG, "ground": BG, "night": BG, "page": BG, "canvas": BG, "body": BG, "base": BG,
    "hero": "transparent",
    "card": SURF, "surface": SURF, "paper": SURF, "panel": SURF, "tile": SURF, "sheet": SURF, "box": SURF,
    "surface-2": SURF2, "surface2": SURF2, "bg2": SURF2, "soft": SURF2, "chip": SURF2, "field": SURF2,
    "draft": SURF2, "result": SURF2, "good": SURF2, "hi-soft": SURF2, "banner-bg": SURF2, "draft-bg": SURF2,
    "deep": SURF, "wash": SURF2, "tint": SURF2,
    "screen": SCREEN, "phone": SCREEN, "bezel": "#000000", "bubble-in": "#22352b",
    "ink": INK, "text": INK, "fg": INK, "ink-brand": INK, "hero-ink": INK, "bubble-in-ink": INK, "draft-ink": INK,
    "head": INK, "heading": INK, "strong": INK,
    "muted": MUTED, "hero-muted": MUTED, "sub": MUTED, "dim": MUTED, "secondary": MUTED,
    "faint": FAINT, "quiet": FAINT, "subtle": FAINT,
    "line": LINE, "rule": LINE, "border": LINE, "hair": LINE, "line2": LINE2, "draft-line": LINE2,
    "banner-line": LINE2,
    "mint": STONE, "accent": STONE, "accent-ink": STONE, "forest": STONE, "brand": STONE, "primary": STONE,
    "link": STONE, "hi": STONE, "hi-ink": STONE, "amber": STONE, "bar": STONE, "t1": STONE, "banner": SURF2,
    "flag-bg": SURF2, "bubble-out": STONE, "banner-ink": INK, "good-ink": STONE, "ok": STONE, "green": STONE, "focus": STONE,
    "ring": STONE, "stone": STONE, "highlight": STONE,
    "amber-deep": "#ffffff", "forest-deep": "#ffffff", "mint-deep": "#ffffff", "accent-deep": "#ffffff",
    "forest-dark": "#ffffff", "accent-hover": "#ffffff",
    "bar2": "rgba(235,232,226,.5)",
    "on-accent": DARK_TEXT, "mint-ink": DARK_TEXT, "bubble-out-ink": DARK_TEXT,
    "amber-ink": DARK_TEXT, "flag-ink": INK, "on-forest": DARK_TEXT, "on-mint": DARK_TEXT, "accent-on": DARK_TEXT,
}
STATUS = re.compile(r"warn|stop|danger|error|alert|caution|red\b|bad")
USE = {"text": set(), "bg": set(), "line": set()}


def set_usage(css):
    """Which tokens a document reads as text, as a fill, or as a line: decides tokens whose name doesn't say."""
    USE["text"] = set(re.findall(r"(?<![-\w])(?:color|fill)\s*:\s*var\((--[-\w]+)", css))
    USE["bg"] = set(re.findall(r"background(?:-color)?\s*:[^;{}]*?var\((--[-\w]+)", css))
    USE["line"] = set(re.findall(r"(?:border|outline)[-\w]*\s*:[^;{}]*?var\((--[-\w]+)", css))
SHADOW = re.compile(r"shadow|glow")


def map_var(name, value, others):
    n = name[2:].lower()
    if "var(" in value and not COLOR_RE.search(value):
        ref = re.match(r"\s*var\(\s*(--[-\w]+)\s*\)\s*$", value)
        if ref and n in EXPLICIT and EXPLICIT[n] != "transparent":
            rn = ref.group(1)[2:].lower()
            if rn in EXPLICIT and EXPLICIT[rn] != EXPLICIT[n]:
                return EXPLICIT[n]                 # --bg:var(--stone) would put the page on stone
        return value
    if SHADOW.search(n):
        return sub_colors(value, map_shadow)
    if "gradient(" in value:
        return sub_colors(value, map_gradient)
    toks = [parse(m.group(0)) for m in COLOR_RE.finditer(value)]
    toks = [t for t in toks if t]
    if not toks:
        return value
    if n in EXPLICIT:
        target = EXPLICIT[n]
        return COLOR_RE.sub(lambda m: target if parse(m.group(0)) else m.group(0), value)
    if STATUS.search(n):
        c = toks[0]
        base = re.sub(r"-(ink|fg|text)$", "", n)
        bv = parse((COLOR_RE.search(others.get("--" + base, "")) or re.match("x", "x")).group(0)) if base != n else None
        if bv and lum(bv) > 0.45 and max(bv[:3]) - min(bv[:3]) > 90:
            out = c                                # text on a kept warning fill
        elif lum(c) > 0.45 and max(c[:3]) - min(c[:3]) > 90 and not re.search(r"line|border", n) \
                and not (name in USE["text"] and name not in USE["bg"]):
            out = c                                # a solid warning fill (draft banner) keeps its color
        elif n.endswith(("-ink", "-fg", "-text")) or (name in USE["text"] and name not in USE["bg"]):
            out = lighten_to(c, 7.0) if lum(c) < 0.45 else c
        elif re.search(r"line|border", n):
            out = status_tone(c, line=True) if lum(c) > 0.3 else c
        else:
            L = lum(c)
            out = status_tone(c) if L > 0.45 else (lighten_to(c) if 0.02 < L < 0.2 and not n.endswith("bg") else c)
        return COLOR_RE.sub(lambda m: fmt(out), value, count=1)
    pm = re.match(r"^(?:on-(.+)|(.+?)-(?:ink|fg|text|on))$", n)
    if pm:
        base = pm.group(1) or pm.group(2)
        for cand in (base, base + "-bg"):
            if "--" + cand in others:
                bv = map_var("--" + cand, others["--" + cand], {})
                bc = parse(bv) if COLOR_RE.fullmatch(bv.strip() or "x") else None
                if bc is None and cand in EXPLICIT:
                    bc = parse(EXPLICIT[cand])
                if bc is not None:
                    light = bc[3] > 0.6 and lum(bc) > 0.45
                    return COLOR_RE.sub(lambda m: DARK_TEXT if light else INK, value, count=1)
        c = toks[0]
        return COLOR_RE.sub(lambda m: fmt(map_text(c)), value, count=1)
    if not re.search(r"line|rule|border|hair|divider|sep|stroke|muted|grey|gray|faint|meta|bg|ground|surface|card|panel|ink|text|fg", n):
        uses = [k for k in ("text", "bg", "line") if name in USE[k]]
        if "text" in uses and "bg" not in uses:
            return sub_colors(value, map_text)
        if uses == ["bg"]:
            return sub_colors(value, lambda c: map_bg(c, "other", "background"))
        if uses == ["line"]:
            return sub_colors(value, map_line)
    if re.search(r"line|rule|border|hair|divider|sep|stroke", n):
        return sub_colors(value, map_line)
    if re.search(r"muted|grey|gray", n):
        return COLOR_RE.sub(lambda m: MUTED, value, count=1)
    if re.search(r"faint|meta", n):
        return COLOR_RE.sub(lambda m: FAINT, value, count=1)
    if re.search(r"(^|-)(bg|ground|surface|card|panel|fill|wash|soft|tint|back)($|-)", n):
        return sub_colors(value, lambda c: map_bg(c, "other", "background"))
    if re.search(r"ink|text|fg", n):
        return sub_colors(value, map_text)
    if re.search(r"mint|accent|forest|brand|green|primary|link", n):
        return sub_colors(value, lambda c: parse(STONE) if c[3] > 0.5 else (235, 232, 226, c[3]))
    # unknown token: only the mint goes; chart series and the like keep their hue but must read on black
    def unk(c):
        if minty(c):
            return parse(STONE)[:3] + (c[3],)
        if lum(c) < 0.2 and not (neutral(c) or greenish(c)) and c[3] > 0.9:
            return lighten_to(c, 3.5)
        return c
    return sub_colors(value, unk)


# ------------------------------------------------------------------ CSS walker

def find_block_end(css, i):
    """css[i] == '{'; return index of the matching '}'."""
    depth, q, j = 0, None, i
    while j < len(css):
        c = css[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif css.startswith("/*", j):
            k = css.find("*/", j + 2)
            j = len(css) if k < 0 else k + 2
            continue
        elif c in "\"'":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return len(css) - 1


def next_brace(css, i):
    q, j = None, i
    while j < len(css):
        c = css[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif css.startswith("/*", j):
            k = css.find("*/", j + 2)
            j = len(css) if k < 0 else k + 2
            continue
        elif c in "\"'":
            q = c
        elif c in "{};":
            return j, c
        j += 1
    return -1, None


def walk(css, ctx):
    out, i = [], 0
    while i < len(css):
        j, ch = next_brace(css, i)
        if j < 0:
            out.append(css[i:])
            break
        if ch in ";}":
            out.append(css[i:j + 1])
            i = j + 1
            continue
        prelude = css[i:j]
        k = find_block_end(css, j)
        inner = css[j + 1:k]
        p = re.sub(r"/\*.*?\*/", "", prelude, flags=re.S).strip().lower()
        if p.startswith("@"):
            if re.match(r"@media[^{]*\bprint\b", p) and "screen" not in p:
                new_inner = inner
            elif p.startswith(("@media", "@supports", "@layer", "@container", "@document", "@scope")):
                new_inner = walk(inner, ctx)
            elif p.startswith("@keyframes") or p.startswith("@-webkit-keyframes"):
                new_inner = walk(inner, dict(ctx, keyframes=True))
            else:
                new_inner = inner
        elif "{" in inner:
            new_inner = walk(inner, ctx)
        else:
            new_inner = decls(inner, prelude, ctx)
        out.append(prelude + "{" + new_inner + "}")
        i = k + 1
    return "".join(out)


DECL_RE = re.compile(r"(\s*)([-\w]+)(\s*:\s*)", re.S)


def split_decls(body):
    """[(prefix, prop, colon, value, terminator)] keeping every character."""
    parts, depth, q, start = [], 0, None, 0
    for j, c in enumerate(body):
        if q:
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c == ";" and depth == 0:
            parts.append(body[start:j + 1])
            start = j + 1
    if start < len(body):
        parts.append(body[start:])
    return parts


def decls(body, selector, ctx):
    k = "other" if ctx.get("keyframes") else kind(selector)
    HOVER_CTX[0] = bool(HOVER.search(selector or ""))
    pieces = split_decls(body)
    floating = bool(re.search(r"(^|;|\s)position\s*:\s*(absolute|fixed)", body)) or bool(OVERLAY.search(" ".join(last_compounds(selector or ""))))
    OVERLAY_CTX[0] = floating
    SMALL_CTX[0] = bool(re.search(r"(^|[;\s{])(height|width)\s*:\s*[0-4](\.\d+)?px", body))
    res, info = [], []
    for piece in pieces:
        m = re.match(r"(\s*(?:/\*.*?\*/\s*)*)([-\w]+)(\s*:\s*)(.*?)(\s*(?:!important)?\s*;?\s*)$", piece, re.S)
        if not m:
            res.append(piece)
            info.append(None)
            continue
        pre, prop, colon, val, term = m.groups()
        imp = ""
        mi = re.search(r"\s*!important\s*$", val)
        if mi:
            imp, val = val[mi.start():], val[:mi.start()]
        pl = prop.lower()
        nv = map_decl(pl, val, k, ctx)
        if isinstance(nv, tuple):
            prop, nv = nv
        res.append(pre + prop + colon + nv + imp + term)
        info.append((prop.lower(), val, nv))
    # a rule that ends on a light fill gets dark text
    bgv = None
    for it in info:
        if it and it[0] in ("background", "background-color"):
            bgv = it[2]
    if bgv is not None and not ctx.get("keyframes"):
        bc = resolve_first(bgv, ctx)
        if k == "badge" and bc and bc[3] > 0.6 and lum(bc) > 0.45 and "var(" in bgv:
            bi = [n for n, it in enumerate(info) if it and it[0] in ("background", "background-color")][-1]
            res[bi] = res[bi].replace(bgv, SURF2, 1)
            for n, it in enumerate(info):
                if it and it[0] == "color":
                    cc = resolve_first(it[2], ctx)
                    if cc is not None and lum(cc) < 0.2:
                        res[n] = res[n].replace(it[2], INK, 1)
            bc = None
        if bc and bc[3] > 0.6 and lum(bc) > 0.45:
            ci = [n for n, it in enumerate(info) if it and it[0] == "color"]
            if ci:
                n = ci[-1]
                prop, orig, new = info[n]
                cc = resolve_first(new, ctx)
                if cc is None or lum(cc if cc[3] >= 1 else over(cc)) > 0.25:
                    oc = resolve_first(orig, ctx, original=True)
                    keep = oc is not None and lum(oc) < 0.2 and contrast(oc, bc) >= 4.5
                    res[n] = res[n].replace(new, orig if keep else DARK_TEXT, 1)
            else:
                joined = "".join(res)
                core = joined.rstrip()
                ws = joined[len(core):]
                if not core or core.endswith(";"):
                    joined = core + "color:" + DARK_TEXT + ";" + ws
                else:
                    joined = core + ";color:" + DARK_TEXT + ws
                res = [joined]
    return "".join(res)


def resolve_first(val, ctx, original=False, depth=0):
    vars_ = ctx.get("orig_vars" if original else "vars", {})
    m = COLOR_RE.search(val)
    v = re.search(r"var\(\s*(--[-\w]+)\s*(?:,\s*([^)]*))?\)", val)
    if v and (not m or v.start() < m.start()):
        if depth > 8:
            return None
        name = v.group(1)
        if name in vars_:
            return resolve_first(vars_[name], ctx, original, depth + 1)
        if v.group(2):
            return resolve_first(v.group(2), ctx, original, depth + 1)
        return None
    if m:
        return parse(m.group(0))
    return None


TEXT_PROPS = {"color", "-webkit-text-fill-color", "caret-color", "column-rule-color", "-webkit-text-stroke-color"}
LINE_PROPS = re.compile(r"^(border(-top|-right|-bottom|-left|-block|-inline)?(-start|-end)?(-color)?|column-rule|"
                        r"text-decoration(-color)?|text-emphasis-color|scrollbar-color)$")


def map_decl(prop, val, k, ctx):
    if prop.startswith("--"):
        return map_var(prop, val, ctx.get("orig_vars", {}))
    ref = re.match(r"\s*var\(\s*(--[-\w]+)\s*(?:,[^)]*)?\)\s*$", val)
    if ref and prop in ("background", "background-color"):
        rn = ref.group(1)[2:].lower()
        new = resolve_first(val, ctx)
        old = resolve_first(val, ctx, original=True)
        if new and old and new[3] > 0.6 and lum(new) > 0.45 and EXPLICIT.get(rn) != STONE or (rn == "stone" and new and old):
            if k == "page" and lum(old) > 0.45:
                return ("background-color", "transparent")
            m = map_bg(old if lum(old) > 0.45 else new, k, prop)
            if m != new:
                return fmt(m)
    if ref and prop == "color":
        new = resolve_first(val, ctx)
        if new and new[3] > 0 and fmt(new) != DARK_TEXT and contrast(over(new) if new[3] < 1 else new, (11, 23, 18, 1)) < 4.5:
            return fmt(map_text(new))
    if not COLOR_RE.search(val) and prop not in ("background", "background-color"):
        return val
    if prop in TEXT_PROPS:
        return sub_colors(val, map_text)
    if prop in ("background", "background-color"):
        if "gradient(" in val or "url(" in val:
            return sub_colors(val, map_gradient)
        if k == "page":
            # a page-level block shows the glow behind it: transparent unless it already sits on the dark ground
            c = resolve_first(val, ctx, original=True)
            if c is not None and c[3] > 0 and (lum(c) > 0.45 or (lum(c) < 0.2 and lum(c) > 0.016 and greenish(c))):
                return ("background-color", "transparent")
        return sub_colors(val, lambda c: map_bg(c, k, prop))
    if prop in ("outline", "outline-color"):
        return sub_colors(val, lambda c: map_line(c, outline=True))
    if LINE_PROPS.match(prop):
        w = re.search(r"(\d+(?:\.\d+)?)px", val)
        if w and float(w.group(1)) >= 5:          # a phone bezel or frame, not a rule: dark stays dark
            return sub_colors(val, lambda c: c if lum(c) < 0.2 and (neutral(c) or greenish(c)) else map_line(c))
        return sub_colors(val, map_line)
    if prop in ("box-shadow", "text-shadow", "filter", "-webkit-box-shadow"):
        return sub_colors(val, map_shadow)
    if prop in ("fill", "stroke", "stop-color", "flood-color", "lighting-color"):
        return sub_colors(val, map_fill if prop != "stroke" else lambda c: map_line(c) if lum(c) > 0.45 else map_fill(c))
    if prop in ("accent-color", "-webkit-tap-highlight-color"):
        return sub_colors(val, lambda c: (235, 232, 226, c[3]) if c[3] < 1 else parse(STONE))
    if prop in ("background-image", "mask", "-webkit-mask", "border-image", "list-style", "content"):
        return sub_colors(val, map_gradient)
    return val


def collect_vars(css):
    """--name -> value from blocks outside @media print (last wins)."""
    out = {}
    css = re.sub(r"@media[^{]*\bprint\b[^{]*\{", "@media print-skip{", css)
    for m in re.finditer(r"(--[-\w]+)\s*:\s*([^;{}]+)", css):
        out[m.group(1)] = m.group(2).strip()
    # light defaults first: the first :root block holds the default theme
    first = re.search(r":root\s*\{([^{}]*)\}", css)
    if first:
        for m in re.finditer(r"(--[-\w]+)\s*:\s*([^;{}]+)", first.group(1)):
            out.setdefault(m.group(1), m.group(2).strip())
    return out


def root_vars(css):
    out = {}
    first = re.search(r":root\s*\{([^{}]*)\}", css)
    if first:
        for m in re.finditer(r"(--[-\w]+)\s*:\s*([^;{}]+)", first.group(1)):
            out[m.group(1)] = m.group(2).strip()
    for m in re.finditer(r"(--[-\w]+)\s*:\s*([^;{}]+)", css):
        out.setdefault(m.group(1), m.group(2).strip())
    return out


def convert_css(css, linked_vars=None):
    set_usage(css)
    ov = dict(linked_vars or {})
    ov.update(root_vars(css))
    nv = {n: map_var(n, v, ov) for n, v in ov.items()}
    ctx = {"orig_vars": ov, "vars": nv}
    return walk(css, ctx)


# ------------------------------------------------------------------ HTML

SHARED = ["assets/trust.css", "assets/site.css", "assets/compare.css", "demo/demo.css", "pay/pay.css",
          "start/start.css", "figures/figures.css", "for/kit/kit.css"]


def linked_original_vars(html, path):
    """Tokens of the site stylesheets a page links, so a rule that reads one is judged by its real color."""
    out = {}
    for href in re.findall(r'<link[^>]+href="([^"]+\.css)"', html):
        if href.startswith("http"):
            continue
        if href.startswith("/"):
            p = os.path.join(SITE, href.lstrip("/"))
        else:
            p = os.path.normpath(os.path.join(os.path.dirname(path), href))
        rel = os.path.relpath(p, SITE)
        src = open(p, encoding="utf-8").read() if rel in SHARED and os.path.exists(p) else None
        if src:
            out.update(root_vars(src))
            out["__css__"] = out.get("__css__", "") + src
    return out


CSS_DEPS = {"site.css": ["assets/trust.css"], "compare.css": ["assets/trust.css"], "start.css": ["assets/trust.css"],
            "kit.css": ["assets/trust.css"], "figures.css": ["demo/demo.css"]}

PRINT_PLAIN = ("@media print{:root{color-scheme:light}html,body{background:#fff!important;color:#111!important}"
               "body{background-image:none!important}body *{color:#111!important;background:transparent!important;"
               "border-color:#bbb!important;box-shadow:none!important;text-shadow:none!important}"
               "img[src*=\"-reverse.svg\"]{filter:invert(1)}}")

EXTRAS = (":root{color-scheme:dark}html{background:#0b1712}"
          "body{background-image:radial-gradient(75% 560px at 88% 0,rgba(18,96,58,.32),transparent 70%);background-repeat:no-repeat}"
          ":where(main > section:nth-of-type(odd),body > section:nth-of-type(odd)){background-image:radial-gradient(62% 45% at 12% 50%,rgba(18,96,58,.3),transparent 70%)}"
          ":where(main > section:nth-of-type(even),body > section:nth-of-type(even)){background-image:radial-gradient(62% 45% at 85% 50%,rgba(18,96,58,.3),transparent 70%)}"
          "select option{color:#0b1712;background:#ebe8e2}"
          "::selection{background:rgba(235,232,226,.85);color:#0b1712}")

LOGOS = [("autoants-logo-small.svg", "autoants-logo-small-reverse.svg"), ("autoants-logo.svg", "autoants-logo-reverse.svg"),
         ("autoants-lockup.svg", "autoants-lockup-reverse.svg")]
MINT_LITERALS = [(re.compile(r"#3ddcae\b|#3ddc97\b", re.I), STONE), (re.compile(r"\b61\s*,\s*220\s*,\s*174\b"), "235,232,226"),
                 (re.compile(r"#22b892\b", re.I), "#ffffff")]


def convert_html(html, path=""):
    if MARK in html:
        return readable_html(html)
    linked = linked_original_vars(html, path or os.path.join(SITE, "x.html"))
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
    set_usage("".join(styles) + " ".join(re.findall(r'\sstyle="([^"]*)"', html)) + linked.pop("__css__", ""))
    ov = dict(linked)
    for s in styles:
        for n, v in root_vars(s).items():
            ov[n] = v
    nv = {n: map_var(n, v, ov) for n, v in ov.items()}
    ctx = {"orig_vars": ov, "vars": nv}
    had_print = bool(re.search(r"@media[^{]*\bprint\b", "".join(styles)))

    def style_block(m):
        return m.group(1) + walk(m.group(2), ctx) + m.group(3)
    html = re.sub(r"(<style[^>]*>)(.*?)(</style>)", style_block, html, flags=re.S)

    def attr(m):
        q = m.group(2)
        body = m.group(3)
        body_u = body.replace("&quot;", '"')
        new = decls(body_u, "", ctx)
        if '"' in new and q == '"':
            new = new.replace('"', "&quot;")
        return m.group(1) + q + new + q
    html = re.sub(r'(\sstyle=)(["\'])(.*?)\2', attr, html, flags=re.S)

    def svg_attr(m):
        c = parse(m.group(3))
        if c is None:
            return m.group(0)
        fn = map_fill if m.group(1) != "stroke" else (lambda x: map_line(x) if lum(x) > 0.45 else map_fill(x))
        n = fn(c)
        return m.group(0) if n == c else m.group(1) + "=" + m.group(2) + fmt(n) + m.group(2)
    html = re.sub(r'\b(fill|stroke|stop-color|flood-color)=(["\'])(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|white|black)\2', svg_attr, html)

    def img(m):
        t = m.group(0)
        for a, b in LOGOS:
            t = re.sub(r'(src="[^"]*/)' + re.escape(a) + '"', r"\1" + b + '"', t)
            t = re.sub(r'(src=")' + re.escape(a) + '"', r"\1" + b + '"', t)
        return t
    html = re.sub(r"<img\b[^>]*>", img, html)
    html = re.sub(r'(<meta name="theme-color" content=")[^"]*', r"\g<1>" + BG, html)
    html = re.sub(r"color-scheme:\s*light\b(?!\s*dark)", "color-scheme:dark", html)

    def js(m):
        t = m.group(0)
        if 'type="application/ld+json"' in m.group(1):
            return t
        for pat, rep in MINT_LITERALS:
            t = pat.sub(rep, t)
        return t
    html = re.sub(r"(<script\b[^>]*>)(.*?)</script>", js, html, flags=re.S)
    for pat, rep in MINT_LITERALS:
        html = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + pat.sub(rep, m.group(2)) + m.group(3), html, flags=re.S)

    extras = EXTRAS
    if had_print:
        light = ";".join(f"{n}:{v}" for n, v in ov.items() if COLOR_RE.search(v))
        extras += "@media print{:root{color-scheme:light;" + light + "}html,body{background:#fff}body{background-image:none}}"
    else:
        extras += PRINT_PLAIN
    block = MARK + extras + "</style>\n"
    if "</head>" in html:
        html = html.replace("</head>", block + "</head>", 1)
    else:
        html = block + html
    return readable_html(html)


# ------------------------------------------------------------------ readable small text (Lane, 2026-12-22)
# Greys are lighter and nothing is tiny: body text is never under 15px; capital-letter labels, badges and the made-up
# app screens in the demos are never under 13px. Raising a size to a floor twice changes nothing, so this is safe to rerun.

GREY_UP = [(re.compile(r"rgba\(235,\s*232,\s*226,\s*0?\.7[0-9]?\)"), MUTED), (re.compile(r"rgba\(235,\s*232,\s*226,\s*0?\.6[0-9]?\)"), FAINT)]
TEXT_DECL = re.compile(r"((?:^|[;{\s])(?:color|--(?:muted|faint|sub|dim|secondary|hero-muted|meta|grey|gray|on-dark-2)[\w-]*)\s*:\s*)([^;}]+)")
FONT_PX = re.compile(r"((?:^|[;{\s])font(?:-size)?\s*:\s*[^;}(]*?)(?<![\d.])(\d+(?:\.\d+)?)px")
LABELISH = re.compile(r"text-transform\s*:\s*uppercase|mono|letter-spacing\s*:\s*0?\.(?:0[6-9]|[1-9])")
DRAWN = re.compile(r"\bsvg\b|\btext\b|tspan|::?(before|after|marker)")
FORM_LABEL = re.compile(r"(?<![.\w#-])label\b")   # a form's <label> is text to read, not a badge
COMPACT = re.compile(r"phone|screen|bubble|device|mock|browser|frame|\bnav\b.*btn|\.bl\b|\.top\b.*ghost")   # tight spots: 13px floor


def readable_decls(sel, body, floor=15):
    def grey(m):
        v = m.group(2)
        for pat, rep in GREY_UP:
            v = pat.sub(rep, v)
        return m.group(1) + v
    body = TEXT_DECL.sub(grey, body)
    if DRAWN.search(sel) or re.search(r"(^|[;\s])fill\s*:", body):
        return body
    lo = 13 if (LABELISH.search(body) or BADGE.search(FORM_LABEL.sub(" ", sel)) or COMPACT.search(sel)) else floor
    return FONT_PX.sub(lambda m: m.group(1) + (f"{lo}px" if 0 < float(m.group(2)) < lo else m.group(2) + "px"), body)


def readable_css(css, floor=15):
    """Innermost rules only; @media print and comments stay as they are."""
    parts = re.split(r"(/\*.*?\*/)", css, flags=re.S)
    if len(parts) > 1:
        keep = {}
        for i in range(1, len(parts), 2):
            keep[f"\x00{i}\x00"] = parts[i]
            parts[i] = f"\x00{i}\x00"
        out = readable_css("".join(parts), floor)
        for k, v in keep.items():
            out = out.replace(k, v)
        return out
    out, i = [], 0
    for m in re.finditer(r"@media[^{]*\bprint\b[^{]*\{", css):
        if m.start() < i:
            continue
        d, j = 1, m.end()
        while j < len(css) and d:
            d += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        out += [("css", css[i:m.start()]), ("keep", css[m.start():j])]
        i = j
    out.append(("css", css[i:]))
    rule = re.compile(r"([^{}]*)\{([^{}]*)\}")
    return "".join(t if k == "keep" else rule.sub(lambda m: m.group(1) + "{" + readable_decls(m.group(1), m.group(2), floor) + "}", t) for k, t in out)


def readable_html(html, floor=15):
    bits = re.split(r"(<svg\b.*?</svg>|<script\b.*?</script>)", html, flags=re.S)
    for i in range(0, len(bits), 2):
        b = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + readable_css(m.group(2), floor) + m.group(3), bits[i], flags=re.S)
        bits[i] = re.sub(r'(\sstyle=")([^"]*)"', lambda m: m.group(1) + readable_decls("", m.group(2), floor) + '"', b)
    return "".join(bits)


def is_light(s):
    if MARK in s:
        return False
    m = re.search(r"--(?:bg|ground)\s*:\s*(#[0-9a-fA-F]{3,6})", s)
    return bool(m and lum(parse(m.group(1))) > 0.45) or bool(re.search(r"#3ddcae", s, re.I))


if __name__ == "__main__":
    args = sys.argv[1:]
    check = bool(args) and args[0] == "--check"
    files = args[1:] if check else args
    bad = 0
    for f in files:
        s = open(f, encoding="utf-8").read()
        if check:
            if f.endswith(".html") and is_light(s):
                print("still light:", f)
                bad += 1
            continue
        if f.endswith(".css"):
            base = os.path.basename(f)
            linked = {}
            for dep in CSS_DEPS.get(base, []):
                linked.update(root_vars(open(os.path.join(SITE, dep), encoding="utf-8").read()))
            t = convert_css(s, linked)
        else:
            t = convert_html(s, os.path.abspath(f))
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
    sys.exit(1 if bad else 0)
