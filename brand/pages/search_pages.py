#!/usr/bin/env python3
"""Pages named for what owners type into Google: AI receptionist, SEO.

    python3 brand/pages/search_pages.py     # then menu.py and ai_readable.py

The head, menu and footer come from /ai-consultant-new-orleans/, so a design change there carries over on the next run.
Questions are written once: the visible answer and the search markup come from the same text.
Prices must match /prices/. No promise of rank, results or timing.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = "ai-consultant-new-orleans/index.html"
BOOK = '/?interest=AI%20Opportunity%20Assessment#contact'
COFFEE = '/?interest=Coffee%20or%20lunch#contact'
START = ('It starts with the <a href="/assessment/">AI Opportunity Assessment</a>, $500. It counts toward your first month if '
         'you go ahead within 30 days of your walkthrough.')
BIG = 'With 20 people or more, <a href="/larger-companies/">you get one monthly price in writing</a>.'

PAGES = {
    "ai-receptionist-new-orleans": {
        "title": "AI Receptionist in New Orleans: Cost and How It Works · autoants",
        "desc": "An AI receptionist for small businesses in New Orleans, from $500 a month. Your phone rings first. If nobody picks up, day or night, it answers and texts you.",
        "service": "AI receptionist and missed call text back for small businesses",
        "price": "500",
        "eyebrow": "AI receptionist · New Orleans",
        "h1": "An AI receptionist for small businesses in New Orleans",
        "lede": "Your phone rings first. If nobody picks up, day or night, an AI answers, takes the details and texts you. I call it the AI Front Desk.",
        "body": f"""
    <h2 id="cost">What an AI receptionist costs</h2>
    <p><b>From $500 a month</b> for a company under 20 people. That includes up to 300 minutes of calls a month. There&rsquo;s no setup fee. The phone and text bills are in your name, and you see the cost before I turn anything on. {BIG}</p>
    <p>{START}</p>

    <h2>What it does</h2>
    <ul>
      <li><b>Answers the calls you miss.</b> Every missed call, or only after hours. You choose.</li>
      <li><b>Takes the details:</b> name, address, what&rsquo;s wrong and how urgent it is. Then it texts them to you.</li>
      <li><b>Texts back missed callers,</b> so they know you got the call.</li>
      <li><b>Asks for an appointment</b> where your calendar allows. You confirm it.</li>
      <li><b>Writes follow-ups on quiet quotes.</b> They go out once you approve.</li>
    </ul>

    <h2>What it won&rsquo;t do</h2>
    <p>It never pretends to be a person. It says it&rsquo;s an AI in its first sentence. It never quotes a price, guesses what&rsquo;s wrong or promises when you&rsquo;ll arrive. A real emergency goes to a person by the rules you set.</p>

    <h2>AI receptionist or answering service?</h2>
    <p>An answering service puts a live person on the phone. If your callers need a human voice, choose that. An AI receptionist answers when nobody picks up, and it also handles the texts and follow-ups after the call. <a href="/compare/answering-service/">See both side by side, with prices</a>.</p>

    <h2>For your trade</h2>
    <p><a href="/hvac/">HVAC</a> · <a href="/plumbing/">Plumbing</a> · <a href="/roofing/">Roofing</a> · <a href="/electrical/">Electrical</a> · <a href="/who-we-help.html">Every other business</a></p>
""",
        "faq": [
            ("What is an AI receptionist?", "It&rsquo;s software that answers your business phone and talks with the caller. Mine picks up when nobody at your shop does, takes the details and texts them to you."),
            ("How much does an AI receptionist cost per month?", 'Mine starts at $500 a month for a company under 20 people, with up to 300 minutes of calls included. Phone and text bills are in your name. <a href="/prices/">See prices</a>.'),
            ("Is an AI answering service the same thing?", "Yes. People use both names for an AI that answers your phone. A regular answering service is different: a live person takes the call."),
            ("What is missed call text back?", "When someone calls and nobody answers, they get a text from your business right after. It&rsquo;s part of the AI Front Desk. A caller on a landline can&rsquo;t get the text."),
            ("Does it answer at night and on weekends?", "Yes, if you want it to. You choose whether it covers every missed call or only after hours."),
            ("Will callers know it&rsquo;s an AI?", "Yes. It says so in its first sentence."),
            ("Do I keep my phone number?", "Yes. Your number stays the same. Your phone rings first, and only the calls nobody picks up go to the AI."),
            ("Is it tested before it takes real calls?", 'Yes. Your line is built for your business and has to pass test calls before customers reach it. <a href="/tested/">How I test it</a>.'),
        ],
    },
    "seo-new-orleans": {
        "title": "SEO Services in New Orleans for Small Business · autoants",
        "desc": "SEO for small businesses in New Orleans, from $750 a month. I help you show up when people search Google, and when they ask ChatGPT who to call.",
        "service": "Local SEO and AI search for small businesses",
        "price": "750",
        "eyebrow": "SEO · New Orleans",
        "h1": "SEO for small businesses in New Orleans",
        "lede": "SEO means search engine optimization. I help you show up when people search Google, and when they ask ChatGPT who to call. I call it Get Found.",
        "body": f"""
    <h2 id="cost">What SEO costs</h2>
    <p><b>From $750 a month</b> for a company under 20 people. There&rsquo;s no setup fee. If your website needs rebuilding, that&rsquo;s included, and you own it. {BIG}</p>
    <p>{START}</p>

    <h2>What you get every month</h2>
    <ul>
      <li><b>Your Google Business Profile kept right:</b> hours, services, photos and your other listings.</li>
      <li><b>A post on it every week.</b></li>
      <li><b>Two new pages on your website,</b> like a page for a town you serve or a question customers ask.</li>
      <li><b>Replies to your reviews,</b> written for you to approve.</li>
      <li><b>A check of what AI says about you,</b> so you can see who ChatGPT and others name.</li>
    </ul>

    <h2>What I won&rsquo;t promise</h2>
    <p>I won&rsquo;t promise you the top spot. Nobody controls what Google or ChatGPT shows. I measure where you are now and show you the same numbers later. Your website, your Google profile and your customer list stay in your name, so you keep them if you leave.</p>

    <h2>For your trade</h2>
    <p><a href="/hvac/">HVAC</a> · <a href="/plumbing/">Plumbing</a> · <a href="/roofing/">Roofing</a> · <a href="/electrical/">Electrical</a> · <a href="/who-we-help.html">Every other business</a></p>
""",
        "faq": [
            ("How much does local SEO cost per month?", 'Every company prices it differently. Mine starts at $750 a month for a company under 20 people, and a website rebuild is included if you need one. <a href="/prices/">See prices</a>.'),
            ("How do I get my business on Google?", 'You need a Google Business Profile. It&rsquo;s free. Add your business at <a href="https://business.google.com/" rel="noopener">business.google.com</a>, and Google will ask you to prove it&rsquo;s yours. If you want help, I set it up and keep it right.'),
            ("How do I get my business to show up in ChatGPT?", 'ChatGPT names businesses it can find and read about: your website, your listings and your reviews. So the work is making those clear and the same everywhere. Nobody can promise you a spot. <a href="/hvac/show-up-in-ai-answers/">See what I found when I asked an AI about local HVAC companies</a>.'),
            ("How long does SEO take?", "It depends on where you start and who you&rsquo;re up against, so I don&rsquo;t give a date. You see the numbers every month."),
            ("Can you get me to number one on Google?", "Nobody can honestly promise that. Be careful with anyone who does."),
            ("How do I get more Google reviews?", 'Ask every customer, right after the job, with a direct link. Never pay for reviews or ask only the happy ones. <a href="/hvac/more-google-reviews/">How to do it inside Google&rsquo;s rules</a>.'),
            ("What is a Google Business Profile?", "It&rsquo;s the box with your name, hours, phone and reviews that shows up on Google and Google Maps."),
        ],
    },
}


def text(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).replace("’", "'").strip()


def build(slug, d, src):
    url = f"https://autoants.com/{slug}/"
    head, rest = src.split("<body>", 1)
    esc = lambda s: html.escape(s, quote=True)
    head = re.sub(r"<title>.*?</title>", lambda _: f"<title>{esc(d['title'])}</title>", head)
    for attr, val in (('name="description"', d["desc"]), ('property="og:title"', d["title"]), ('property="og:description"', d["desc"])):
        head = re.sub(rf'(<meta {attr} content=")[^"]*', lambda m: m[1] + esc(val), head)
    head = head.replace("ai-consultant-new-orleans/", f"{slug}/")
    old = re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)[1]
    biz = json.loads(old)["@graph"][0]
    graph = [biz,
             {"@type": "Service", "@id": url + "#service", "name": d["service"] + " in New Orleans", "serviceType": d["service"], "url": url,
              "provider": {"@id": "https://autoants.com/#business"}, "areaServed": biz["areaServed"],
              "offers": {"@type": "Offer", "url": "https://autoants.com/prices/", "priceSpecification": {
                  "@type": "UnitPriceSpecification", "minPrice": d["price"], "priceCurrency": "USD", "unitText": "month"}}},
             {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                 {"@type": "Question", "name": text(q), "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in d["faq"]]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: f'<script type="application/ld+json">{ld}</script>', head, flags=re.S)
    top = rest[:rest.index('<main id="main">')]
    foot = rest[rest.index("</main>"):]
    faq = "\n".join(f"      <details><summary>{q}</summary><p>{a}</p></details>" for q, a in d["faq"])
    main = f"""<main id="main">
    <p class="eyebrow">{d['eyebrow']}</p>
    <h1>{d['h1']}</h1>
    <p class="lede">{d['lede']}</p>
    <div class="ctas"><a class="btn" href="{BOOK}" data-cta>Book the assessment</a></div>
    <p>Questions first? Call <a href="tel:+15044991194">(504) 499-1194</a>, or <a href="{COFFEE}">let&rsquo;s get coffee or lunch</a>.</p>
{d['body']}
    <h2>Questions owners ask</h2>
    <div class="faq">
{faq}
    </div>
    <p class="sign">Lane Davis II<br><span class="small">Founder of autoants and <a href="/ai-consultant-new-orleans/">AI consultant in New Orleans</a></span></p>
  """
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    open(os.path.join(ROOT, slug, "index.html"), "w", encoding="utf-8").write(head + "<body>" + top + main + foot)
    print("wrote", slug)


if __name__ == "__main__":
    src = open(os.path.join(ROOT, SRC), encoding="utf-8").read()
    for slug, d in PAGES.items():
        build(slug, d, src)
