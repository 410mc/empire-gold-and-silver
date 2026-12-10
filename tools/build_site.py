import re
#!/usr/bin/env python3
"""Generates the static site into ./public. Run: python3 tools/build_site.py"""
import os, json, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
SITE = "https://www.empiregoldandsilver.com"
INDEXNOW_KEY = "7c1e5a9b2d4f48e6a0b3c8d1f2e94a57"
NAME = "Empire Gold and Silver"
PHONE = "(706) 866-4000"
TEL = "+17068664000"
EMAIL = "empirenumiscorp@gmail.com"
STREET = "1132 Battlefield Parkway"
CITY, STATE, ZIP = "Fort Oglethorpe", "GA", "30742"
MAPS = "https://www.google.com/maps/search/?api=1&query=1132+Battlefield+Parkway+Fort+Oglethorpe+GA+30742"
X_URL = "https://twitter.com/EmpireGandS"
FB_URL = "https://www.facebook.com/empiregands/"
IG_URL = "https://www.instagram.com/empiregold_silver/"
KITCO = "https://www.kitco.com/"
TODAY = "2026-12-01"

esc = lambda s: html.escape(s, quote=False)
attr = lambda s: html.escape(s, quote=True)

def write(rel, content):
    p = os.path.join(PUB, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if rel.endswith(".html"):
        m = re.search(r"<h3[ >]", content)
        if m and "<h2" not in content[:m.start()].split("</h1>")[-1]:
            content = content[:m.start()] + '<h2 class="sr-only">Overview</h2>' + content[m.start():]
    open(p, "w", encoding="utf-8").write(content)

def has_img(name):
    return os.path.exists(os.path.join(PUB, "assets", "images", name))

# ---------------------------------------------------------------- art
def coin_svg(uid, label=None):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'''<svg viewBox="0 0 100 100" {aria}><defs>
<linearGradient id="cg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff1b8"/><stop offset=".35" stop-color="#e2b84f"/><stop offset=".7" stop-color="#b08522"/><stop offset="1" stop-color="#7c5a10"/></linearGradient>
<linearGradient id="ci{uid}" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbe69a"/><stop offset="1" stop-color="#a57a1a"/></linearGradient></defs>
<circle cx="50" cy="50" r="48" fill="url(#cg{uid})" stroke="#6b4e0f" stroke-width="1.2"/>
<circle cx="50" cy="50" r="43" fill="none" stroke="#7a5a12" stroke-width="1.6" stroke-dasharray="1.3 3.6" stroke-linecap="round"/>
<circle cx="50" cy="50" r="37" fill="url(#ci{uid})" stroke="#7a5a12" stroke-width="1"/>
<text x="50" y="64" text-anchor="middle" font-family="Georgia,serif" font-size="44" font-weight="700" fill="#6b4e0f">E</text>
<path d="M22 24a40 40 0 0 1 30-10" fill="none" stroke="#fff8d6" stroke-width="2.2" stroke-linecap="round" opacity=".7"/></svg>'''

# ---------------------------------------------------------------- shared blocks
def business_node():
    n = {"@type": ["Store", "LocalBusiness"], "@id": SITE + "/#business", "name": NAME, "url": SITE + "/",
         "telephone": "+1-706-866-4000", "email": EMAIL,
         "description": "Buyer and seller of gold, silver, platinum, diamonds, rare coins and currency in Fort Oglethorpe, Georgia, serving Chattanooga and the Southeast.",
         "image": SITE + "/assets/images/og-image.jpg", "logo": SITE + "/assets/images/logo.png",
         "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": CITY, "addressRegion": STATE, "postalCode": ZIP, "addressCountry": "US"},
         "areaServed": [{"@type": "City", "name": c} for c in ["Chattanooga, TN", "Fort Oglethorpe, GA", "Ringgold, GA", "Rossville, GA", "Dalton, GA", "East Ridge, TN", "Cleveland, TN"]],
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "10:00", "closes": "17:00"}],
         "sameAs": [X_URL, FB_URL, IG_URL], "hasMap": MAPS,
         "aggregateRating": {"@type": "AggregateRating", "ratingValue": GOOGLE_RATING, "reviewCount": GOOGLE_REVIEWS, "bestRating": "5", "worstRating": "1"},
         "knowsAbout": ["Gold buying", "Silver buying", "Platinum buying", "Diamond buying", "Rare coins", "Numismatics", "NGC and PCGS graded coins", "Confederate currency", "Scrap gold", "Bullion"],
         "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in ["Buy gold", "Buy silver", "Buy platinum", "Buy diamonds", "Sell rare coins", "Sell bullion"]],
         "employee": [{"@id": SITE + "/about/#wes"}, {"@id": SITE + "/about/#derrick"}]}
    return n

def faq_html(groups):
    out = ['<div class="faq">']
    for grp, items in groups:
        if grp: out.append(f'<div class="faq-group"><h3>{esc(grp)}</h3>')
        for q, a in items:
            out.append(f'<details><summary>{esc(q)}</summary><div class="a"><p>{a}</p></div></details>')
        if grp: out.append('</div>')
    out.append('</div>')
    return "\n".join(out)

def strip_tags(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def faq_node(groups, pid):
    return {"@type": "FAQPage", "@id": pid + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
        for _, items in groups for q, a in items]}

NAV_TILES = [("/sell-gold/", "t-au", "79", "Au", "Gold"), ("/sell-silver/", "t-ag", "47", "Ag", "Silver"),
             ("/sell-platinum/", "t-pt", "78", "Pt", "Platinum"), ("/sell-diamonds/", "t-c", "6", "C", "Diamonds"),
             ("/rare-coins/", "t-co", "&#9733;", "&cent;", "Coins")]
NAV_LINKS = [("/gold-info/", "Prices"), ("/guides/", "Guides"), ("/about/", "About"), ("/faq/", "FAQ")]

def header(path):
    cur = lambda p: ' aria-current="page"' if p == path else ""
    tiles = "".join(f'<li><a class="{c}" href="{p}"{cur(p)} aria-label="Sell {n}"><i>{num}</i><b>{sym}</b><span>{n}</span></a></li>' for p, c, num, sym, n in NAV_TILES)
    links = "".join(f'<li><a href="{p}"{cur(p)}>{n}</a></li>' for p, n in NAV_LINKS)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topband"><div class="wrap"><span><a href="tel:{TEL}">Call today: {PHONE}</a></span><span class="addr">{STREET}, {CITY}, {STATE} {ZIP}<span class="sep">|</span>Serving Chattanooga &amp; the Southeast</span></div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="/" aria-label="{NAME} home"><span class="coin">{coin_svg("h")}</span><span><b>EMPIRE</b><small>Gold &amp; Silver</small></span></a>
<button class="nav-toggle" aria-expanded="false" aria-controls="primary-nav" type="button">Menu</button>
<nav class="site-nav" id="primary-nav" aria-label="Primary"><ul class="tiles">{tiles}</ul>
<ul class="links">{links}<li><a class="cta" href="/contact/"{cur("/contact/")}>Get a Quote</a></li></ul></nav></div></header>'''

def footer():
    sell = "".join(f'<li><a href="{p}">{n}</a></li>' for p, n in [("/sell-gold/", "Sell gold"), ("/sell-silver/", "Sell silver"), ("/sell-platinum/", "Sell platinum"), ("/sell-diamonds/", "Sell diamonds"), ("/scrap-gold/", "Scrap gold"), ("/buy-gold-and-silver/", "Buy bullion"), ("/rare-coins/", "Rare coins"), ("/currency/", "Currency")])
    learn = "".join(f'<li><a href="{p}">{n}</a></li>' for p, n in [("/gold-info/", "Gold prices"), ("/guides/", "Guides"), ("/guides/precious-metal-melt-value-calculator/", "Melt value calculator"), ("/coin-grading/", "Coin grading"), ("/service-area/", "Service area"), ("/faq/", "FAQ"), ("/about/", "About us"), ("/privacy/", "Privacy")])
    return f'''<footer class="site-footer"><div class="wrap"><div class="footer-grid">
<div><h2>{NAME}</h2><address><p>{STREET}<br>{CITY}, {STATE} {ZIP}</p><p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></address>
<p><a href="{X_URL}" rel="noopener">X</a> &middot; <a href="{FB_URL}" rel="noopener">Facebook</a> &middot; <a href="{IG_URL}" rel="noopener">Instagram</a></p></div>
<div><h2>Buy &amp; sell</h2><ul>{sell}</ul></div>
<div><h2>Learn</h2><ul>{learn}</ul></div>
<div><h2>Visit us</h2><p>Largest buyer and seller of gold, silver, platinum and diamonds in the Chattanooga area and the Southeast, with over 20 years in precious metals and collectibles.</p><p><a href="{MAPS}" rel="noopener">Get directions</a></p></div>
</div><div class="legal"><span>&copy; {NAME}. All rights reserved.</span><span>Precious metal prices change constantly. Call for a current quote.</span></div></div></footer>'''

def layout(path, title, desc, body, kind="WebPage", crumbs=None, faqs=None, extra_head="", noindex=False, nodes=None):
    url = SITE + path
    crumbs = crumbs or [("Home", "/")]
    graph = [business_node(),
             {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": NAME, "publisher": {"@id": SITE + "/#business"}, "inLanguage": "en-US"},
             {"@type": kind, "@id": url + "#webpage", "url": url, "name": title, "description": desc, "isPartOf": {"@id": SITE + "/#website"},
              "about": {"@id": SITE + "/#business"}, "inLanguage": "en-US", "primaryImageOfPage": SITE + "/assets/images/og-image.jpg"},
             {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}]
    if faqs: graph.append(faq_node(faqs, url))
    if nodes: graph.extend(nodes)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large,max-snippet:-1"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{url}"><meta name="robots" content="{robots}"><meta name="theme-color" content="#0c0a07">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{attr(title)}">
<meta property="og:description" content="{attr(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/images/og-image.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{attr(title)}"><meta name="twitter:description" content="{attr(desc)}">
<meta name="twitter:image" content="{SITE}/assets/images/og-image.jpg">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/css/styles.css">
<script src="/assets/js/gtm.js" async></script>
<script type="application/ld+json">{ld}</script>{extra_head}</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/main.js" defer></script>{"<script src=\"/assets/js/calc.js\" defer></script>" if "melt-calc" in body else ""}
</body></html>
'''

def page_hero(h1, lede, crumbs):
    items = "".join((f'<li><a href="{u}">{esc(n)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{esc(n)}</li>') for i, (n, u) in enumerate(crumbs))
    return f'<section class="page-hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol>{items}</ol></nav><h1>{esc(h1)}</h1><p>{lede}</p></div></section>'

def cta_band(h="Ready for a quote on your gold, silver, coins or diamonds?", p=None):
    p = p or f"Call <a href=\"tel:{TEL}\">{PHONE}</a> or stop by {STREET} in {CITY}, {STATE}. Compare our price, then decide."
    return f'<section class="cta-band"><div class="wrap"><h2>{h}</h2><p>{p}</p><div class="btn-row"><a class="btn" href="tel:{TEL}">Call {PHONE}</a><a class="btn ghost" href="/contact/">Send a message</a></div></div></section>'

def related(*items):
    return '<ul class="related">' + "".join(f'<li><a href="{p}">{esc(n)}</a></li>' for p, n in items) + '</ul>'

LINK = {
 "gold": ("/sell-gold/", "Sell gold"), "silver": ("/sell-silver/", "Sell silver"), "plat": ("/sell-platinum/", "Sell platinum"),
 "dia": ("/sell-diamonds/", "Sell diamonds"), "scrap": ("/scrap-gold/", "Scrap gold"), "bull": ("/buy-gold-and-silver/", "Buy bullion"),
 "coins": ("/rare-coins/", "Rare coins"), "grade": ("/coin-grading/", "Coin grading"), "cur": ("/currency/", "Currency"),
 "area": ("/service-area/", "Service area"), "faq": ("/faq/", "FAQ"), "calc": ("/guides/precious-metal-melt-value-calculator/", "Melt value calculator"),
 "prices": ("/gold-info/", "Gold prices"), "contact": ("/contact/", "Contact"), "about": ("/about/", "About us"),
 "sellg": ("/guides/how-to-sell-gold-for-the-best-price/", "How to sell gold"), "karat": ("/guides/gold-karat-purity-chart/", "Karat chart"),
 "junk": ("/guides/silver-coin-melt-values/", "Silver coin values"), "real": ("/guides/how-to-tell-if-gold-is-real/", "Is my gold real?"),
 "dg": ("/guides/how-diamonds-are-valued/", "How diamonds are valued"),
}
def rel(*keys): return related(*[LINK[k] for k in keys])

def service_node(path, name, desc):
    return {"@type": "Service", "@id": SITE + path + "#service", "name": name, "description": desc, "url": SITE + path,
            "provider": {"@id": SITE + "/#business"}, "areaServed": [{"@type": "City", "name": "Chattanooga, TN"}, {"@type": "City", "name": "Fort Oglethorpe, GA"}, {"@type": "AdministrativeArea", "name": "Southeast United States"}]}

def article_node(path, headline, desc):
    return {"@type": "Article", "@id": SITE + path + "#article", "headline": headline, "description": desc, "mainEntityOfPage": SITE + path,
            "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en-US",
            "author": {"@id": SITE + "/#business"}, "publisher": {"@id": SITE + "/#business"}, "image": SITE + "/assets/images/og-image.jpg"}

# ---------------------------------------------------------------- FAQ content
CALLUS = f'Call us at <a href="tel:{TEL}">{PHONE}</a>'
FAQ_SELL = [
 ("Where can I sell gold and silver near Chattanooga?", f"Empire Gold and Silver buys gold, silver, platinum, diamonds, rare coins and currency at {STREET} in {CITY}, Georgia, serving Chattanooga and the Southeast. {CALLUS} before you visit."),
 ("Does Empire Gold and Silver buy and sell to the general public?", "Yes. Empire has been mostly a wholesale, dealer-to-dealer business, and now offers buying and selling to the general public as well."),
 ("What does Empire Gold and Silver buy?", "Gold, silver, platinum, diamonds, bullion, scrap gold and jewelry, rare coins (including NGC and PCGS graded coins) and currency, including Confederate currency."),
 ("What should I bring when I sell?", "Bring the items themselves, any original boxes, certificates or grading slabs that came with them, and a valid government-issued photo ID, which is standard practice for precious metals dealers. Call ahead to confirm what to bring for your items."),
 ("How do you decide what my gold or silver is worth?", "Scrap value starts with weight, purity and the current spot price of the metal. Collectible items such as rare coins can be worth more than their metal content, so they are valued on rarity, condition and demand as well."),
 ("Should I compare prices before I sell?", "Yes. Empire encourages customers to compare prices and shop around. Ask each buyer how the offer was calculated, then choose the one you are comfortable with."),
]
FAQ_METALS = [
 ("What is the spot price?", "The spot price is the current market price for one troy ounce of a metal for immediate delivery. Dealers use it as the starting point for quotes, then adjust for purity, form and their own costs. See live spot prices at <a href=\"https://www.kitco.com/\" rel=\"noopener\">Kitco</a>."),
 ("What is a troy ounce?", "A troy ounce is the unit used for precious metals and equals about 31.1035 grams. It is heavier than the everyday avoirdupois ounce (about 28.35 grams), so a scale set to ounces can give the wrong answer."),
 ("What is the difference between melt value and numismatic value?", "Melt value is what the metal in an item is worth by weight and purity. Numismatic value is the premium collectors pay for rarity, condition and demand. A common, worn coin is usually worth roughly its melt value, while a scarce coin in high grade can be worth far more."),
 ("How can I tell the karat of my gold?", "Look for a stamp such as 10K, 14K, 18K, 24K, or a fineness mark such as 417, 585, 750 or 999. Pieces without a stamp can be tested by a dealer. See our <a href=\"/guides/gold-karat-purity-chart/\">karat chart</a>."),
 ("Is gold-filled or gold-plated jewelry worth melting?", "Marks like GF, GP, HGE or RGP mean the piece is gold-filled or plated, not solid gold, so it has little to no scrap value. Bring it in if you are unsure and we can tell you."),
 ("Do you buy broken jewelry and single earrings?", "Broken chains, single earrings and unwanted jewelry are generally valued by weight and purity. See our <a href=\"/scrap-gold/\">scrap gold</a> page."),
]
FAQ_COINS = [
 ("Should I clean my old coins before selling them?", "No. Cleaning, polishing or scrubbing a coin usually lowers its value to collectors, sometimes dramatically. Leave coins as they are and let a numismatist look at them."),
 ("What are NGC and PCGS?", "NGC (Numismatic Guaranty Company) and PCGS (Professional Coin Grading Service) are third-party grading services that authenticate coins, assign a grade on a 1 to 70 scale and seal the coin in a protective holder. See our <a href=\"/coin-grading/\">coin grading</a> page."),
 ("Do you buy Confederate currency?", "Confederate currency is part of the currency Empire handles. Bring your notes in or call to ask. See our <a href=\"/currency/\">currency</a> page."),
 ("Are Morgan and Peace silver dollars worth more than silver value?", "Often yes. Morgan dollars (1878 to 1921) and Peace dollars (1921 to 1935) each contain about 0.7734 troy ounces of pure silver, and many dates and mint marks carry collector premiums above that. Condition and rarity decide how much."),
 ("Where can I get help as a coin collector?", f"Collectors can get help at Empire's {CITY}, GA retail location, where numismatists are available."),
]
FAQ_LOCAL = [
 ("Where is Empire Gold and Silver located?", f"{STREET}, {CITY}, {STATE} {ZIP}, just south of Chattanooga, Tennessee across the Georgia line."),
 ("What are Empire Gold and Silver's hours?", f"We are open Monday through Friday, 10 am to 5 pm. Call <a href=\"tel:{TEL}\">{PHONE}</a> to confirm before you visit."),
 ("What areas do you serve?", "Chattanooga and the surrounding Tennessee and Georgia communities, plus customers across the Southeast. See our <a href=\"/service-area/\">service area</a> page."),
]
FAQ_ALL = [("Selling gold, silver and more", FAQ_SELL), ("Metals and pricing", FAQ_METALS), ("Rare coins and currency", FAQ_COINS), ("Visiting Empire", FAQ_LOCAL)]
FAQ_HOME = [("", FAQ_SELL[:4] + [FAQ_METALS[0], FAQ_COINS[0]])]

def soon_img(name, alt, w, h, cls=""):
    return f'<img src="/assets/images/{name}" alt="{attr(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"{(" class=%s" % chr(34)+cls+chr(34)) if cls else ""}>'

# ---------------------------------------------------------------- pages
ROCKY_WIDGET = "7z2nxv6ct"
GOOGLE_RATING, GOOGLE_REVIEWS = "4.4", "113"  # from Rocky widget (Google Places data) on 2026-12-10
def reviews_section(cls=""):
    return f'<section class="section {cls}"><div class="wrap"><div class="section-head"><h2>What our customers say</h2><p>Rated {GOOGLE_RATING} out of 5 from {GOOGLE_REVIEWS} Google reviews. Recent reviews below.</p></div><div data-rsm-reviews="{ROCKY_WIDGET}"></div><script async src="https://rocky.joinrsm.com/widget.js"></script></div></section>'

def page_home():
    tiles = [("/sell-gold/", "t-au", "79", "Au", "Sell Gold", "Jewelry, coins, bars and scrap gold, valued by weight and purity."),
             ("/sell-silver/", "t-ag", "47", "Ag", "Sell Silver", "Silver coins, bullion, sterling and more."),
             ("/sell-platinum/", "t-pt", "78", "Pt", "Sell Platinum", "Platinum jewelry, bullion and coins."),
             ("/sell-diamonds/", "t-c", "6", "C", "Sell Diamonds", "Loose stones and diamond jewelry, with certificates welcome."),
             ("/rare-coins/", "t-co", "&#9733;", "&cent;", "Rare Coins", "Morgan and Peace dollars, commemoratives, ancients and graded coins."),
             ("/currency/", "t-ag", "$", "$", "Currency", "Paper money including Confederate currency.")]
    cards = "".join(f'<a class="card" href="{p}"><div class="tile {c}"><i>{n}</i><b>{s}</b></div><h3>{t}</h3><p>{d}</p><span class="more">Learn more &rarr;</span></a>' for p, c, n, s, t, d in tiles)
    body = f'''<section class="hero"><div class="wrap"><div>
<span class="eyebrow">Fort Oglethorpe, GA &middot; Serving Chattanooga &amp; the Southeast</span>
<h1>Chattanooga&rsquo;s Best Pricing On <span class="shine-au">Gold</span>, <span class="shine-ag">Silver</span>, <span class="shine-pt">Platinum</span>, and <span class="shine-di">Diamonds</span></h1>
<p class="lede">The largest buyer and seller of gold, silver, platinum, and diamonds in the Chattanooga area and the Southeast, with over 20 years in precious metals and collectibles.</p>
<div class="btn-row"><a class="btn" href="tel:{TEL}">Call {PHONE}</a><a class="btn ghost" href="/contact/">Get a Quote</a></div>
<div class="chips"><span>Gold</span><span>Silver</span><span>Platinum</span><span>Diamonds</span><span>Rare Coins</span><span>Currency</span></div>
</div><div class="hero-art">{coin_svg("b", "Gold coin marked E for Empire")}</div></div></section>
<div class="ribbon" aria-hidden="true"><div>{"".join('<span>Gold</span><em>&bull;</em><span>Silver</span><em>&bull;</em><span>Platinum</span><em>&bull;</em><span>Diamonds</span><em>&bull;</em><span>Rare Coins</span><em>&bull;</em><span>Currency</span><em>&bull;</em><span>Fort Oglethorpe, GA</span><em>&bull;</em>' for _ in range(4))}</div></div>
<section class="section"><div class="wrap">
<div class="answer"><p><strong>Empire Gold and Silver buys and sells gold, silver, platinum, diamonds, rare coins and currency at {STREET} in {CITY}, Georgia, serving Chattanooga and the Southeast.</strong> The company is owned by Wes Mull and has more than 20 years of experience in precious metals and collectibles. {CALLUS} for a current quote.</p></div>
<div class="grid g3">
<div class="card"><h3>Reliable</h3><p>Coin collectors can get help at our {CITY}, GA retail location, where numismatists are available.</p></div>
<div class="card"><h3>Experienced</h3><p>Our business is mostly wholesale, and we now offer buying and selling to the general public.</p></div>
<div class="card"><h3>Superior Quality</h3><p>We encourage you to compare prices and shop around. We are confident in what we offer.</p></div>
</div></div></section>
<section class="section cream"><div class="wrap"><div class="section-head"><h2>What we buy and sell</h2><p>From a broken gold chain to a graded Morgan dollar, bring it in and we will tell you what it is worth.</p></div>
<div class="grid g3">{cards}</div></div></section>
<section class="section"><div class="wrap"><div class="section-head"><h2>Inside the shop</h2><p>Silver dollars, coin rolls, large-size notes, Krugerrands and graded gold, all bought and sold at our Fort Oglethorpe store.</p></div>
<div class="photo-strip">{"".join(f'<img src="/assets/photos/store-{i}.jpg" alt="{t}" width="600" height="{800 if i>2 else 450}" loading="lazy">' for i,t in [(1,"Stack of silver dollars and a graded coin"),(2,"Rolls of vintage quarters in a box"),(3,"Large-size United States gold certificates and notes"),(4,"Stacks of gold Krugerrand coins"),(5,"PCGS graded 1922 Grant gold dollar")])}</div></div></section>
<section class="section"><div class="wrap"><div class="split"><div>
<h2>Your trusted source for rare coins</h2>
<p>Collectors come to Empire for a wide range of coins and currency, and our numismatists are on hand at the {CITY} retail location to help.</p>
<ul class="checks"><li>Modern commemorative coins</li><li>Ancient coins</li><li>Morgan and Peace silver dollars</li><li>NGC- and PCGS-graded coins</li><li>Currency, including Confederate currency</li></ul>
<div class="btn-row"><a class="btn dark" href="/rare-coins/">Explore rare coins</a></div></div>
<div class="card"><h3>How selling works</h3><ol class="steps">
<li><h3>Call or visit</h3><p>Reach us at {PHONE} or stop by {STREET}.</p></li>
<li><h3>We identify and value</h3><p>We identify, test and weigh your items against the current market.</p></li>
<li><h3>Compare, then decide</h3><p>Shop around if you like. We encourage it.</p></li></ol></div></div></div></section>
<section class="section dark"><div class="wrap"><div class="section-head"><h2>Know before you sell</h2><p>Free guides and tools from the Empire team.</p></div>
<div class="grid g3">
<a class="card" href="/guides/precious-metal-melt-value-calculator/"><h3>Melt value calculator</h3><p>Estimate what the gold, silver or platinum in your items is worth.</p><span class="more">Open the calculator &rarr;</span></a>
<a class="card" href="/guides/how-to-sell-gold-for-the-best-price/"><h3>How to sell gold for the best price</h3><p>Eight steps that protect you whoever you sell to.</p><span class="more">Read the guide &rarr;</span></a>
<a class="card" href="/guides/gold-karat-purity-chart/"><h3>Gold karat and purity chart</h3><p>What 10K, 14K, 18K and 24K really mean, and which stamps to look for.</p><span class="more">See the chart &rarr;</span></a>
</div></div></section>
<section class="section"><div class="wrap"><div class="split"><div><h2>Meet the team</h2>
<p>Wes Mull has been in the coin business since 2002 and has dealt in coins, diamonds, bullion and scrap gold. His brother Derrick Mull, our bookkeeper, has been in the business since 2008. Both were born and raised in North Georgia.</p>
<ul class="badges"><li>RAPNet member</li><li>NGC</li><li>PCGS</li></ul><div class="btn-row"><a class="btn dark" href="/about/">About Empire</a></div></div>
<div class="card"><h3>Visit Empire Gold and Silver</h3><address><p><strong>{STREET}<br>{CITY}, {STATE} {ZIP}</strong></p><p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></address>
<p><strong>Hours:</strong> Monday&ndash;Friday, 10 am&ndash;5 pm.</p><div class="btn-row"><a class="btn" href="{MAPS}" rel="noopener">Get directions</a></div></div></div></div></section>
{reviews_section()}
<section class="section cream"><div class="wrap"><div class="section-head"><h2>Frequently asked questions</h2></div>{faq_html(FAQ_HOME)}<p><a href="/faq/">See all questions &rarr;</a></p></div></section>
{cta_band()}'''
    return layout("/", "Gold, Silver, Platinum & Diamond Buyers | Empire Gold and Silver",
        "Chattanooga's best pricing on gold, silver, platinum and diamonds. Buy and sell rare coins and currency in Fort Oglethorpe, GA. Over 20 years of experience.",
        body, faqs=FAQ_HOME)

def about_nodes():
    return [{"@type": "Person", "@id": SITE + "/about/#wes", "name": "Wes Mull", "jobTitle": "Owner", "worksFor": {"@id": SITE + "/#business"}, "url": SITE + "/about/",
             "description": "Coin dealer in the business since 2002, with experience in coins, diamonds, bullion and scrap gold.", "knowsAbout": ["Coins", "Diamonds", "Bullion", "Scrap gold"]},
            {"@type": "Person", "@id": SITE + "/about/#derrick", "name": "Derrick Mull", "jobTitle": "Bookkeeper", "worksFor": {"@id": SITE + "/#business"}, "url": SITE + "/about/"}]

def page_about():
    crumbs = [("Home", "/"), ("About", "/about/")]
    wes = soon_img("wes-mull-empire-gold-and-silver.jpg", "Wes Mull, owner of Empire Gold and Silver", 320, 320) if has_img("wes-mull-empire-gold-and-silver.jpg") else '<div class="avatar" aria-hidden="true">WM</div>'
    der = soon_img("derrick-mull-empire-gold-and-silver.jpg", "Derrick Mull, bookkeeper at Empire Gold and Silver", 320, 320) if has_img("derrick-mull-empire-gold-and-silver.jpg") else '<div class="avatar" aria-hidden="true">DM</div>'
    body = page_hero("About Empire Gold and Silver", "A family-run coin and precious metals business in Fort Oglethorpe, Georgia, owned by Wes Mull.", crumbs) + f'''
<section class="section"><div class="wrap">
<div class="answer"><p><strong>Empire Gold and Silver is a coin and precious metals dealer in {CITY}, Georgia, owned by Wes Mull.</strong> Mostly a wholesale, dealer-to-dealer business, Empire recently began offering buying and selling to the general public.</p></div>
<div class="people">
<div class="card" id="wes">{wes}<h2>Wes Mull, Owner</h2>
<p>Wes has been in the coin business since 2002, when he started with a summer job in shipping and receiving for his uncle, who spent 50 years in the coin business. After three years there, he worked five years with his mentor, Brian Beardsley, before starting his own business. He has dealt in coins, diamonds, bullion and scrap gold.</p>
<p>Born and raised in North Georgia, Wes enjoys long-distance running, college and professional football, and time with his family. He collects coins, and his favorite is a Saint-Gaudens $20 gold piece. As a child he collected baseball cards.</p></div>
<div class="card" id="derrick">{der}<h2>Derrick Mull, Bookkeeper</h2>
<p>Derrick has been in the business with his brother since 2008. His background is in history, business and philosophy.</p>
<p>Born and raised in North Georgia, Derrick enjoys caving, debating and reading. He collects comic books, especially Gold Key Comics. He did not collect anything as a child.</p></div></div>
</div></section>
{reviews_section("cream")}
<section class="section"><div class="wrap"><div class="split"><div class="prose"><h2>What we do</h2>
<p>Empire buys and sells gold, silver, platinum, diamonds, rare coins and currency. Coin collectors can get help at our {CITY}, GA retail location, where numismatists are available, and our goal is simple: fair, competitive pricing backed by real experience.</p>
<p>We invite you to compare prices and shop around. When you do, we think you will come back to Empire.</p>{rel("gold","silver","plat","dia","coins","cur")}</div>
<div class="card"><h3>Industry affiliations</h3><ul class="badges"><li>RAPNet member</li><li>NGC</li><li>PCGS</li></ul>
<p>RAPNet is a diamond trading network, and NGC and PCGS are the leading coin grading services.</p></div></div></div></section>
{cta_band()}'''
    return layout("/about/", "About Empire Gold and Silver | Wes & Derrick Mull",
        "Meet Wes and Derrick Mull of Empire Gold and Silver, a family-run coin and precious metals dealer in Fort Oglethorpe, GA, in business since 2002.",
        body, kind="AboutPage", crumbs=crumbs, nodes=about_nodes())

def page_contact():
    crumbs = [("Home", "/"), ("Contact", "/contact/")]
    head = ""
    opts = "".join(f'<option value="{attr(o)}">{esc(o)}</option>' for o in ["Selling gold", "Selling silver", "Selling platinum", "Selling diamonds", "Rare coins", "Buying bullion", "Currency", "Something else"])
    body = page_hero("Contact Empire Gold and Silver", f"Call {PHONE}, send a message, or stop by our {CITY}, GA location.", crumbs) + f'''
<section class="section"><div class="wrap contact-grid"><div>
<h2>Send a message</h2>
<div id="form-status" class="form-status" role="status" aria-live="polite"></div>
<form id="contact-form" class="form" action="/api/contact" method="post">
<div class="two"><div><label for="name">Name <span>(required)</span></label><input type="text" id="name" name="name" autocomplete="name" required maxlength="120"></div>
<div><label for="email">E-mail <span>(required)</span></label><input type="email" id="email" name="email" autocomplete="email" required maxlength="200"></div></div>
<div class="two"><div><label for="phone">Phone <span>(required)</span></label><input type="tel" id="phone" name="phone" autocomplete="tel" required maxlength="40"></div>
<div><label for="interest">I am interested in</label><select id="interest" name="interest">{opts}</select></div></div>
<div><label for="message">Message <span>(required)</span></label><textarea id="message" name="message" required maxlength="5000"></textarea></div>
<div class="trap" aria-hidden="true"><label for="company">Leave this field empty</label><input type="text" id="company" name="company" tabindex="-1" autocomplete="off"></div>
<label class="check"><input type="checkbox" name="text_consent" value="yes"> <span>It is OK to text me about my inquiry.</span></label>
<noscript><p>Please enable JavaScript to send a message, or call <a href="tel:{TEL}">{PHONE}</a>.</p></noscript>
<div><button class="btn" type="submit">Send message</button></div></form></div>
<div><h2>Our location</h2><address><p><strong>{NAME}</strong><br>{STREET}<br>{CITY}, {STATE} {ZIP}</p>
<p><a href="tel:{TEL}"><strong>{PHONE}</strong></a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></address>
<p><strong>Hours:</strong> Monday&ndash;Friday, 10 am&ndash;5 pm. Not sure what you have? Bring it in or describe it in a message and we will point you in the right direction.</p>
<div class="btn-row"><a class="btn" href="tel:{TEL}">Call today</a><a class="btn dark" href="{MAPS}" rel="noopener">Open in Google Maps</a></div>
<p><a href="{X_URL}" rel="noopener">X</a> &middot; <a href="{FB_URL}" rel="noopener">Facebook</a> &middot; <a href="{IG_URL}" rel="noopener">Instagram</a></p></div></div></section>'''
    return layout("/contact/", "Contact Empire Gold and Silver | Fort Oglethorpe, GA",
        f"Contact Empire Gold and Silver at {STREET}, Fort Oglethorpe, GA, or call {PHONE}. Get a quote on gold, silver, coins and diamonds.",
        body, kind="ContactPage", crumbs=crumbs, extra_head=head)

def svc_page(path, crumb, h1, title, desc, lede, answer, main_html, faq, rel_keys, svc_name):
    crumbs = [("Home", "/"), (crumb, path)]
    body = page_hero(h1, lede, crumbs) + f'''
<section class="section"><div class="wrap"><div class="split"><div class="prose">
<div class="answer"><p>{answer}</p></div>
{main_html}
</div><aside><div class="card"><h3>Get a current quote</h3><p>Prices move with the market, so the best way to know what your items are worth today is to ask.</p>
<p><a class="btn" href="tel:{TEL}">Call {PHONE}</a></p><address><p><strong>{STREET}</strong><br>{CITY}, {STATE} {ZIP}</p></address><p><a href="/contact/">Send a message</a> &middot; <a href="{MAPS}" rel="noopener">Directions</a></p></div>
<div class="card"><h3>Related</h3>{rel(*rel_keys)}</div></aside></div></div></section>
{reviews_section()}
<section class="section cream"><div class="wrap"><div class="section-head"><h2>Questions about {esc(crumb.lower())}</h2></div>{faq_html([("", faq)])}</div></section>
{cta_band()}'''
    return layout(path, title, desc, body, crumbs=crumbs, faqs=[("", faq)], nodes=[service_node(path, svc_name, desc)])

HOWPRICE = '''<h2>How we price it</h2><p>{how}</p><div class="callout"><strong>Tip:</strong> prices change every day with the market. Check the current spot price at <a href="https://www.kitco.com/" rel="noopener">Kitco</a>, use our <a href="/guides/precious-metal-melt-value-calculator/">melt value calculator</a>, then call us for a quote you can compare.</div>'''

def page_sell_gold():
    main = '''<h2>What gold we buy</h2><ul class="checks"><li>Gold jewelry: rings, chains, bracelets, earrings, pendants and charms</li><li>Broken, bent, mismatched or unwanted pieces (see <a href="/scrap-gold/">scrap gold</a>)</li><li>Gold coins and bullion bars</li><li>Estate and inherited gold</li><li>Gold in 10K, 14K, 18K, 22K and 24K</li></ul>''' + HOWPRICE.format(how="Gold is valued by weight, purity and the current gold spot price. A 14K piece is about 58% gold, an 18K piece 75%, and a 24K piece essentially pure, so the same weight is worth different amounts. Gold coins and designer or antique pieces can be worth more than their melt value, so we look at what the item is, not just what it weighs. See our <a href=\"/guides/gold-karat-purity-chart/\">karat chart</a>.") + '''<h2>What to bring</h2><ul><li>Your gold items, as they are. Do not clean or repair them first.</li><li>Original boxes, receipts or appraisals if you have them</li><li>A valid government-issued photo ID</li></ul><p>Not sure it is real gold? Read <a href="/guides/how-to-tell-if-gold-is-real/">how to tell if gold is real</a> or just bring it in.</p>'''
    faq = [FAQ_SELL[0], FAQ_METALS[3], FAQ_METALS[4], ("How much is my gold worth?", "It depends on the weight, the karat and the day's gold price. Use our <a href=\"/guides/precious-metal-melt-value-calculator/\">melt value calculator</a> for an estimate, then call for a quote.")]
    return svc_page("/sell-gold/", "Sell Gold", "Sell Gold in Chattanooga & Fort Oglethorpe", "Sell Gold Chattanooga & Fort Oglethorpe | Empire Gold and Silver",
        "Sell gold jewelry, coins, bars and scrap gold to Empire Gold and Silver in Fort Oglethorpe, GA. Chattanooga's best pricing on gold. Call for a quote.",
        "Gold buyers serving Chattanooga and North Georgia, with over 20 years in precious metals.",
        f"<strong>Empire Gold and Silver buys gold jewelry, coins, bars and scrap gold at {STREET} in {CITY}, Georgia, serving Chattanooga.</strong> Offers are based on weight, purity and the current gold price. {CALLUS}.",
        main, faq, ["scrap", "karat", "sellg", "calc", "bull"], "Gold buying")

def page_sell_silver():
    main = '''<h2>What silver we buy</h2><ul class="checks"><li>Silver coins, including 90% silver dimes, quarters and half dollars</li><li>Morgan and Peace silver dollars</li><li>Silver bullion: rounds, bars and American Silver Eagles</li><li>Sterling silver and other silver items (call us to ask)</li></ul>''' + HOWPRICE.format(how="Silver is valued by the amount of pure silver in the item and the current silver spot price. Older U.S. dimes, quarters and half dollars dated 1964 and earlier are 90% silver, while many Kennedy halves from 1965 to 1970 are 40% silver. Coins that are scarce or in high grade can be worth more than their silver content. See our <a href=\"/guides/silver-coin-melt-values/\">silver coin melt value guide</a>.") + '''<h2>Collector silver</h2><p>Many silver coins are worth more to collectors than to a refinery. Before you sell a Morgan or Peace dollar, or a sealed roll of old coins, let a numismatist look at it. See <a href="/rare-coins/">rare coins</a>.</p>'''
    faq = [("How can I tell if a coin is 90% silver?", "U.S. dimes, quarters and half dollars dated 1964 or earlier are 90% silver. Look at the edge: a solid silver stripe with no copper-colored layer is a good sign. Dates from 1965 on are clad, with the exception of 40% silver Kennedy halves from 1965 to 1970."), FAQ_METALS[0], FAQ_COINS[0], FAQ_COINS[3]]
    return svc_page("/sell-silver/", "Sell Silver", "Sell Silver Coins & Bullion Near Chattanooga", "Sell Silver Coins & Bullion | Empire Gold and Silver, GA",
        "Sell silver coins, Morgan and Peace dollars, bullion and more to Empire Gold and Silver in Fort Oglethorpe, GA. Compare our price. Call for a quote.",
        "Silver buyers near Chattanooga, with numismatists on hand for collector coins.",
        f"<strong>Empire Gold and Silver buys silver coins, bullion and collector silver at {STREET} in {CITY}, Georgia.</strong> Silver is priced by pure silver content and the current silver price, with a premium for coins collectors want. {CALLUS}.",
        main, faq, ["junk", "coins", "calc", "grade", "bull"], "Silver buying")

def page_sell_platinum():
    main = '''<h2>What platinum we buy</h2><ul class="checks"><li>Platinum jewelry, including wedding bands and engagement rings</li><li>Platinum bullion and coins such as the American Platinum Eagle</li><li>Estate and inherited platinum</li></ul>''' + HOWPRICE.format(how="Platinum is valued by weight, purity and the current platinum spot price. Platinum jewelry is commonly marked 950 or PLAT (95% platinum) or 900. Platinum is denser than gold, so a platinum piece of the same size is heavier. Stones are looked at separately, so a ring with a diamond may be valued in two parts.") + '''<h2>Check the marks</h2><p>Look inside the band for stamps such as <strong>PLAT</strong>, <strong>PT950</strong>, <strong>950</strong> or <strong>900</strong>. Pieces with no stamp can be tested by a dealer. Platinum can look like white gold or silver, so it is worth having an expert confirm what you have.</p>'''
    faq = [("How can I tell platinum from white gold?", "Check the stamps. Platinum is marked PLAT, PT or 950, while white gold is marked with a karat such as 14K or 18K. Platinum also feels noticeably heavier. A dealer can confirm with a test."), FAQ_METALS[0], FAQ_METALS[1]]
    return svc_page("/sell-platinum/", "Sell Platinum", "Sell Platinum Jewelry & Bullion in Fort Oglethorpe", "Sell Platinum Jewelry & Bullion | Empire Gold and Silver",
        "Sell platinum jewelry, bullion and coins to Empire Gold and Silver in Fort Oglethorpe, GA, serving Chattanooga. Call for a current platinum quote.",
        "Platinum buyers serving Chattanooga and North Georgia.",
        f"<strong>Empire Gold and Silver buys platinum jewelry, bullion and coins at {STREET} in {CITY}, Georgia.</strong> Platinum is priced by weight, purity and the current platinum price. {CALLUS}.",
        main, faq, ["gold", "dia", "calc", "prices"], "Platinum buying")

def page_sell_diamonds():
    main = '''<h2>What diamonds we buy</h2><ul class="checks"><li>Loose diamonds, certified or not</li><li>Diamond engagement rings, wedding sets and jewelry</li><li>Estate and inherited diamond jewelry</li></ul><h2>How diamonds are valued</h2><p>A diamond&rsquo;s value depends on the four Cs: <strong>carat weight, color, clarity and cut</strong>. Certificates from a grading laboratory such as GIA help, so bring any paperwork you have. Empire is a RAPNet member, and RAPNet is a network widely used in the wholesale diamond trade. The metal in a setting is valued separately by weight and purity.</p><p>Learn more in <a href="/guides/how-diamonds-are-valued/">how diamonds are valued</a>.</p><h2>What to bring</h2><ul><li>The diamond or jewelry, as it is</li><li>Any grading certificates, appraisals, boxes or receipts</li><li>A valid government-issued photo ID</li></ul><div class="callout"><strong>Good to know:</strong> retail prices and resale prices are different markets, and an insurance appraisal is usually higher than what a buyer pays. Ask for a clear explanation of any quote.</div>'''
    faq = [("Do I need a certificate to sell a diamond?", "No, but a grading certificate from a laboratory such as GIA can help support the grade and make a sale easier. Bring any paperwork you have."), ("Do you buy lab-grown diamonds?", f"Lab-grown diamonds are valued differently from natural diamonds and generally resell for much less. {CALLUS} with a description and we can tell you how we would look at it."), ("Will you buy a diamond ring with the setting?", "Yes. The diamond and the metal are valued separately, so you can sell the whole piece or just the stone."), FAQ_SELL[3]]
    return svc_page("/sell-diamonds/", "Sell Diamonds", "Sell Diamonds & Diamond Jewelry in Fort Oglethorpe", "Sell Diamonds & Diamond Jewelry | Empire Gold and Silver",
        "Sell loose diamonds and diamond jewelry to Empire Gold and Silver, a RAPNet member in Fort Oglethorpe, GA serving Chattanooga. Call for a quote.",
        "Diamond buyers serving Chattanooga and the Southeast, and a RAPNet member.",
        f"<strong>Empire Gold and Silver buys loose diamonds and diamond jewelry at {STREET} in {CITY}, Georgia.</strong> We value stones on carat, color, clarity and cut, and the metal separately by weight and purity. {CALLUS}.",
        main, faq, ["dg", "gold", "plat", "contact"], "Diamond buying")

def page_scrap():
    main = '''<h2>What counts as scrap gold</h2><p>Scrap gold is gold jewelry and other items valued for the metal they contain rather than for style or brand. If it is stamped as karat gold and you no longer wear it, it may be worth more than you think.</p><ul class="checks"><li>Broken chains, clasps and bracelets</li><li>Single earrings and mismatched pairs</li><li>Bent, damaged or out-of-style rings</li><li>Class rings and charms</li><li>Estate and inherited jewelry you do not wear</li></ul><h2>How scrap gold is valued</h2><p>Scrap is valued by <strong>weight x purity x the current gold price</strong>, less the buyer&rsquo;s margin. Stones are not usually counted unless they are diamonds or other valuable gems. Try the <a href="/guides/precious-metal-melt-value-calculator/">melt value calculator</a> to see a rough number before you call.</p><h2>Before you sell</h2><ul><li>Sort by karat if you can (10K, 14K, 18K), since each is worth a different amount per gram</li><li>Do not clean or repair pieces</li><li>Skip gold-filled and plated items marked GF, GP, HGE or RGP, which have little scrap value</li><li>Compare quotes</li></ul>'''
    faq = [FAQ_METALS[5], FAQ_METALS[4], FAQ_METALS[3], ("What is a pennyweight?", "A pennyweight (dwt) is 1/20 of a troy ounce, or about 1.555 grams. Jewelers often weigh gold in pennyweights.")]
    return svc_page("/scrap-gold/", "Scrap Gold", "Scrap Gold Buyers in Chattanooga & Fort Oglethorpe", "Scrap Gold Buyers Near Chattanooga | Empire Gold & Silver",
        "Sell broken jewelry, single earrings and unwanted gold to Empire Gold and Silver in Fort Oglethorpe, GA. Scrap gold valued by weight and purity.",
        "Turn broken and unwanted gold jewelry into cash with a local dealer.",
        f"<strong>Empire Gold and Silver buys scrap gold, including broken jewelry, single earrings and unwanted pieces, at {STREET} in {CITY}, Georgia.</strong> Scrap is priced by weight, karat and the current gold price. {CALLUS}.",
        main, faq, ["gold", "karat", "calc", "real"], "Scrap gold buying")

def page_bullion():
    main = '''<h2>Gold and silver bullion</h2><p>Bullion is metal bought for its precious metal content rather than collectibility. It usually trades close to the spot price plus a premium, and comes as coins, rounds and bars. Inventory changes daily, so call for what is available.</p>
<div class="table-wrap"><table><thead><tr><th>Product</th><th>Metal</th><th>Notes</th></tr></thead><tbody>
<tr><td>American Gold Eagle</td><td>Gold</td><td>1 oz coin contains one troy ounce of gold (22K); also in 1/2, 1/4 and 1/10 oz</td></tr>
<tr><td>American Gold Buffalo</td><td>Gold</td><td>1 oz of 24K (.9999) gold</td></tr>
<tr><td>Canadian Gold Maple Leaf</td><td>Gold</td><td>1 oz, .9999 fine</td></tr>
<tr><td>South African Krugerrand</td><td>Gold</td><td>1 oz of gold, 22K</td></tr>
<tr><td>American Silver Eagle</td><td>Silver</td><td>1 oz, .999 fine</td></tr>
<tr><td>Silver rounds and bars</td><td>Silver</td><td>Typically .999 fine, in a range of sizes</td></tr>
<tr><td>90% &ldquo;junk&rdquo; silver</td><td>Silver</td><td>Pre-1965 U.S. dimes, quarters and half dollars, sold by face value or weight</td></tr>
<tr><td>American Platinum Eagle</td><td>Platinum</td><td>1 oz, .9995 fine</td></tr></tbody></table></div>
<h2>What is the premium?</h2><p>The premium is the amount above the spot price that covers minting, distribution and dealer costs. Smaller coins carry a higher premium per ounce than larger ones, and premiums change with demand. Ask for the total price, not just the spot price, and compare.</p>
<h2>Bullion or collector coins?</h2><p>Bullion tracks the metal price. Collector coins, such as old gold coins and graded silver dollars, are priced by rarity and condition, and can be worth more than their metal. Not sure which suits you? Ask our numismatists at the retail location. See <a href="/rare-coins/">rare coins</a>.</p>'''
    faq = [("Do you sell bullion to the public?", "Yes. Empire now offers buying and selling to the general public. Call for what is in stock and today&rsquo;s price."), ("What is a premium over spot?", "It is the amount a dealer charges above the metal&rsquo;s spot price to cover minting, distribution and costs. It varies by product and market conditions."), FAQ_METALS[1], FAQ_COINS[3]]
    return svc_page("/buy-gold-and-silver/", "Buy Gold & Silver", "Buy Gold & Silver Bullion in Fort Oglethorpe", "Buy Gold & Silver Bullion | Empire Gold and Silver, GA",
        "Buy gold and silver coins, rounds and bars from Empire Gold and Silver in Fort Oglethorpe, GA, near Chattanooga. Compare our pricing. Call for stock.",
        "Gold and silver bullion from a local dealer, with experienced help.",
        f"<strong>Empire Gold and Silver sells gold, silver and platinum bullion at {STREET} in {CITY}, Georgia.</strong> Bullion is priced at the spot price plus a premium, and our stock changes often. {CALLUS} for today&rsquo;s price.",
        main, faq, ["gold", "silver", "plat", "prices", "coins"], "Bullion sales")

def page_rare_coins():
    main = f'''<h2>Your trusted source for rare coins</h2><ul class="checks"><li><strong>Modern commemoratives:</strong> U.S. commemorative coins issued since 1982, in silver and gold</li><li><strong>Ancient coins:</strong> Greek, Roman and other coins that are centuries or millennia old</li><li><strong>Morgan and Peace silver dollars:</strong> the classic American silver dollars, minted 1878 to 1904 and 1921 (Morgan) and 1921 to 1935 (Peace)</li><li><strong>NGC and PCGS graded coins:</strong> certified coins in protective holders</li><li><strong>Currency:</strong> including Confederate currency (see <a href="/currency/">currency</a>)</li></ul>
<p>Coin collectors can get help at our {CITY}, GA retail location, where numismatists are available. Empire started as a mostly wholesale, dealer-to-dealer business and now buys and sells to the general public.</p>
<h2>What makes a coin valuable?</h2><ul><li><strong>Rarity:</strong> how many were minted and how many survive</li><li><strong>Condition (grade):</strong> a coin with little wear is worth far more than a worn one</li><li><strong>Demand:</strong> popular series and key dates attract more buyers</li><li><strong>Metal content:</strong> gold, silver and platinum coins have a floor value from their metal</li><li><strong>Eye appeal and originality:</strong> natural toning and original surfaces matter, and cleaning hurts value</li></ul>
<h2>Selling your coin collection</h2><p>Bring in the whole collection, even if it looks small. Keep coins in their holders or albums, do not clean them, and handle them by the edges. We will tell you what each piece is, what it is worth and why. If graded coins came with certificates or slabs, bring those too.</p>
<h2>Starting a collection</h2><p>A good beginner path is to pick a series you enjoy, such as Morgan dollars or Lincoln cents, buy the best grade you can afford, and consider third-party graded coins when you are paying for condition. Our numismatists are glad to help you get started.</p>{rel("grade","cur","silver","bull","contact")}'''
    faq = [FAQ_COINS[0], FAQ_COINS[1], FAQ_COINS[3], FAQ_COINS[4], ("How can I find out what my old coins are worth?", f"Bring them to Empire&rsquo;s {CITY}, GA retail location, where our numismatists can identify and value them, or {CALLUS} to describe what you have.")]
    return svc_page("/rare-coins/", "Rare Coins", "Rare Coins & Collectibles in Fort Oglethorpe, GA", "Rare Coins: Morgan & Peace Dollars, Graded Coins | Empire",
        "Buy and sell rare coins in Fort Oglethorpe, GA near Chattanooga: Morgan and Peace dollars, commemoratives, ancient coins and NGC and PCGS graded coins.",
        "Numismatists on hand at our Fort Oglethorpe retail location.",
        f"<strong>Empire Gold and Silver buys and sells rare coins, including Morgan and Peace silver dollars, modern commemoratives, ancient coins and NGC and PCGS graded coins, in {CITY}, Georgia.</strong> Numismatists are available at our retail location.",
        main, faq, ["grade", "cur", "silver", "bull"], "Rare coin buying and selling")

def page_grading():
    main = '''<h2>What coin grading is</h2><p>A third-party grading service authenticates a coin, assigns a numerical grade and seals it in a tamper-evident holder, often called a slab. The two leading services are <strong>NGC</strong> (Numismatic Guaranty Company) and <strong>PCGS</strong> (Professional Coin Grading Service). Empire buys and sells NGC- and PCGS-graded coins.</p>
<h2>The Sheldon scale</h2><p>Coins are graded from 1 to 70, where 70 is a perfect coin and lower numbers show more wear. The grade is paired with an abbreviation:</p>
<div class="table-wrap"><table><thead><tr><th>Range</th><th>Abbreviation</th><th>Meaning</th></tr></thead><tbody>
<tr><td>1 to 3</td><td>PO, FR, AG</td><td>Poor, Fair, About Good: heavily worn but identifiable</td></tr>
<tr><td>4 to 12</td><td>G, VG</td><td>Good, Very Good: well worn with main design visible</td></tr>
<tr><td>12 to 15</td><td>F</td><td>Fine: moderate wear, most detail clear</td></tr>
<tr><td>20 to 35</td><td>VF</td><td>Very Fine: light to moderate wear</td></tr>
<tr><td>40 to 45</td><td>XF / EF</td><td>Extremely Fine: light wear on the high points</td></tr>
<tr><td>50 to 58</td><td>AU</td><td>About Uncirculated: only a trace of wear</td></tr>
<tr><td>60 to 70</td><td>MS</td><td>Mint State: never circulated; 70 is perfect</td></tr></tbody></table></div>
<h2>Is grading worth it?</h2><p>Grading usually makes sense when a coin is scarce or valuable enough that the grade drives the price, such as key-date coins, high-quality silver dollars and gold coins. For common coins in low grades, the fee can exceed the added value. A numismatist can advise you on whether a coin is worth submitting.</p>
<h2>Selling graded and raw coins</h2><p>Graded coins are bought and sold on the strength of the holder and the grade, so keep them in the original slab. For raw (ungraded) coins, bring them in as they are and do not clean them.</p>'''
    faq = [FAQ_COINS[1], ("What does MS65 mean?", "MS stands for Mint State and 65 is the grade, meaning the coin shows no wear from circulation and has strong luster with only minor marks. Higher numbers are rarer and priced higher."), ("Should I take a coin out of its slab?", "No. Cracking a graded coin out of its holder removes the third-party grade and can reduce its value and marketability."), FAQ_COINS[0]]
    return svc_page("/coin-grading/", "Coin Grading", "NGC & PCGS Coin Grading Explained", "NGC & PCGS Graded Coins | Coin Grading Guide | Empire",
        "Learn how NGC and PCGS grade coins on the 1 to 70 Sheldon scale, and buy or sell graded coins at Empire Gold and Silver in Fort Oglethorpe, GA.",
        "What the grades mean and how graded coins are bought and sold.",
        f"<strong>NGC and PCGS grade coins from 1 to 70 on the Sheldon scale and seal them in protective holders; Empire Gold and Silver in {CITY}, GA buys and sells NGC- and PCGS-graded coins.</strong> Higher grades mean less wear and usually higher prices.",
        main, faq, ["coins", "silver", "cur", "contact"], "Graded coin buying and selling")

def page_currency():
    main = f'''<h2>Currency we handle</h2><p>In addition to coins, Empire handles paper money, including Confederate currency. Collectors and heirs often find old notes in family papers, and many are worth more than their face value.</p>
<ul class="checks"><li><strong>Confederate currency:</strong> notes issued by the Confederate States during the Civil War</li><li><strong>Large-size U.S. notes:</strong> the bigger notes printed before 1928</li><li><strong>Silver and gold certificates</strong> and other older U.S. paper money</li><li><strong>Star notes:</strong> replacement notes marked with a star</li><li><strong>Fractional currency and obsolete bank notes</strong> from the 1800s</li></ul>
<h2>About Confederate currency</h2><p>The Confederate government and several Southern states issued paper money from 1861 to 1865 to help fund the Civil War. Many different designs were printed, and many notes survive today, so value depends on the type, the condition and whether the note is genuine. Fort Oglethorpe sits beside the Chickamauga battlefield, so this history is part of the local landscape for many collectors.</p>
<h2>What affects the value of old paper money</h2><ul><li><strong>Type and series:</strong> some designs are much scarcer than others</li><li><strong>Condition:</strong> folds, tears, stains and pinholes lower the price; crisp, uncirculated notes bring the most</li><li><strong>Signatures, serial numbers and seals:</strong> varieties can be worth far more</li><li><strong>Authenticity:</strong> reproductions of historic notes are common, so an expert should look</li></ul>
<h2>How to handle old notes</h2><p>Keep them flat, dry and out of sunlight, ideally in a plastic holder made for paper money. Do not fold, tape, press or try to clean them. Bring them in and our numismatists can tell you what you have. See also <a href="/rare-coins/">rare coins</a>.</p>'''
    faq = [FAQ_COINS[2], ("Is old paper money worth more than face value?", "Often, yes. Older U.S. notes and Confederate notes are collectibles. Value depends on the type, condition and rarity."), ("How should I store old paper money?", "Keep notes flat in an inert, archival-quality sleeve, away from moisture and sunlight. Never tape, press or clean them.")]
    return svc_page("/currency/", "Currency", "Old Paper Money & Confederate Currency", "Confederate & Old Paper Currency Buyers | Empire Gold & Silver",
        "Sell Confederate currency, large-size notes, silver certificates and other old paper money to Empire Gold and Silver in Fort Oglethorpe, GA.",
        "Confederate and other collectible currency, valued by specialists.",
        f"<strong>Empire Gold and Silver handles collectible currency, including Confederate currency, in {CITY}, Georgia.</strong> Value depends on the type of note, its condition and its authenticity. {CALLUS}.",
        main, faq, ["coins", "grade", "contact", "area"], "Currency buying and selling")

def page_prices():
    crumbs = [("Home", "/"), ("Gold Prices", "/gold-info/")]
    body = page_hero("Gold Prices & Spot Price Guide", "Where to see live gold, silver and platinum prices, and how they turn into what you are paid.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="split"><div class="prose">
<div class="answer"><p><strong>The spot price is the current market price of one troy ounce of a metal, and it changes throughout the trading day.</strong> You can see live gold, silver and platinum prices and charts at <a href="https://www.kitco.com/" rel="noopener">Kitco</a>. {CALLUS} for Empire&rsquo;s current quote on your items.</p></div>
<h2>Live prices</h2><p>Empire has long pointed customers to Kitco for the most recent quotes and the gold price chart. Open <a href="https://www.kitco.com/" rel="noopener">kitco.com</a> in a new tab to see the current spot prices.</p>
<h2>From spot price to what you are paid</h2><ol><li><strong>Find the spot price</strong> for the metal, per troy ounce.</li><li><strong>Convert your weight</strong> to troy ounces (1 troy ounce is about 31.1035 grams; 1 pennyweight is 1/20 troy ounce).</li><li><strong>Multiply by purity,</strong> such as 0.585 for 14K gold or 0.925 for sterling silver.</li><li><strong>That is the melt value.</strong> A buyer then offers a percentage of it, or more if the item is collectible.</li></ol>
<p>Skip the math with the <a href="/guides/precious-metal-melt-value-calculator/">melt value calculator</a>.</p>
<h2>What moves precious metal prices?</h2><ul><li><strong>Interest rates:</strong> higher rates can reduce demand for metals that pay no interest</li><li><strong>The U.S. dollar:</strong> metals are priced in dollars, so the dollar&rsquo;s strength matters</li><li><strong>Inflation expectations</strong> and economic uncertainty</li><li><strong>Central bank buying</strong> and investment demand</li><li><strong>Jewelry and industrial demand,</strong> especially for silver and platinum</li></ul>
<h2>Timing a sale</h2><p>No one can reliably predict the market. If you need cash, selling at a fair price today is reasonable. If you are flexible, watching the spot price for a while can help you decide. Either way, ask for a quote and compare.</p>{rel("calc","gold","silver","plat","sellg")}
</div><aside><div class="card"><h3>Get a quote</h3><p>Prices change daily. Call for what your items are worth today.</p><p><a class="btn" href="tel:{TEL}">Call {PHONE}</a></p></div>
<div class="card"><h3>Units cheat sheet</h3><ul><li>1 troy ounce = 31.1035 g</li><li>1 pennyweight (dwt) = 1.5552 g</li><li>1 avoirdupois oz = 28.3495 g</li><li>24 karat = 99.9% gold</li></ul></div></aside></div></div></section>
<section class="section cream"><div class="wrap"><div class="section-head"><h2>Spot price questions</h2></div>{faq_html([("", FAQ_METALS[:3])])}</div></section>
{cta_band()}'''
    return layout("/gold-info/", "Gold Prices & Spot Price Guide | Empire Gold and Silver",
        "See where to find live gold, silver and platinum spot prices, and how spot price, weight and purity add up to what you are paid. Fort Oglethorpe, GA.",
        body, crumbs=crumbs, faqs=[("", FAQ_METALS[:3])])

def page_area():
    crumbs = [("Home", "/"), ("Service Area", "/service-area/")]
    cities = [("Chattanooga, TN", "Our Fort Oglethorpe store is just south of Chattanooga, across the Georgia line."), ("Fort Oglethorpe, GA", "Home of Empire Gold and Silver at 1132 Battlefield Parkway."), ("Ringgold, GA", "Catoosa County neighbors, a short drive from our store."), ("Rossville, GA", "Right at the state line, close to Chattanooga and Fort Oglethorpe."), ("Chickamauga &amp; LaFayette, GA", "Walker County customers, west of Fort Oglethorpe."), ("Dalton, GA", "Whitfield County, south on I-75."), ("East Ridge, Red Bank &amp; Hixson, TN", "Chattanooga-area communities."), ("Cleveland &amp; Ooltewah, TN", "East of Chattanooga.")]
    cards = "".join(f'<div class="card"><h3>{n}</h3><p>{d}</p></div>' for n, d in cities)
    body = page_hero("Gold & Coin Buyers Serving Chattanooga and the Southeast", f"Empire Gold and Silver is located in {CITY}, GA, a short drive from downtown Chattanooga.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="answer"><p><strong>Empire Gold and Silver at {STREET}, {CITY}, GA serves Chattanooga, North Georgia and the Southeast.</strong> We are just south of Chattanooga, Tennessee, across the Georgia state line.</p></div>
<div class="grid g4">{cards}</div>
<div class="split" style="margin-top:2em"><div class="prose"><h2>Why customers drive to Fort Oglethorpe</h2><p>The largest buyer and seller of gold, silver, platinum and diamonds in the Chattanooga area and the Southeast has over 20 years in precious metals and collectibles. We encourage you to compare prices, and we are glad to talk through what you have.</p>{rel("gold","silver","coins","contact")}</div>
<div class="card"><h3>Find us</h3><address><p><strong>{NAME}</strong><br>{STREET}<br>{CITY}, {STATE} {ZIP}</p><p><a href="tel:{TEL}">{PHONE}</a></p></address><p><strong>Hours:</strong> Monday&ndash;Friday, 10 am&ndash;5 pm.</p><p><a class="btn" href="{MAPS}" rel="noopener">Get directions</a></p></div></div></div></section>
<section class="section cream"><div class="wrap"><div class="section-head"><h2>Visiting questions</h2></div>{faq_html([("", FAQ_LOCAL + [FAQ_SELL[0]])])}</div></section>
{cta_band()}'''.replace(' style="margin-top:2em"', "")
    return layout("/service-area/", "Gold & Coin Buyers Serving Chattanooga & North Georgia", f"Empire Gold and Silver in {CITY}, GA buys gold, silver, platinum, diamonds and coins for customers in Chattanooga, Ringgold, Rossville, Dalton and beyond.",
        body, crumbs=crumbs, faqs=[("", FAQ_LOCAL + [FAQ_SELL[0]])])

def page_faq():
    crumbs = [("Home", "/"), ("FAQ", "/faq/")]
    body = page_hero("Gold, Silver, Coin & Diamond FAQ", "Straight answers about selling gold and silver, spot price, coins, currency and visiting Empire.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="prose">{faq_html(FAQ_ALL)}{rel("gold","silver","coins","calc","contact")}</div></div></section>{cta_band()}'''
    return layout("/faq/", "Gold, Silver & Coin FAQ | Empire Gold and Silver",
        "Answers to common questions about selling gold, silver, platinum, diamonds, coins and currency, spot prices and visiting Empire in Fort Oglethorpe, GA.",
        body, crumbs=crumbs, faqs=FAQ_ALL)

GUIDES = [
 ("/guides/precious-metal-melt-value-calculator/", "Precious Metal Melt Value Calculator", "Estimate the melt value of gold, silver and platinum by weight, purity and spot price."),
 ("/guides/how-to-sell-gold-for-the-best-price/", "How to Sell Gold for the Best Price", "Eight steps to get a fair deal, whoever you sell to."),
 ("/guides/gold-karat-purity-chart/", "Gold Karat & Purity Chart", "What 10K, 14K, 18K, 22K and 24K mean, and the stamps to look for."),
 ("/guides/silver-coin-melt-values/", "Silver Coin Melt Values", "How much pure silver is in dimes, quarters, halves, dollars and war nickels."),
 ("/guides/how-to-tell-if-gold-is-real/", "How to Tell if Gold Is Real", "Safe at-home checks and when to get a professional test."),
 ("/guides/how-diamonds-are-valued/", "How Diamonds Are Valued", "The four Cs, certificates and what resale really looks like."),
]

def guide_page(path, h1, title, desc, lede, answer, main, faq, rel_keys, aside=""):
    crumbs = [("Home", "/"), ("Guides", "/guides/"), (h1, path)]
    body = page_hero(h1, lede, crumbs) + f'''
<section class="section"><div class="wrap"><div class="split"><div class="prose"><div class="answer"><p>{answer}</p></div>{main}{rel(*rel_keys)}</div>
<aside><div class="card"><h3>Get a quote</h3><p>The best way to know what your items are worth today is to ask.</p><p><a class="btn" href="tel:{TEL}">Call {PHONE}</a></p><address><p>{STREET}<br>{CITY}, {STATE} {ZIP}</p></address></div>{aside}
<div class="card"><h3>More guides</h3><ul>{"".join(f'<li><a href="{p}">{esc(t)}</a></li>' for p, t, _ in GUIDES if p != path)}</ul></div></aside></div></div></section>
<section class="section cream"><div class="wrap"><div class="section-head"><h2>Related questions</h2></div>{faq_html([("", faq)])}</div></section>{cta_band()}'''
    return layout(path, title, desc, body, kind="WebPage", crumbs=crumbs, faqs=[("", faq)], nodes=[article_node(path, h1, desc)])

def page_guides():
    crumbs = [("Home", "/"), ("Guides", "/guides/")]
    cards = "".join(f'<a class="card" href="{p}"><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="more">Read &rarr;</span></a>' for p, t, d in GUIDES)
    body = page_hero("Gold, Silver & Coin Guides", "Free, plain-English guides from the Empire Gold and Silver team.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="grid g3">{cards}</div></div></section>{cta_band()}'''
    return layout("/guides/", "Gold, Silver, Coin & Diamond Guides | Empire Gold & Silver",
        "Free guides to selling gold, karat purity, silver coin values, spotting real gold and diamond value, plus a melt value calculator. From Empire Gold and Silver.",
        body, kind="CollectionPage", crumbs=crumbs)

def g_calc():
    main = f'''<form id="melt-calc" class="calc" aria-label="Melt value calculator">
<div class="two"><div><label for="metal">Metal</label><select id="metal" name="metal"><option value="gold">Gold</option><option value="silver">Silver</option><option value="platinum">Platinum</option></select></div>
<div><label for="purity">Purity</label><select id="purity" name="purity"></select></div></div>
<div class="two"><div><label for="weight">Weight</label><input id="weight" name="weight" type="number" min="0" step="any" inputmode="decimal" placeholder="e.g. 12.5"></div>
<div><label for="unit">Unit</label><select id="unit" name="unit"><option value="g">Grams</option><option value="dwt">Pennyweight (dwt)</option><option value="ozt">Troy ounces</option></select></div></div>
<div class="two"><div><label for="spot">Spot price per troy ounce ($)</label><input id="spot" name="spot" type="number" min="0" step="any" inputmode="decimal" placeholder="From kitco.com"></div>
<div><label for="payout">Optional: offer as % of melt</label><input id="payout" name="payout" type="number" min="0" max="100" step="any" inputmode="decimal" placeholder="e.g. 80"></div></div>
<div class="result" aria-live="polite"><small>Estimated melt value</small><strong id="melt-out">$0.00</strong><small id="melt-sub">Enter today&rsquo;s spot price and your weight.</small></div>
<noscript><p>This calculator needs JavaScript. Or just call <a href="tel:{TEL}">{PHONE}</a>.</p></noscript></form>
<h2>How the calculator works</h2><p>It converts your weight to troy ounces, multiplies by the purity of the metal, then multiplies by the spot price you enter. Get today&rsquo;s spot price from <a href="https://www.kitco.com/" rel="noopener">Kitco</a>.</p>
<pre class="callout">Melt value = weight in troy oz x purity x spot price</pre>
<h2>What the number means</h2><p>Melt value is what the metal alone is worth at the spot price. It is a starting point, not a quote. Buyers pay a percentage of melt to cover refining and business costs, while collectible items can be worth more than melt. Gemstones are not included. For a real offer, call or visit Empire.</p>
<h2>Units</h2><ul><li>1 troy ounce = 31.1035 grams</li><li>1 pennyweight (dwt) = 1.5552 grams = 1/20 troy ounce</li><li>14K is shown as .585 (the usual hallmark), though 14/24 is .583</li></ul>'''
    faq = [FAQ_METALS[0], FAQ_METALS[1], FAQ_METALS[2], ("How accurate is this calculator?", "It is accurate math on the numbers you enter, but the weight must be the weight of the metal only (no stones), and the spot price changes constantly. It is an estimate, not an offer.")]
    return guide_page("/guides/precious-metal-melt-value-calculator/", "Precious Metal Melt Value Calculator", "Gold, Silver & Platinum Melt Value Calculator | Empire", "Free calculator for the melt value of gold, silver and platinum jewelry, coins and scrap. Enter weight, purity and spot price. From Empire Gold and Silver.",
        "Estimate what the metal in your items is worth.", "<strong>Melt value equals weight in troy ounces times purity times the spot price.</strong> Enter your numbers below for an instant estimate.", main, faq, ["prices", "karat", "gold", "silver"])

def g_sell_best():
    main = '''<h2>1. Know what you have</h2><p>Sort items into gold, silver, platinum and unknowns. Check stamps (10K, 14K, 18K, 925, PLAT) with a magnifier. Our <a href="/guides/gold-karat-purity-chart/">karat chart</a> explains them.</p>
<h2>2. Check the spot price</h2><p>Look up today&rsquo;s price for gold, silver and platinum at <a href="https://www.kitco.com/" rel="noopener">Kitco</a>, so you know the starting point.</p>
<h2>3. Estimate the melt value</h2><p>Use the <a href="/guides/precious-metal-melt-value-calculator/">melt value calculator</a> to get a ballpark. Remember that no buyer pays 100% of melt, since they have costs.</p>
<h2>4. Separate collectibles from scrap</h2><p>Old coins, designer jewelry, antique pieces and certified diamonds may be worth more than their metal. Have a specialist look at them before they are treated as scrap. See <a href="/rare-coins/">rare coins</a>.</p>
<h2>5. Do not clean or repair</h2><p>Polishing coins can ruin their collector value, and repairing jewelry can add costs you will not get back.</p>
<h2>6. Compare more than one offer</h2><p>Empire encourages you to shop around. Ask each buyer how the number was calculated, and compare like for like.</p>
<h2>7. Ask the right questions</h2><ul><li>What price are you using for spot?</li><li>What percentage of melt is the offer, or how is it calculated?</li><li>Can you break down the offer by item?</li><li>Are there any fees?</li></ul>
<h2>8. Be careful who you sell to</h2><p>Prefer an established local dealer with a storefront. Be wary of unsolicited offers, pressure to decide right now, and anyone who will not explain the math. Keep a receipt.</p>'''
    faq = [FAQ_SELL[4], FAQ_SELL[5], FAQ_SELL[3], FAQ_COINS[0]]
    return guide_page("/guides/how-to-sell-gold-for-the-best-price/", "How to Sell Gold for the Best Price", "How to Sell Gold for the Best Price: 8 Steps | Empire", "Eight practical steps to sell gold jewelry, coins and scrap for a fair price, from knowing your karat to comparing offers. From Empire Gold and Silver.",
        "Eight steps that protect you, whoever you sell to.", "<strong>To get the best price for gold, know what you have, check the spot price, separate collectibles from scrap, do not clean items, and compare offers.</strong> Ask each buyer how the price is calculated.", main, faq, ["gold", "scrap", "calc", "karat"])

def g_karat():
    main = '''<h2>Gold purity chart</h2><div class="table-wrap"><table><thead><tr><th>Karat</th><th>Pure gold</th><th>Common stamps</th><th>Notes</th></tr></thead><tbody>
<tr><td>24K</td><td>99.9%</td><td>24K, 999, 9999</td><td>Pure gold; soft; used for bullion and some jewelry</td></tr>
<tr><td>22K</td><td>91.7%</td><td>22K, 916, 917</td><td>Common in bullion coins like the Gold Eagle and in jewelry from some regions</td></tr>
<tr><td>18K</td><td>75.0%</td><td>18K, 750</td><td>Fine jewelry; rich color</td></tr>
<tr><td>14K</td><td>58.5%</td><td>14K, 585</td><td>Most common in U.S. jewelry; durable</td></tr>
<tr><td>10K</td><td>41.7%</td><td>10K, 417</td><td>The minimum that can be called gold in the U.S.; very durable</td></tr></tbody></table></div>
<h2>How karat works</h2><p>Karat measures purity in 24ths. 24K is 24 parts gold out of 24, so 18K is 18/24 = 75% gold, and 14K is 14/24, about 58.3% (stamped 585). The rest is alloy metals such as copper, silver or zinc, which add strength and change color.</p>
<h2>Stamps that mean &ldquo;not solid gold&rdquo;</h2><ul><li><strong>GF, GEP, HGE, RGP, GP, EP:</strong> gold-filled, gold-plated or electroplated, with a thin gold layer over base metal</li><li><strong>Vermeil:</strong> gold over sterling silver</li></ul><p>These generally have little scrap value.</p>
<h2>Silver and platinum marks</h2><ul><li><strong>925 or STERLING:</strong> sterling silver (92.5% silver)</li><li><strong>900:</strong> coin silver (90%), or 900 platinum depending on context</li><li><strong>950, PLAT, PT950:</strong> platinum</li></ul>
<h2>Why weight alone is not enough</h2><p>Two pieces of the same weight are worth different amounts if one is 10K and the other 18K. That is why purity is part of every quote.</p>'''
    faq = [FAQ_METALS[3], FAQ_METALS[4], ("What is 14K gold worth per gram?", "It depends on the gold price that day. A gram of 14K gold contains about 0.585 grams of pure gold, so multiply that by the price per gram of gold. The <a href=\"/guides/precious-metal-melt-value-calculator/\">calculator</a> does the work for you."), ("Is 10K gold real gold?", "Yes. 10K gold is 41.7% gold and is real gold, just less pure and more durable than higher karats.")]
    return guide_page("/guides/gold-karat-purity-chart/", "Gold Karat & Purity Chart", "Gold Karat & Purity Chart: 10K, 14K, 18K, 24K | Empire", "Gold purity chart for 10K, 14K, 18K, 22K and 24K gold with stamps, percentages and how to spot gold-plated pieces. From Empire Gold and Silver.",
        "What the numbers and stamps on your jewelry mean.", "<strong>Karat measures gold purity in 24ths: 24K is 99.9% gold, 22K is 91.7%, 18K is 75%, 14K is 58.5% and 10K is 41.7%.</strong> Look for the stamp inside the band or on the clasp.", main, faq, ["gold", "scrap", "real", "calc"])

def g_silver():
    main = '''<h2>Silver content of U.S. coins</h2><p>Actual silver weight (ASW) is the amount of pure silver in each coin, in troy ounces.</p>
<div class="table-wrap"><table><thead><tr><th>Coin</th><th>Years</th><th>Silver purity</th><th>Pure silver (troy oz)</th></tr></thead><tbody>
<tr><td>Dime (Barber, Mercury, Roosevelt)</td><td>1964 and earlier</td><td>90%</td><td>0.0723</td></tr>
<tr><td>Quarter (Barber, Standing Liberty, Washington)</td><td>1964 and earlier</td><td>90%</td><td>0.1808</td></tr>
<tr><td>Half dollar (Barber, Walking Liberty, Franklin, Kennedy)</td><td>1964 and earlier</td><td>90%</td><td>0.3617</td></tr>
<tr><td>Kennedy half dollar</td><td>1965 to 1970</td><td>40%</td><td>0.1479</td></tr>
<tr><td>Eisenhower dollar (S mint collector issues)</td><td>1971 to 1976</td><td>40%</td><td>0.3161</td></tr>
<tr><td>Morgan and Peace dollar</td><td>1878 to 1935</td><td>90%</td><td>0.7734</td></tr>
<tr><td>Jefferson &ldquo;war&rdquo; nickel</td><td>1942 to 1945</td><td>35%</td><td>0.0563</td></tr>
<tr><td>American Silver Eagle</td><td>1986 to present</td><td>99.9%</td><td>1.0000</td></tr></tbody></table></div>
<h2>How to calculate melt value</h2><p>Multiply the pure silver content by the current silver spot price. For example, a 90% silver quarter contains 0.1808 troy ounces, so its melt value is 0.1808 times the spot price. Use the <a href="/guides/precious-metal-melt-value-calculator/">melt value calculator</a> for larger lots.</p>
<h2>Melt value is the floor, not the ceiling</h2><p>Scarce dates, mint marks and high grades can be worth much more than melt. Before melting or selling by weight, let a numismatist check your coins for valuable dates. See <a href="/rare-coins/">rare coins</a>.</p>
<h2>How to spot 90% silver</h2><p>Dates before 1965 are 90% silver for dimes, quarters and half dollars. The edge of a silver coin shows a solid silver color, while clad coins from 1965 on show a copper stripe.</p>'''
    faq = [("How do I know if a quarter is silver?", "Quarters dated 1964 or earlier are 90% silver. Check the edge: a solid silver color means silver, a copper-colored stripe means clad."), FAQ_COINS[3], FAQ_METALS[0], FAQ_COINS[0]]
    return guide_page("/guides/silver-coin-melt-values/", "Silver Coin Melt Values", "Silver Coin Melt Values: Dimes, Quarters, Halves | Empire", "Pure silver content of 90% and 40% silver U.S. coins, Morgan and Peace dollars and war nickels, with a simple melt value formula. From Empire Gold and Silver.",
        "How much pure silver is in your old coins.", "<strong>A pre-1965 U.S. dime holds 0.0723 troy oz of pure silver, a quarter 0.1808 oz, a half dollar 0.3617 oz and a Morgan or Peace dollar 0.7734 oz.</strong> Multiply by the silver spot price for melt value.", main, faq, ["silver", "coins", "calc", "grade"])

def g_real():
    main = '''<h2>Checks you can do at home</h2><ol><li><strong>Look for stamps.</strong> 10K, 14K, 18K, 24K, 417, 585, 750 or 999 suggest gold. Check clasps and inside bands with a magnifier. Stamps can be faked, so this is a clue, not proof.</li>
<li><strong>Try a magnet.</strong> Gold is not magnetic, so a strong pull suggests another metal. Many non-gold alloys are not magnetic either, so a pass does not prove it is gold.</li>
<li><strong>Look for wear.</strong> Plating can wear through at edges and high points, showing a different color underneath.</li>
<li><strong>Check for skin discoloration.</strong> Some base metals leave green or black marks on skin, though some real gold alloys can too.</li>
<li><strong>Weigh it.</strong> Gold is dense. A piece that feels light for its size may be plated or hollow.</li></ol>
<div class="callout"><strong>Be careful with acid kits.</strong> Testing acids are corrosive and can damage pieces, so it is best left to a dealer. Do not scratch or file items you hope to sell.</div>
<h2>Professional testing</h2><p>Dealers use electronic testers, acid tests and equipment that measures what the metal is made of without damaging it. Bring the item in and we will tell you what it is.</p>
<h2>What if it is not gold?</h2><p>Gold-filled and plated pieces, brass and costume jewelry have little to no scrap value, though some vintage costume jewelry is collectible. It costs nothing to have it checked.</p>'''
    faq = [FAQ_METALS[4], FAQ_METALS[3], ("Does real gold stick to a magnet?", "No, pure gold is not magnetic. But many fake and real-gold items do not stick either, so a magnet cannot confirm gold."), FAQ_SELL[3]]
    return guide_page("/guides/how-to-tell-if-gold-is-real/", "How to Tell if Gold Is Real", "How to Tell if Gold Is Real: Safe Tests | Empire", "Simple checks to tell real gold from plated or fake pieces, from reading stamps to knowing when to get a professional test. From Empire Gold and Silver.",
        "Simple checks, and when to bring it to a professional.", "<strong>Look for karat stamps, check for wear showing a different metal, and have a dealer test anything you are unsure about.</strong> Magnets and skin tests help but cannot confirm gold.", main, faq, ["gold", "karat", "scrap", "contact"])

def g_diamonds():
    main = '''<h2>The four Cs</h2><ul><li><strong>Carat:</strong> weight. One carat is 200 milligrams. Prices rise sharply at round sizes like 1 and 2 carats.</li><li><strong>Color:</strong> the GIA scale runs from D (colorless) to Z (light yellow or brown). Colorless stones are rarer.</li><li><strong>Clarity:</strong> from Flawless (FL) through Included (I1 to I3), based on internal and surface features.</li><li><strong>Cut:</strong> how well the diamond is proportioned, which controls its sparkle. GIA grades cut for round brilliants from Excellent to Poor.</li></ul>
<h2>Certificates</h2><p>A grading report from a laboratory such as GIA documents the four Cs and makes a stone easier to value. Bring any paperwork with you.</p>
<h2>Natural versus lab-grown</h2><p>Natural and lab-grown diamonds are both real diamonds chemically, but they are priced differently. Lab-grown stones generally resell for much less than natural stones. Make sure you know which one you have.</p>
<h2>Retail, appraisal and resale are different prices</h2><p>The price on a store tag, an insurance appraisal and what a buyer pays for a used stone are three different numbers. Wholesale resale reflects what the trade will pay, and a RAPNet-connected dealer is looking at wholesale pricing. Ask for an explanation of any quote you receive.</p>
<h2>The setting counts too</h2><p>Gold or platinum in the setting is valued by weight and purity, separately from the stone.</p>'''
    faq = [("Do I need a certificate to sell a diamond?", "No, but a lab report can support the grade. Bring what you have."), ("How much is a one-carat diamond worth?", "It depends on color, clarity, cut and whether it is natural or lab-grown, so there is no single number. Bring it in or call for a quote."), ("Do you buy lab-grown diamonds?", f"They are valued differently and generally resell for much less. {CALLUS} to discuss."), FAQ_METALS[5]]
    return guide_page("/guides/how-diamonds-are-valued/", "How Diamonds Are Valued", "How Diamonds Are Valued: The 4 Cs & Resale | Empire", "Understand carat, color, clarity and cut, why certificates matter and why resale prices differ from retail. From Empire Gold and Silver, a RAPNet member.",
        "The four Cs, certificates and what resale really looks like.", "<strong>Diamonds are valued on carat weight, color, clarity and cut, and resale prices are usually lower than retail or insurance appraisals.</strong> A grading certificate helps.", main, faq, ["dia", "plat", "gold", "contact"])

def page_privacy():
    crumbs = [("Home", "/"), ("Privacy", "/privacy/")]
    body = page_hero("Privacy Policy", "How this website handles your information.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="prose">
<p><strong>Last updated {TODAY}.</strong></p>
<h2>What we collect</h2><p>If you use the contact form, we receive the name, e-mail address, phone number and message you submit, and whether you agreed to be texted. We use this only to respond to you.</p>
<h2>Spam protection</h2><p>The contact form uses a hidden field and rate limiting to block automated spam. No third-party spam service is loaded on our pages.</p>
<h2>Hosting and analytics</h2><p>This site is served by Cloudflare. Cloudflare and our hosting may log standard technical data such as IP address and pages requested. We use Google Analytics and Google Tag Manager to understand how visitors use the site, including which pages are viewed, when the phone number is tapped and when the contact form is sent. These tools use cookies and similar technologies and do not tell us who you are.</p>
<h2>What we do not do</h2><p>We do not sell your personal information.</p>
<h2>Contact</h2><p>Questions? Call <a href="tel:{TEL}">{PHONE}</a> or write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></div></section>'''
    return layout("/privacy/", "Privacy Policy | Empire Gold and Silver", "How empiregoldandsilver.com handles contact form information, analytics and technical data, and how to reach us with privacy questions.", body, crumbs=crumbs)

def page_thanks():
    crumbs = [("Home", "/"), ("Thank you", "/thanks/")]
    body = page_hero("Thank you", "Your message was sent. We will be in touch soon.", crumbs) + f'''
<section class="section"><div class="wrap"><div class="prose">
<p>Thanks for contacting {NAME}. We read every message and reply during business hours, Monday&ndash;Friday, 10 am&ndash;5 pm.</p>
<p>Need an answer sooner? Call <a href="tel:{TEL}"><strong>{PHONE}</strong></a>.</p>
<div class="btn-row"><a class="btn" href="/">Back to home</a><a class="btn dark" href="/sell-gold/">Sell gold</a></div>
</div></div></section>'''
    return layout("/thanks/", "Thank You | " + NAME, "Thank you for contacting " + NAME + ".", body, noindex=True, crumbs=crumbs)

def page_404():
    body = f'''{page_hero("Page not found", "That page does not exist, but your gold and silver questions are welcome.", [("Home", "/"), ("Not found", "/404.html")])}
<section class="section"><div class="wrap"><ul class="checks"><li><a href="/">Home</a></li><li><a href="/sell-gold/">Sell gold</a></li><li><a href="/rare-coins/">Rare coins</a></li><li><a href="/contact/">Contact us</a></li></ul></div></section>'''
    return layout("/404.html", "Page Not Found | Empire Gold and Silver", "The page you requested could not be found.", body, noindex=True, crumbs=[("Home", "/")])

PAGES = [("/", page_home, "1.0"), ("/sell-gold/", page_sell_gold, "0.9"), ("/sell-silver/", page_sell_silver, "0.9"), ("/sell-platinum/", page_sell_platinum, "0.8"),
         ("/sell-diamonds/", page_sell_diamonds, "0.8"), ("/scrap-gold/", page_scrap, "0.8"), ("/buy-gold-and-silver/", page_bullion, "0.8"),
         ("/rare-coins/", page_rare_coins, "0.9"), ("/coin-grading/", page_grading, "0.7"), ("/currency/", page_currency, "0.7"),
         ("/gold-info/", page_prices, "0.8"), ("/service-area/", page_area, "0.7"), ("/faq/", page_faq, "0.8"), ("/about/", page_about, "0.7"),
         ("/contact/", page_contact, "0.8"), ("/guides/", page_guides, "0.7"),
         ("/guides/precious-metal-melt-value-calculator/", g_calc, "0.8"), ("/guides/how-to-sell-gold-for-the-best-price/", g_sell_best, "0.7"),
         ("/guides/gold-karat-purity-chart/", g_karat, "0.7"), ("/guides/silver-coin-melt-values/", g_silver, "0.7"),
         ("/guides/how-to-tell-if-gold-is-real/", g_real, "0.7"), ("/guides/how-diamonds-are-valued/", g_diamonds, "0.6"), ("/privacy/", page_privacy, "0.2")]

def make_images():
    from PIL import Image, ImageDraw, ImageFont
    d = os.path.join(PUB, "assets", "images"); os.makedirs(d, exist_ok=True)
    def font(sz, bold=True):
        for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]:
            if os.path.exists(f): return ImageFont.truetype(f, sz)
        return ImageFont.load_default()
    def coin(dr, cx, cy, r):
        for i in range(r, 0, -2):
            t = i / r
            dr.ellipse([cx-i, cy-i, cx+i, cy+i], fill=(int(120+110*(1-t)), int(88+90*(1-t)), int(30+50*(1-t))))
        dr.ellipse([cx-r*0.82, cy-r*0.82, cx+r*0.82, cy+r*0.82], outline=(110, 78, 20), width=max(2, r//30))
        f = font(int(r*1.1)); dr.text((cx, cy), "E", font=f, fill=(90, 62, 14), anchor="mm")
    im = Image.new("RGB", (1200, 630), (14, 12, 9)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 1200, 14], fill=(201, 162, 74))
    coin(dr, 940, 315, 200)
    dr.text((70, 200), "EMPIRE GOLD & SILVER", font=font(58), fill=(232, 200, 120))
    dr.text((70, 290), "We buy gold, silver, platinum,", font=font(38), fill=(245, 240, 228))
    dr.text((70, 340), "diamonds, rare coins & currency", font=font(38), fill=(245, 240, 228))
    dr.text((70, 450), "Fort Oglethorpe, GA  |  (706) 866-4000", font=font(32), fill=(201, 162, 74))
    im.save(os.path.join(d, "og-image.jpg"), quality=88)
    lg = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); coin(ImageDraw.Draw(lg), 256, 256, 250); lg.save(os.path.join(d, "logo.png"))

def main():
    for path, fn, _ in PAGES:
        write(path.strip("/") + "/index.html" if path != "/" else "index.html", fn())
    write("404.html", page_404())
    write("thanks/index.html", page_thanks())
    write("assets/js/gtm.js", "window.dataLayer=window.dataLayer||[];window.dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});(function(){var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtm.js?id=GTM-NSN46FGM';document.head.appendChild(s);})();\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>{pr}</priority></url>\n" for p, _, pr in PAGES) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    lines = "\n".join(f"- [{t}]({SITE}{p}): {d}" for p, t, d in GUIDES)
    write("llms.txt", f"""# {NAME}

> Buyer and seller of gold, silver, platinum, diamonds, rare coins and currency at {STREET}, {CITY}, {STATE} {ZIP}, serving Chattanooga, TN and the Southeast. Owned by Wes Mull; over 20 years in precious metals and collectibles. Phone {PHONE}.

## Buy and sell
- [Sell gold]({SITE}/sell-gold/)
- [Sell silver]({SITE}/sell-silver/)
- [Sell platinum]({SITE}/sell-platinum/)
- [Sell diamonds]({SITE}/sell-diamonds/)
- [Scrap gold]({SITE}/scrap-gold/)
- [Buy gold and silver bullion]({SITE}/buy-gold-and-silver/)
- [Rare coins]({SITE}/rare-coins/)
- [Coin grading (NGC and PCGS)]({SITE}/coin-grading/)
- [Currency, including Confederate]({SITE}/currency/)

## Information
- [Gold prices and spot price guide]({SITE}/gold-info/)
- [Service area]({SITE}/service-area/)
- [FAQ]({SITE}/faq/)
- [About]({SITE}/about/)
- [Contact]({SITE}/contact/)

## Guides
{lines}
""")
    write("favicon.svg", coin_svg("f").replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ').replace(' aria-hidden="true"', ""))
    csp = "default-src 'self'; script-src 'self' https://www.googletagmanager.com https://rocky.joinrsm.com; frame-src 'none'; img-src 'self' data: https: https://www.google-analytics.com https://*.google-analytics.com https://*.googletagmanager.com; style-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self' https://rocky.joinrsm.com https://www.google-analytics.com https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'"
    write("_headers", f"/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  Content-Security-Policy: {csp}\n\n/assets/*\n  Cache-Control: public, max-age=604800\n")
    redirs = [("/about-us", "/about/"), ("/about.html", "/about/"), ("/contact-us", "/contact/"), ("/contact.html", "/contact/"),
        ("/index.html", "/"), ("/home", "/"), ("/checkout", "/"), ("/cart", "/"), ("/shop", "/"), ("/store", "/"), ("/my-account", "/"), ("/services", "/"),
        ("/gold-prices", "/gold-info/"), ("/gold-price", "/gold-info/"), ("/prices", "/gold-info/"), ("/blog", "/guides/"), ("/news", "/guides/"),
        ("/privacy-policy", "/privacy/"), ("/feed", "/"), ("/sitemap_index.xml", "/sitemap.xml"), ("/wp-sitemap.xml", "/sitemap.xml"), ("/sitemap.html", "/sitemap.xml")]
    lines = ["/gold-info /gold-info/ 301", "/about /about/ 301", "/contact /contact/ 301", "/thanks /thanks/ 301"]
    for a, b in redirs:
        lines.append(f"{a} {b} 301")
        if not a.endswith((".html", ".xml")): lines.append(f"{a}/ {b} 301")
    write("_redirects", "\n".join(lines) + "\n")
    write(INDEXNOW_KEY + ".txt", INDEXNOW_KEY)
    make_images()
    print("built", len(PAGES) + 1, "pages")

if __name__ == "__main__":
    main()
