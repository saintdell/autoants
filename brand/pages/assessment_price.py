"""The starting price of the AI Opportunity Assessment, changed everywhere at once.

    python3 brand/pages/assessment_price.py            # list every place it appears
    python3 brand/pages/assessment_price.py 500 1000   # change it, then rebuild the generated pages

Only the assessment's own wordings are touched ("from $500, based on the size...", "by company size", "starts at $500"
and its minPrice in the page data), so other $500 prices stay put. The homepage names no number on purpose.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
W = lambda n: f"{n:,}"


def pats(n):
    p, raw = re.escape("$" + W(n)), str(n)
    return [(re.compile(rf"((?:[Ff]rom|starts at) )\$?{p[1:] if p[0] == '$' else p}(?=(?:</?[a-z]+>)*,? ?(?:based on the size|by company size))"), r"\g<1>$%s"),
            (re.compile(rf'("offer_map": \["\$){W(n)}( AI Opportunity Assessment")'), r'\g<1>%s\g<2>'),
            (re.compile(rf'("minPrice":\s*)"{raw}"'), r'\g<1>"%s"')]


def main(a):
    old, new = (int(a[0]), int(a[1])) if len(a) == 2 else (None, None)
    files = [f for f in subprocess.run(["git", "ls-files", "*.html", "*.md", "*.txt", "*.json", "*.py"], cwd=ROOT,
                                       capture_output=True, text=True).stdout.split() if not f.endswith("assessment_price.py")]
    total = 0
    for f in files:
        s = o = (ROOT / f).read_text(errors="ignore")
        for cur in ([old] if old else [500, 1000]):
            for i, (rx, rep) in enumerate(pats(cur)):
                k = len(rx.findall(s)); total += k
                if not old and k: print(f"{f}: {k} at ${W(cur)}")
                if old: s = rx.sub(rep % (str(new) if i == 2 else W(new)), s)
        if s != o: (ROOT / f).write_text(s)
    if old:
        for g in ("hvac_pages", "trade_pages", "ai_readable"):
            subprocess.run([sys.executable, str(ROOT / f"brand/pages/{g}.py")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    print(total, "places", f"changed from ${W(old)} to ${W(new)}" if old else "found")


if __name__ == "__main__":
    main(sys.argv[1:])
