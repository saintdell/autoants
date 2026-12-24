#!/usr/bin/env python3
"""Pages named for what owners type into Google: AI receptionist, SEO, and the areas Lane drives to.

    python3 brand/pages/search_pages.py     # then menu.py and ai_readable.py

The head, menu and footer come from /ai-consultant-new-orleans/, so a design change there carries over on the next run.
Questions are written once: the visible answer and the search markup come from the same text.
Prices must match /prices/. No promise of rank, results or timing.
One page per area with its own facts, never one per town: town pages that differ only by name are doorway pages to Google.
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

RUN = """
    <h2>The AI Opportunity Assessment</h2>
    <p>It&rsquo;s consulting, for one flat price: <b>$500</b>. You tell me how your business works. I tell you where AI belongs in it.</p>
    <ul>
      <li><b>We talk.</b> A 1-on-1 interview, at least 45 minutes. You walk me through your week.</li>
      <li><b>I write your report.</b> Where AI belongs, where it doesn&rsquo;t, what to do first, and what it&rsquo;s worth in your own numbers.</li>
      <li><b>We go over it together.</b> You keep the bound copy and the PDF.</li>
    </ul>
    <p><a href="/assessment/">See everything in the assessment</a>.</p>

    <h2>After the report</h2>
    <p>Whatever the report turns up, I can set it up for you. It could be answering missed calls, <a href="/seo-new-orleans/">SEO</a> or cutting paperwork. Then I run it every month and plan what&rsquo;s next. If you go ahead within 30 days of our walkthrough, the $500 counts toward it. Or stop there. The report is yours to keep. <a href="/prices/">See prices</a>.</p>
"""


def asked(town, line):
    """What the AI-answer test found in one area: part of what Lane checks before the interview."""
    return f"""
    <h2>Before we meet, I do some homework</h2>
    <p>One thing I check is what AI says when someone in your area asks who to call. I tried it for air conditioning companies in {town}. {line} <a href="/hvac/show-up-in-ai-answers/">See how I test it</a>.</p>
"""


PAGES = {
    "ai-consultant-baton-rouge": {
        "title": "AI Consultant in Baton Rouge for Small Business · autoants",
        "desc": "AI consulting for small businesses in Baton Rouge, Prairieville, Gonzales and Denham Springs. It starts with a 1-on-1 interview and a written report, $500.",
        "service": "AI consulting for small businesses", "price": "500", "place": "Baton Rouge",
        "area": [("City", "Baton Rouge"), ("City", "Prairieville"), ("City", "Gonzales"), ("City", "Denham Springs")],
        "eyebrow": "AI consultant · Baton Rouge",
        "h1": "AI consultant for small businesses in Baton Rouge",
        "lede": "I&rsquo;m Lane Davis II, the founder of autoants. I&rsquo;m on the AI tools every day, looking for edges a Baton Rouge business can use. I&rsquo;ll show you where you can modernize to generate more business.",
        "body": """
    <h2>I come to you</h2>
    <p>I&rsquo;m based in New Orleans, and I drive to Baton Rouge, Prairieville, Gonzales and Denham Springs. We can also meet by phone or Zoom. You deal with me directly.</p>
    <p>I interview you at your office or shop. After that, most of the work happens inside your own accounts, so you don&rsquo;t need me down the street to keep it running.</p>
""" + RUN + asked("Baton Rouge", "I asked 8 questions, three times each. It named about 25 companies, and only 5 came up in half the answers or more.") + """
    <h2>Do you bid on public work?</h2>
    <p>My free list of public bids covers East Baton Rouge Parish. <a href="/bids/">See the list</a>.</p>
""",
        "faq": [
            ("Do you have an office in Baton Rouge?", "No. I&rsquo;m based in New Orleans and I come to you, or we meet by phone or Zoom."),
            ("What does an AI consultant do?", "I look at how your week runs: calls, quotes, jobs, bills and paperwork. Then I tell you where AI would help, where it wouldn&rsquo;t, and what each fix is worth in your own numbers."),
            ("How much does it cost?", 'The AI Opportunity Assessment is $500, the same for any size. If you want help after the report, you get that price in writing before anything starts. <a href="/prices/">See prices</a>.'),
        ],
    },
    "ai-consultant-lafayette": {
        "title": "AI Consultant in Lafayette, LA for Small Business · autoants",
        "desc": "AI consulting for small businesses in Lafayette, Broussard, Youngsville, Carencro and Scott. It starts with a 1-on-1 interview and a written report, $500.",
        "service": "AI consulting for small businesses", "price": "500", "place": "Lafayette, Louisiana",
        "area": [("City", "Lafayette"), ("City", "Broussard"), ("City", "Youngsville"), ("City", "Carencro"), ("City", "Scott")],
        "eyebrow": "AI consultant · Lafayette",
        "h1": "AI consultant for small businesses in Lafayette",
        "lede": "I&rsquo;m Lane Davis II, the founder of autoants. I&rsquo;m on the AI tools every day, looking for edges a Lafayette business can use. I&rsquo;ll show you where you can modernize to generate more business.",
        "body": """
    <h2>How we&rsquo;d meet</h2>
    <p>I&rsquo;m based in New Orleans. I can drive to Lafayette, Broussard, Youngsville, Carencro or Scott for the interview, or we can do it over Zoom. Either way, it&rsquo;s you and me.</p>
""" + RUN + asked("Lafayette", "I asked 8 questions, three times each. It named about 40 companies, and only 4 came up in half the answers or more."),
        "faq": [
            ("Do you have an office in Lafayette?", "No. I&rsquo;m based in New Orleans. I can drive over, or we meet by phone or Zoom."),
            ("Can the whole assessment be done over Zoom?", "Yes. The interview and the walkthrough both work over Zoom. You still get the PDF and a bound copy."),
            ("What kinds of businesses do you work with?", 'Owner-run companies of every kind. <a href="/who-we-help.html">See some of them</a>.'),
            ("How much does it cost?", 'The AI Opportunity Assessment is $500, the same for any size. If you want help after the report, you get that price in writing before anything starts. <a href="/prices/">See prices</a>.'),
        ],
    },
    "ai-consulting-by-zoom": {
        "title": "AI Consulting Over Zoom for Small Businesses · autoants",
        "desc": "AI consulting over Zoom for owner-run businesses outside Louisiana. A 1-on-1 interview about how your week runs, then a written report. $500, one flat price.",
        "service": "AI consulting for small businesses", "price": "500", "place": "the United States",
        "area": [("Country", "United States")],
        "eyebrow": "AI consulting · by Zoom",
        "h1": "AI consulting over Zoom",
        "note": '<a href="/?interest=Zoom%20call#contact">let&rsquo;s talk over Zoom</a>',
        "lede": "I&rsquo;m Lane Davis II, the founder of autoants. I&rsquo;m on the AI tools every day, looking for edges a business can use. I&rsquo;ll show you where you can modernize to generate more business, wherever you are.",
        "body": """
    <h2>How the interview works on a screen</h2>
    <p>I&rsquo;m based in New Orleans. We set aside at least 45 minutes, just you and me. You walk me through your week, and you share your screen to show me the software you use, the way you&rsquo;d show a new hire.</p>
    <p>It helps to have three things ready:</p>
    <ul>
      <li><b>The program your office lives in.</b> Scheduling, billing, email, or a spreadsheet you built yourself.</li>
      <li><b>One real job, start to finish.</b> From the first call to the day you got paid.</li>
      <li><b>The task you put off.</b> The one that ends up on your kitchen table at night.</li>
    </ul>
    <p>Keep private records, like payroll or health information, off the screen. I don&rsquo;t need to see them.</p>

    <h2>What you get for $500</h2>
    <p>The AI Opportunity Assessment: the interview, then a bound report on where AI belongs in your business, where it doesn&rsquo;t, what to do first, and what it&rsquo;s worth in your own numbers. We go over it together on a second call. <a href="/assessment/">See everything in it</a>.</p>

    <h2>After the report</h2>
    <p>Whatever the report turns up, I can set it up for you. It could be answering missed calls, <a href="/seo-new-orleans/">SEO</a> or cutting paperwork. Go ahead within 30 days of our walkthrough and the $500 counts toward it. <a href="/prices/">See prices</a>.</p>

    <h2>What Zoom is good for, and what it isn&rsquo;t</h2>
    <p>Phones, email, scheduling, quotes, bills and your website all show up fine on a screen, and I can set those up from here. If the problem is out in your shop or on the truck, send me photos or a short video. If something needs a person on site, the report will say so.</p>
""",
        "faq": [
            ("Should I hire someone local instead?", "You may want to, and that&rsquo;s fair. With me, you know the price before we start and you deal with me directly. The report is yours, so you can hand it to anyone near you to do the work."),
            ("What if I&rsquo;m not good with Zoom?", "I&rsquo;ll send you one link to click. If it gives you trouble, call me at (504) 499-1194 and we&rsquo;ll start by phone."),
            ("Are you anywhere near me?", 'I meet in person around <a href="/ai-consultant-new-orleans/">New Orleans</a>, <a href="/ai-consultant-metairie/">Jefferson Parish</a>, the <a href="/ai-consultant-northshore/">Northshore</a>, <a href="/ai-consultant-baton-rouge/">Baton Rouge</a> and <a href="/ai-consultant-lafayette/">Lafayette</a>. Everywhere else, it&rsquo;s Zoom.'),
        ],
    },
    "ai-consultant-metairie": {
        "title": "AI Consultant in Metairie, Kenner and Jefferson Parish · autoants",
        "desc": "AI consulting for small businesses in Metairie, Kenner, Gretna and the rest of Jefferson Parish. It starts with a 1-on-1 interview and a written report, $500.",
        "service": "AI consulting for small businesses", "price": "500", "place": "Jefferson Parish",
        "area": [("AdministrativeArea", "Jefferson Parish, Louisiana"), ("City", "Metairie"), ("City", "Kenner"), ("City", "Harahan"), ("City", "Gretna")],
        "eyebrow": "AI consultant · Jefferson Parish",
        "h1": "AI consultant for small businesses in Metairie and Jefferson Parish",
        "lede": "I&rsquo;m Lane Davis II, the founder of autoants. I grew up in Metairie. I&rsquo;m on the AI tools every day, looking for edges a Jefferson Parish business can use. I&rsquo;ll show you where you can modernize to generate more business.",
        "body": """
    <h2>Both sides of the river</h2>
    <p><b>East Bank:</b> Metairie, Kenner, Harahan, River Ridge and Jefferson.<br><b>West Bank:</b> Gretna, Harvey, Marrero and Westwego.</p>
    <p>We can meet at your office or shop, or over coffee nearby. You deal with me directly.</p>
""" + RUN + asked("Kenner", "I asked 8 questions, three times each. It named 27 companies, and only 5 came up in half the answers or more.") + """
    <h2>Contractors: parish work</h2>
    <p>My free list of public bids covers Jefferson Parish. <a href="/bids/">See the list</a>.</p>
""",
        "faq": [
            ("Which parts of Jefferson Parish do you cover?", "All of it, on both sides of the river: Metairie, Kenner, Harahan, River Ridge, Gretna, Harvey, Marrero, Westwego and nearby."),
            ("Can we meet in person?", 'Yes. I come to your office or shop. If you have questions first, <a href="/?interest=Coffee%20or%20lunch#contact">let&rsquo;s get coffee or lunch</a>.'),
            ("Is my business too small for this?", "Not if your phone rings with work and someone keeps the office moving. If your numbers are small, the report says so."),
            ("What if AI isn&rsquo;t worth it for me?", "Then the report says that. It&rsquo;s yours to keep, and you can stop there."),
        ],
    },
    "ai-consultant-northshore": {
        "title": "AI Consultant on the Northshore: Mandeville to Slidell · autoants",
        "desc": "AI consulting for small businesses in St. Tammany Parish: Mandeville, Covington, Slidell and nearby. It starts with a 1-on-1 interview and a written report, $500.",
        "service": "AI consulting for small businesses", "price": "500", "place": "St. Tammany Parish",
        "area": [("AdministrativeArea", "St. Tammany Parish, Louisiana"), ("City", "Mandeville"), ("City", "Covington"), ("City", "Slidell")],
        "eyebrow": "AI consultant · St. Tammany Parish",
        "h1": "AI consultant for small businesses on the Northshore",
        "lede": "I&rsquo;m Lane Davis II, the founder of autoants. I&rsquo;m on the AI tools every day, looking for edges a Northshore business can use. I&rsquo;ll show you where you can modernize to generate more business.",
        "body": """
    <h2>I come to you</h2>
    <p>I&rsquo;m based in New Orleans, and I cross the lake to meet at your office or shop in Mandeville, Covington, Slidell or anywhere in St. Tammany. We can also meet by phone or Zoom. You deal with me directly.</p>
""" + RUN + asked("Slidell", "I asked 8 questions, three times each. It named 33 companies, and only 4 came up in half the answers or more."),
        "faq": [
            ("Which Northshore towns do you cover?", "All of St. Tammany Parish, including Mandeville, Covington and Slidell."),
            ("Do you have an office on the Northshore?", "No. I&rsquo;m based in New Orleans and I come to you, or we meet by phone or Zoom."),
            ("How much does it cost?", 'The AI Opportunity Assessment is $500, the same for any size. If you want help after the report, you get that price in writing before anything starts. <a href="/prices/">See prices</a>.'),
        ],
    },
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
      <li><b>Two new pages on your website,</b> like a page for a town you serve or a question customers ask.</li>
      <li><b>A simple way to ask every customer for a review,</b> with replies written for you to approve.</li>
      <li><b>Work to get you named</b> on the local lists and sites AI reads.</li>
      <li><b>A map of where you show up,</b> and a check of who ChatGPT and others name.</li>
      <li><b>A weekly post</b> on your Google profile.</li>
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


CENSUS = "https://data.census.gov/table/CBP2023.CB2300CBP"

# One page per big market Lane serves over Zoom. Each has its own Census counts (County Business Patterns 2023,
# places of business with 20 to 249 people) and its own interview questions. Set "listed": True to let search engines
# list a city, then add it to sitemap.xml, llms_sections.md and TWINS in ai_readable.py.
ZOOM = {
    "new-york": {
        "city": "New York", "state": "New York", "towns": ["Brooklyn", "Queens", "Newark", "Jersey City"],
        "clock": "You&rsquo;re an hour ahead of me, so a morning call works well.",
        "count": "The Census counted 673 plumbing, heating and air companies in the New York area with 20 to 249 people, plus 524 electrical and 478 cleaning companies that size. That&rsquo;s the most of any big area I looked at.",
        "ask": [("When a building changes its schedule, who has to hear about it, and how do they find out?", "If the answer is a chain of texts, AI can read the change once and draft the note to everyone it touches."), ("How long does it take to price a new job, and who does it?", "AI can pull your past jobs like it and start the first draft, so you&rsquo;re correcting a price instead of starting from zero."), ("What does your office type twice every week?", "Typing the same thing into two programs is often the simplest thing to hand off.")],
    },
    "los-angeles": {
        "city": "Los Angeles", "state": "California", "towns": ["Long Beach", "Anaheim", "Glendale", "Pasadena"],
        "clock": "I&rsquo;m two hours ahead of you, so I can meet before your crews head out.",
        "count": "In the Los Angeles area, electrical contractors edge out everyone else: 305 of them have 20 to 249 people. Plumbing, heating and air has 300, and landscaping has 265, by the Census count.",
        "ask": [("How do you decide which crew goes where each morning?", "In that traffic, the order of stops matters. AI can suggest a route, and your dispatcher still makes the call."), ("Who turns the notes from a job walk into a quote?", "You can talk through the job on your phone while you walk it. AI turns that into a draft you fix and send."), ("What happens to a quote when the customer goes quiet?", "AI can keep the list and write the check-in. You approve it before it goes.")],
    },
    "chicago": {
        "city": "Chicago", "state": "Illinois", "towns": ["Naperville", "Elgin", "Aurora", "Joliet"],
        "clock": "We&rsquo;re on the same clock.",
        "count": "The Census counted 3,042 plumbing, heating and air companies in the Chicago area. Only 299 of them have 20 to 249 people. Another 230 electrical and 225 cleaning companies are that size.",
        "ask": [("What changes in your office the first cold week of the year?", "If everyone calls at once, AI can help sort no-heat calls from the ones that can wait until Thursday."), ("Which customers had work done last year and haven&rsquo;t heard from you since?", "The list is usually sitting in your software already. AI can pull it and draft the reminder."), ("Who reads your suppliers&rsquo; price changes, and when?", "AI can compare each bill with the last one and point out what went up.")],
    },
    "dallas": {
        "city": "Dallas", "state": "Texas", "towns": ["Fort Worth", "Arlington", "Plano", "Frisco"],
        "clock": "We&rsquo;re on the same clock.",
        "count": "Dallas and Fort Worth have 315 plumbing, heating and air companies with 20 to 249 people. Of the big areas I looked at, only New York has more. There are also 251 landscaping and 242 electrical companies that size, by the Census count.",
        "ask": [("If you added two trucks tomorrow, what would break first?", "That answer tells me where to look first. It&rsquo;s often scheduling, billing or whoever answers for both."), ("Where does the paperwork sit between the truck and the invoice?", "AI can read the job notes and photos, then draft the invoice for your office to check."), ("What do only you know how to do?", "If it lives in your head, we can record you explaining it, and AI can turn it into steps your team can follow.")],
    },
    "houston": {
        "city": "Houston", "state": "Texas", "towns": ["Katy", "Sugar Land", "Pearland", "The Woodlands"],
        "clock": "We&rsquo;re on the same clock.",
        "count": "The Census counted 229 plumbing, heating and air companies in the Houston area with 20 to 249 people. Electrical is close behind with 214, and landscaping has 183.",
        "ask": [("What does your office do when the whole city needs you on the same day?", "After a hard freeze or a flood, AI can take down who called, where they are and how bad it is, so your team starts with a list."), ("How does a job get from the field to an invoice, and who touches it?", "We count the hand-offs. Each one is a place where AI might carry the information instead of a person."), ("Which software do you pay for and barely use?", "Sometimes the fix is turning on what you already own, and the report will say so.")],
    },
    "atlanta": {
        "city": "Atlanta", "state": "Georgia", "towns": ["Marietta", "Roswell", "Alpharetta", "Decatur"],
        "clock": "You&rsquo;re an hour ahead of me, so a morning call works well.",
        "count": "In the Atlanta area, plumbing, heating and air and electrical are nearly tied. The Census counted 192 and 191 companies with 20 to 249 people. Landscaping has 156 that size.",
        "ask": [("How do you find jobs to bid on, and who reads the plans?", "AI can watch the public bid sites and pull the pages that matter to your trade. Your estimator still decides."), ("What do your estimators look up over and over?", "Put those answers in one place, and AI can find them when someone asks in plain English."), ("How do you know whether last month&rsquo;s jobs made money?", "If you find out at tax time, AI can help line up hours, materials and invoices sooner.")],
    },
    "miami": {
        "city": "Miami", "state": "Florida", "towns": ["Fort Lauderdale", "West Palm Beach", "Hialeah", "Hollywood"],
        "clock": "You&rsquo;re an hour ahead of me, so a morning call works well.",
        "count": "South Florida is roofing country. The Census counted 82 roofing companies with 20 to 249 people, more than any other big area I looked at, New York included. Plumbing, heating and air has 235 that size, and electrical has 205.",
        "ask": [("How do you keep track of which jobs are waiting on a permit or an inspection?", "AI can keep that list current and draft the update to the homeowner, so nobody has to call and ask."), ("After a big storm, how does your office decide who to call first?", "AI can sort the requests by what people describe, like an open roof or a slow leak. Your team works from the top."), ("Where do the job photos end up?", "If they&rsquo;re stuck on five phones, AI can file them by address and help you use the good ones.")],
    },
    "phoenix": {
        "city": "Phoenix", "state": "Arizona", "towns": ["Mesa", "Chandler", "Scottsdale", "Tempe"],
        "clock": "I&rsquo;m an hour ahead of you in winter and two hours ahead in summer, so I can meet before your first job.",
        "count": "The Census counted 1,737 plumbing, heating and air companies in the Phoenix area, and 218 of them have 20 to 249 people. There are 186 electrical and 174 landscaping companies that size.",
        "ask": [("What does your office look like in the hottest week of the summer?", "When every call is an emergency, AI can note who has no cooling at all and who has a unit that&rsquo;s only struggling."), ("How do you fill the calendar in the slow months?", "Your past customers are the first place to look. AI can draft the tune-up reminder, and you approve it."), ("How does a new hire learn the way you do things?", "Record your best tech explaining a job, and AI can turn it into a checklist for the next person.")],
    },
    "washington-dc": {
        "city": "Washington, DC", "state": "", "towns": ["Arlington", "Alexandria", "Bethesda", "Silver Spring"],
        "clock": "You&rsquo;re an hour ahead of me, so a morning call works well.",
        "count": "Around Washington, cleaning companies lead. The Census counted 261 with 20 to 249 people, just ahead of plumbing, heating and air with 255 and landscaping with 250.",
        "ask": [("How much of your work comes from bids, and who finds them?", "There&rsquo;s a lot of public work around Washington. AI can check the postings daily and send you only the ones that fit."), ("When a client complains, how does it get to the right crew?", "AI can read the email, match it to the building and draft both the reply and the note to the crew."), ("Which report does someone build by hand every month?", "If it comes from the same three places every time, AI can probably draft it for someone to check.")],
    },
}


def zoom_page(z):
    city, towns = z["city"], z["towns"]
    full = city + (", " + z["state"] if z["state"] else "")
    near = ", ".join(towns)
    return {
        "title": f"AI Consultant for {city} Small Businesses, by Zoom · autoants",
        "desc": f"AI consulting for small businesses in {city}, over Zoom. It starts with a 1-on-1 interview about how your week runs, then a written report. $500.",
        "service": "AI consulting for small businesses", "price": "500", "place": full, "listed": z.get("listed", False),
        "area": [("City", full)] + [("City", x) for x in towns],
        "eyebrow": f"AI consultant · {city}, by Zoom",
        "h1": f"AI consultant for small businesses in {city}",
        "note": '<a href="/?interest=Zoom%20call#contact">let&rsquo;s talk over Zoom</a>',
        "lede": f"I&rsquo;m Lane Davis II, the founder of autoants. I&rsquo;m on the AI tools every day, looking for edges a {city} business can use. I&rsquo;ll show you where you can modernize to generate more business.",
        "body": f"""
    <h2>How we&rsquo;d meet</h2>
    <p>I&rsquo;m based in New Orleans, so we meet over Zoom, whether you&rsquo;re in {city}, {near} or somewhere nearby. {z["clock"]} Share your screen and show me the software you use, the way you&rsquo;d show a new hire.</p>

    <h2>Three things I&rsquo;d ask you</h2>
    <ul>
{chr(10).join(f"      <li><b>{q}</b> {a}</li>" for q, a in z["ask"])}
    </ul>

    <h2>What you get for $500</h2>
    <p>The AI Opportunity Assessment: a 1-on-1 interview, at least 45 minutes, then a bound report on where AI belongs in your business and what to do first. <a href="/assessment/">See everything in it</a>.</p>
    <p>Whatever the report turns up, I can set it up for you: missed calls, <a href="/seo-new-orleans/">SEO</a>, paperwork or something else. The $500 counts toward it if you go ahead within 30 days of our walkthrough. <a href="/prices/">See prices</a>.</p>

    <h2>Companies your size</h2>
    <p>{z["count"]} At that size there&rsquo;s an office to run, and one owner can&rsquo;t see everything. Smaller is fine too.</p>
    <p class="small">Counts are places of business, from the U.S. Census Bureau&rsquo;s <a href="{CENSUS}">County Business Patterns, 2023</a>, for the whole metro area.</p>
""",
        "faq": [
            ("Why hire someone in New Orleans?", f"You may want someone local, and that&rsquo;s fair. With me, you know the price before we start and you deal with me directly. The report is yours, so you can hand it to anyone in {city} to do the work."),
        ],
    }


PAGES.update({f"ai-consultant-{slug}": zoom_page(z) for slug, z in ZOOM.items()})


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
    if not d.get("listed", True):  # reachable by link, kept out of search
        head = re.sub(r'\n<link rel="alternate" type="text/markdown"[^>]*>', "", head)
        head = head.replace("</title>", '</title>\n<meta name="robots" content="noindex, follow">', 1)
    old = re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)[1]
    biz = json.loads(old)["@graph"][0]
    graph = [biz,
             {"@type": "Service", "@id": url + "#service", "name": d["service"] + " in " + d.get("place", "New Orleans"), "serviceType": d["service"], "url": url,
              "provider": {"@id": "https://autoants.com/#business"}, "areaServed": [{"@type": k, "name": n} for k, n in d["area"]] if "area" in d else biz["areaServed"],
              "offers": {"@type": "Offer", "url": "https://autoants.com/assessment/", "price": d["price"], "priceCurrency": "USD",
                         "description": "AI Opportunity Assessment: one flat price, paid once"} if d["service"].startswith("AI consulting") else {
                  "@type": "Offer", "url": "https://autoants.com/prices/", "priceSpecification": {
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
    <p>Questions first? Call <a href="tel:+15044991194">(504) 499-1194</a>, or {d.get("note") or f'<a href="{COFFEE}">let&rsquo;s get coffee or lunch</a>'}.</p>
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
