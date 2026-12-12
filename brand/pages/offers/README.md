# Offer pages

One page per productized service, built from one JSON file here by `brand/pages/offer_pages.py`. An offer page is the
link we put in a cold email or a walk-in follow-up. It uses the site's own chrome (trust.css + site.css, the shared
top bar and footer), so it looks like the rest of autoants.com.

| Page | JSON | Sample |
|---|---|---|
| `/king-cake-desk/` | `king-cake-desk.json` | a written example call; the audio player appears once a clip is in the folder |
| `/estimating-desk/` | `estimating-desk.json` | `samples/grambling-scope-sheet.html` (a public bid) → `estimating-desk/sample.png` + `sample.pdf` |

## Build and check

```
python3 brand/pages/offer_pages.py            # write every page, then run the checks
python3 brand/pages/offer_pages.py --check    # checks only, writes nothing; exit 1 on a problem
uvx --with playwright python brand/pages/offers/render_samples.py   # re-render sample PNG/PDF after editing a sample
```

The checks: the page matches its JSON; noindex, sitemap and links agree with `listed`; no banned words (guarantee,
best, #1, never miss, compliant, attorney, timing words), no dollar amounts; the FAQPage JSON-LD parses and matches the
page word for word; every internal link and file exists; headings are in Title Case. If tle-main is on this Mac,
`house_rules.py check --scope customer` runs on every page and sample too (set `HOUSE_RULES=` to point elsewhere).

## Add the next offer

1. Copy the JSON closest to it to `offers/<slug>.json`. The file name must equal `slug`, which is the URL.
2. Fill in the copy from the product's own facts, using only settled terms. Sections are typed blocks, shown in the
   order listed: `audio`, `sample`, `always_never`, `steps`, `list`, `price`, `faq`, `contact`. `**double stars**`
   make bold; everything else is plain text.
3. Price: show a number only if it is already on `/prices/`. Otherwise use "one flat price for the season" or "a flat
   monthly price, set with you". No price ends in 9.
4. A sample needs a real artifact. A sample document goes in `samples/`, gets a line in `render_samples.py`'s
   `SAMPLES`, and is rendered to `<slug>/sample.png` and `sample.pdf`. Public material only: never a client's
   document, name or numbers.
5. Audio: an `audio` block names `file` (for example `sample-call.mp3`) and may name `import_from`, a local folder. The
   generator copies in the first clip whose name contains "sample" and shows the player; until then the player is
   left out. Listen to the clip before committing it.
6. Run the build until the checks pass, then look at the page at phone and desktop width. Cut any section that looks
   thin rather than ship it.

## Listed or unlisted

Every offer page starts **unlisted**: `"listed": false` gives it `noindex`, keeps it out of `sitemap.xml` and
`llms.txt`, and the check fails if any other page links to it. It is reachable only by the direct link.

A page goes **listed** only after Lane says so, once the offer has proof behind it (a client result, a measured test).
To list it: set `"listed": true`, run the build (it removes `noindex` and adds the URL to `sitemap.xml`), and then add
any nav, footer or llms.txt link by hand in its own commit. Never flip it on a hunch, and never in the same commit as
copy changes.
