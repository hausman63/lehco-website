#!/usr/bin/env python3
"""Builds index.html and episodes.html for lehcobrand.com from episodes-data.csv and keeps the story pages in the site look.
Lives in _build/ of the lehco-website repo; writes into the repo root. Run: python3 _build/build_site.py
A GitHub Action runs it every morning after _build/update_from_youtube.py adds the newest episodes."""
import csv, html, json, re, os, sys, datetime
here = os.path.dirname(os.path.abspath(__file__))
site = sys.argv[1] if len(sys.argv) > 1 else (os.path.dirname(here) if os.path.basename(here) == '_build' else here)
rows = sorted(csv.DictReader(open(os.path.join(here, 'episodes-data.csv'), encoding='utf-8')), key=lambda r: r['date'], reverse=True)
E = html.escape
YT = 'https://www.youtube.com/channel/UC-eUx-OY9vU2cHm58JQXDQw'
IG = 'https://www.instagram.com/lehco_pa/'
TT = 'https://www.tiktok.com/@lehco_pa'
ETSY = 'https://lehco.etsy.com'
MAIL = 'lehcohistory@gmail.com'
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&display=swap" rel="stylesheet">'
import hashlib
try:
    CSSV = hashlib.md5(open(os.path.join(site, 'lehco.css'), 'rb').read()).hexdigest()[:8]
except Exception:
    CSSV = '1'
TRI = '<span class="tri" aria-hidden="true"></span>'
def SIGNUP(key, head='Get one Lehigh County story like this every Sunday.', sub='Free, one email a week, written for people who live here. Unsubscribe any time.'):
    """Kit signup box for story pages. key keeps the input id unique when a page has two boxes."""
    return (f'<div class="inbox-box" id="signup-{key}"><h2>{E(head)}</h2><p class="lede">{E(sub)}</p>'
            f'<form class="signup" action="https://app.kit.com/forms/10222433/subscriptions" method="post">'
            f'<label for="nl-{key}">Email address</label><input id="nl-{key}" type="email" name="email_address" placeholder="you@example.com" required autocomplete="email">'
            f'<button class="btn" type="submit">Send me the week</button></form></div>')
def when_iso(d):
    """Upload date with time and time zone, as Google wants it. Videos go public at 8 AM Eastern."""
    from zoneinfo import ZoneInfo
    return datetime.datetime.strptime(d[:10], '%Y-%m-%d').replace(hour=8, tzinfo=ZoneInfo('America/New_York')).isoformat()
def ytid(u):
    m = re.search(r'(?:v=|shorts/|youtu\.be/)([\w-]{11})', u or ''); return m.group(1) if m else ''
rows = [r for r in rows if ytid(r['youtube'])]
def nice(d): return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')
def short(d): return datetime.date.fromisoformat(d).strftime('%b %-d, %Y')
def card(r, big=False):
    v = ytid(r['youtube']); t = E(r['title'])
    return (f'<a class="card{" big" if big else ""}" href="https://www.youtube.com/shorts/{v}" data-yt="{v}" data-t="{t.lower()}" target="_blank" rel="noopener" aria-label="Play: {t}">'
            f'<img {"" if big else "loading=lazy "}src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="">'
            f'<span class="play">{TRI}</span><span class="meta"><time datetime="{r["date"]}">{short(r["date"])}</time><strong>{t}</strong></span></a>')
def top(cur, solid=False):
    def a(href, label, key): return f'<a href="{href}"{" aria-current=page" if key == cur else ""}>{label}</a>'
    return (f'<header class="top{" solid" if solid else ""}"><div class="wrap"><a class="seal" href="/"><img src="/lehco_transparent.png" alt="" width="48" height="48"><span>LEHCO</span></a>'
            f'<nav aria-label="Main">{a("/episodes.html","Episodes","ep")}{a("/#stories","Stories","st")}{a("/#weekly","Weekly email","wk")}{a(ETSY,"Shop","sh")}{a("/#write","Write to us","wr")}</nav></div></header>')
CREDITS = ('Archive images: bird’s-eye view of Macungie, T. M. Fowler &amp; J. B. Moyer, 1893, Library of Congress; '
           'Allentown postcards, 1905 to 1935, public domain via Wikimedia Commons. Film clips from LEHCO episodes.')
FOOT = (f'<footer class="foot"><div class="wrap"><nav aria-label="Footer"><a href="/episodes.html">Episodes</a><a href="{ETSY}">Shop</a><a href="{YT}">YouTube</a><a href="{IG}">Instagram</a><a href="{TT}">TikTok</a>'
        f'<a href="/sponsor.html">Sponsor</a><a href="/privacy.html">Privacy</a><a href="/terms.html">Terms</a><a href="/publisher.html">Publisher</a></nav><p>{CREDITS}</p><p>LEHCO Brand LLC, Lehigh County, Pennsylvania. &copy; 2026.</p></div></footer>')
PLAYER = '''<dialog class="player" id="player" aria-label="Episode player"><button class="x" aria-label="Close player">&times;</button><div class="frame"></div></dialog>
<script>
(function(){var d=document.getElementById('player');if(!d||!d.showModal)return;var f=d.querySelector('.frame');
function shut(){f.innerHTML='';if(d.open)d.close();}
document.addEventListener('click',function(e){var a=e.target.closest('[data-yt]');if(!a||e.metaKey||e.ctrlKey)return;e.preventDefault();
f.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+a.getAttribute('data-yt')+'?autoplay=1&rel=0&playsinline=1" title="LEHCO episode" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';d.showModal();});
d.addEventListener('click',function(e){if(e.target===d||e.target.classList.contains('x'))shut();});d.addEventListener('close',function(){f.innerHTML='';});
var v=document.querySelector('.hero video');if(v&&matchMedia('(prefers-reduced-motion: reduce)').matches){v.removeAttribute('autoplay');v.pause();}
})();
</script>'''
def page(title, desc, path, body, extra=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="https://lehcobrand.com{path}">
<meta name="theme-color" content="#0b121c">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://lehcobrand.com{path}">
<meta property="og:image" content="https://lehcobrand.com/media/hero-reel.jpg">
{FONTS}
<link rel="stylesheet" href="/lehco.css?v={CSSV}">
{extra}
</head>
<body>
{body}
{FOOT}
{PLAYER}
</body>
</html>
'''
STORIES = [
 ('lehigh-valley-mall.html', 'Lehigh Valley Mall at 50', 'A spiral ramp, two fountains and an apology for the traffic, 1976.'),
 ('crum-stadium.html', 'J. Birney Crum Stadium', '22,000 seats, a helicopter, and the coach it is named for.'),
 ('mack-trucks.html', 'Mack Trucks', 'Born in Allentown in 1905, with a snarling bulldog on the hood.'),
 ('liberty-bell-hidden-allentown.html', "The Liberty Bell's hideout", "Nine months under the floor of Zion's Reformed Church, 1777."),
 ('a-treat-soda.html', 'A-Treat soda', 'Bottled in Allentown since 1918. Birch beer included.'),
 ('hess-department-store.html', "Hess's department store", 'The store that turned shopping on Hamilton Street into a show.'),
 ('shankweilers-drive-in.html', "Shankweiler's Drive-In", "Orefield, 1934. America's oldest drive-in still running."),
 ('dorney-park.html', 'Dorney Park', 'Dropping stomachs since 1884.'),
 ('trexlertown-velodrome.html', 'The Trexlertown velodrome', 'How a quiet corner of the county became a cycling capital.'),
 ('lee-iacocca.html', 'Lee Iacocca', 'The Allentown kid behind the Mustang and the Chrysler rescue.'),
 ('saquon-barkley.html', 'Saquon Barkley', "Whitehall's own, before the NFL knew his name."),
]
LIGHTS = ('lights-in-the-parkway.html', 'Lights in the Parkway', 'Season 30 opens November 27, 2026. One year is missing.')
SAID = ['You\'re not really from here until you\'ve argued about whether it\'s "Allentown" or "the Valley."',
 'There are two seasons in Lehigh County: Fair season, and "when\'s the Fair again?" season.',
 "A-Treat birch beer isn't a beverage preference. It's a personality trait.",
 'Ask someone from Trexlertown about the Velodrome. Clear your schedule.',
 "If your grandfather didn't work at Mack, did you even grow up here?",
 "We hid the Liberty Bell in a church basement once. We don't bring it up enough."]
TOWNS = ['Allentown', 'Emmaus', 'Macungie', 'Slatington', 'Whitehall', 'Coopersburg', 'Catasauqua', 'Coplay', 'Egypt', 'Trexlertown', 'Fogelsville',
         'Alburtis', 'Center Valley', 'Orefield', 'Schnecksville', 'New Tripoli', 'Breinigsville', 'Zionsville', 'Neffs', 'Fullerton', 'Upper Saucon',
         'Upper Macungie', 'Salisbury', 'Bethlehem', 'Kutztown Road', 'Lehigh River', 'Jordan Creek']
def town_count(t): return sum(1 for r in rows if re.search(r'\b' + re.escape(t) + r'\b', r['title'], re.I))
towns = sorted([(t, town_count(t)) for t in TOWNS], key=lambda x: -x[1])
towns = [(t, n) for t, n in towns if n][:14]
latest, recent = rows[0], rows[1:11]
watched = sorted(rows, key=lambda r: int(r['reach'] or 0), reverse=True)[:5]
ticker = ''.join(f'<q>{E(q)}</q>' for q in SAID)
home = f'''{top('')}
<main>
<section class="hero">
<video autoplay muted loop playsinline preload="metadata" poster="/media/hero-reel.jpg" aria-hidden="true"><source src="/media/hero-reel.mp4" type="video/mp4"></video>
<div class="wrap">
<h1>You’ve driven past it <em>a thousand times.</em></h1>
<p>The bell hidden under a church floor. The creek that sinks into the ground. The outhouse on the National Register. Lehigh County’s stories, one minute every morning at 8.</p>
<div class="acts"><a class="btn" href="https://www.youtube.com/shorts/{ytid(latest['youtube'])}" data-yt="{ytid(latest['youtube'])}">{TRI} Play the latest story</a><a class="btn ghost" href="/episodes.html">Browse every episode</a></div>
</div>
</section>
<section class="sec" id="latest"><div class="wrap">
<div class="today">
{card(latest, True)}
<div><p class="when">Latest story, {nice(latest['date'])}</p><h2>{E(latest['title'])}</h2>
<p class="lede">Sixty seconds, real photographs, named sources. If we get one wrong, the correction gets pinned.</p>
<div class="acts"><a class="btn" href="https://www.youtube.com/shorts/{ytid(latest['youtube'])}" data-yt="{ytid(latest['youtube'])}">{TRI} Watch now</a><a class="btn ghost" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe on YouTube</a></div></div>
</div>
<div class="headrow" style="margin-top:clamp(50px,8vw,90px)"><h2>The last ten mornings</h2><a class="more" href="/episodes.html">All {len(rows)} episodes</a></div>
<div class="reel">{''.join(card(r) for r in recent)}</div>
</div></section>
<section class="map" id="towns"><div class="pan" aria-hidden="true"></div><div class="wrap">
<h2>Find the one about your town.</h2>
<p class="lede">Every crossroads in the county has a story it doesn’t brag about. Pick a place.</p>
<div class="towns">{''.join(f'<a href="/episodes.html?q={E(t.replace(" ", "+"))}">{E(t)}<span>{n}</span></a>' for t, n in towns)}</div>
<p class="credit">Macungie from above, drawn in 1893. Library of Congress.</p>
</div></section>
<section class="sec"><div class="wrap">
<div class="headrow"><div><h2>The ones the county couldn’t stop sharing</h2><p class="lede">Our five most-watched stories so far.</p></div></div>
<div class="grid">{''.join(card(r) for r in watched)}</div>
</div></section>
<section class="sec tight" id="stories"><div class="wrap split">
<figure><img src="/media/hamilton-1910.jpg" alt="Hand-tinted postcard of Hamilton Street in Allentown around 1910, with trolley tracks and brick storefronts" loading="lazy"><figcaption>Hamilton Street looking west from the courthouse, about 1910.</figcaption></figure>
<div><h2>The long versions</h2><p class="lede">Every county has landmarks. Ours have plot twists.</p>
<ul class="stories">{''.join(f'<li><a href="/{f}"><strong>{E(t)}</strong><span>{E(d)}</span><i aria-hidden="true">&rarr;</i></a></li>' for f, t, d in [LIGHTS] + STORIES)}</ul></div>
</div></section>
<section class="shop" id="shop"><div class="wrap">
<h2>Wear the county.</h2>
<p class="lede" style="color:#e6dfcf">There’s a Delco shirt, a Chesco shirt and a Bucks shirt. We figured the county with a bulldog on the hood and a bell in the basement deserved one too. Printed to order, one at a time.</p>
<div class="acts"><a class="btn" href="{ETSY}" target="_blank" rel="noopener">Open the Etsy shop</a></div>
<p class="credit">Hamilton Street looking east, 1935 postcard.</p>
</div></section>
<section class="sec inbox" id="weekly"><div class="wrap">
<h2>The week in Lehigh County, in your inbox.</h2>
<p class="lede">Seven stories, one email, every Sunday morning. Free, and written for people who live here.</p>
<form class="signup" action="https://app.kit.com/forms/10222433/subscriptions" method="post"><label for="nl-email">Email address</label><input id="nl-email" type="email" name="email_address" placeholder="you@example.com" required autocomplete="email"><button class="btn" type="submit">Send me the week</button></form>
<p class="credit">One email, Sunday morning. Unsubscribe any time.</p>
</div></section>
<div class="ticker" aria-label="Overheard in the 610"><div class="run">{ticker}{ticker}</div></div>
<section class="sec" id="write"><div class="wrap write">
<div><h2>Got a shoebox of old photos?</h2>
<p class="lede">Spot a mistake, know a story we should tell, or have pictures of Lehigh County nobody has seen in fifty years? Send them. If we make your idea, your name goes on it.</p>
<div class="acts"><a class="btn" href="mailto:{MAIL}">Email {MAIL}</a><a class="btn ghost" href="{IG}" target="_blank" rel="noopener">Instagram</a><a class="btn ghost" href="{TT}" target="_blank" rel="noopener">TikTok</a></div></div>
<div class="cards" aria-hidden="true"><img src="/media/bridge-1905.jpg" alt="" loading="lazy"><img src="/media/jordan-1905.jpg" alt="" loading="lazy"></div>
</div></section>
</main>'''
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "LEHCO: History of Lehigh County, PA", "itemListElement": [
  {"@type": "ListItem", "position": i + 1, "item": {"@type": "VideoObject", "name": r['title'], "description": r['title'], "uploadDate": when_iso(r['date']),
   "thumbnailUrl": f"https://i.ytimg.com/vi/{ytid(r['youtube'])}/hqdefault.jpg", "embedUrl": f"https://www.youtube.com/embed/{ytid(r['youtube'])}",
   "url": f"https://www.youtube.com/shorts/{ytid(r['youtube'])}"}} for i, r in enumerate(rows)]}
eps = f'''{top('ep')}
<main>
<section class="pagehead"><div class="wrap">
<h1>Every story so far.</h1>
<p class="lede" style="color:#e6dfcf">{len(rows)} mornings of Lehigh County history, newest first. Search for your town, a street, a family name.</p>
<input class="search" id="q" type="search" placeholder="Try Emmaus, Mack, covered bridge" aria-label="Search episodes">
</div></section>
<section class="sec" style="padding-top:20px"><div class="wrap">
<div class="grid" id="all" style="margin-top:0">{''.join(card(r) for r in rows)}</div>
<p class="none" id="none">No episode on that yet. Email the idea to <a href="mailto:{MAIL}">{MAIL}</a> and if we make it, you get the credit.</p>
</div></section>
</main>
<script>
var q=document.getElementById('q'),eps=[].slice.call(document.querySelectorAll('#all .card')),none=document.getElementById('none');
function f(){{var s=q.value.trim().toLowerCase(),n=0;eps.forEach(function(e){{var ok=!s||e.getAttribute('data-t').indexOf(s)>-1;e.style.display=ok?'':'none';if(ok)n++;}});none.style.display=n?'none':'block';}}
q.addEventListener('input',f);var p=new URLSearchParams(location.search).get('q');if(p){{q.value=p;f();}}
</script>'''
out = lambda name, text: open(os.path.join(site, name), 'w', encoding='utf-8').write(text)
out('index.html', page('LEHCO: the Lehigh County stories you drive past every day', 'You’ve driven past it a thousand times. One minute of Lehigh County, Pennsylvania history every morning at 8: real photographs, named sources, and the gear to wear it.', '/', home))
out('episodes.html', page('Every LEHCO episode: Lehigh County history in sixty seconds', f'{len(rows)} short history videos about Lehigh County, Pennsylvania. Search by town and watch right on the page.', '/episodes.html', eps, '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'))
sponsor = f"""{top('sp')}
<main>
<section class="pagehead"><div class="wrap">
<h1>Put your name beside the county's stories.</h1>
<p class="lede">LEHCO tells one true story about Lehigh County every morning, in one minute. Four local businesses can sponsor it. One per type of business, so your competitor is never next to you.</p>
</div></section>
<section class="sec tight"><div class="wrap sp">
<div class="sp-facts">
<div><b>Daily</b><span>A new episode every morning at 8 on TikTok, Instagram and YouTube: {len(rows)} so far, and about 30,000 views a month.</span></div>
<div><b>Local</b><span>Allentown, Emmaus, Macungie, Whitehall, Catasauqua and the townships. The people watching live here.</span></div>
<div><b>Weekly</b><span>&ldquo;The week in Lehigh County&rdquo; lands in inboxes every Sunday at 9 AM.</span></div>
</div>
<div class="sp-plans">
<article><h2>Founding sponsor</h2><p class="price">$150 a month</p><ul>
<li>&ldquo;Brought to you by&rdquo; line, logo and link in every Sunday email</li>
<li>Logo and link on this site</li>
<li>A closing card and caption credit on one episode a week</li>
<li>One episode on the history of your business or building</li>
<li>Your rate never goes up while you stay</li></ul>
<p class="credit">Four spots. Three-month minimum.</p></article>
<article><h2>Episode sponsor</h2><p class="price">$75 an episode</p><ul>
<li>One episode on the history of your business or building</li>
<li>Caption credit on that episode</li>
<li>Your name on its listing here</li></ul>
<p class="credit">Open to any Lehigh County business.</p></article>
</div>
<div class="sp-rules"><h2>What we keep the same</h2>
<p>The history stays accurate: a sponsor's episode is fact-checked like any other. Sponsored episodes are always labeled. One sponsor per type of business.</p>
<div class="acts"><a class="btn" href="mailto:info@lehcobrand.com?subject=Sponsoring%20LEHCO">Email Dave about a spot</a></div>
<p class="credit">Dave Hausman, LEHCO Brand LLC, Lehigh County, Pennsylvania. info@lehcobrand.com</p></div>
</div></section>
</main>"""
out('sponsor.html', page('Sponsor LEHCO: reach Lehigh County, one story at a time', 'Four founding sponsor spots on LEHCO, the daily one-minute history of Lehigh County, Pennsylvania. Sunday email, site and episode credit for $150 a month.', '/sponsor.html', sponsor))
LV = 'of6Fw0PfdkY'
lights = f"""{top('st')}
<main>
<section class="pagehead"><div class="wrap">
<h1>Lights in the Parkway: thirty seasons, one missing year.</h1>
<p class="lede">Allentown's drive-through holiday lights started in 1996. The 2026 show is season 30. Count the years and you get 31. Here is where the other one went.</p>
</div></section>
<section class="sec tight"><div class="wrap">
<div class="today">
<a class="card big" href="https://www.youtube.com/shorts/{LV}" data-yt="{LV}" target="_blank" rel="noopener" aria-label="Play: the history of Lights in the Parkway"><img src="https://i.ytimg.com/vi/{LV}/hqdefault.jpg" alt=""><span class="play">{TRI}</span><span class="meta"><strong>The whole story in sixty seconds</strong></span></a>
<div><p class="when">Season 30 opens Friday, November 27, 2026</p><h2>The winter the lights left the park.</h2>
<p class="lede">In June 2015, a stone wall built by WPA workers in the 1930s gave way in heavy rain. That winter the lights went downtown to Hamilton Street instead. They came home in 2016.</p>
<div class="acts"><a class="btn" href="https://www.youtube.com/shorts/{LV}" data-yt="{LV}">{TRI} Watch the story</a><a class="btn ghost" href="https://www.allentownpa.gov/LITP" target="_blank" rel="noopener">Tickets from the City of Allentown</a></div></div>
</div>
{SIGNUP('lights-top', 'Like this story? Get one every Sunday.')}
<div class="tl">
<h2>How it went</h2>
<dl>
<dt>1920s</dt><dd>The Lehigh Parkway is planned along Little Lehigh Creek. Most of it is built between 1936 and 1940 with WPA money, including a stone wall that carries the road in.</dd>
<dt>1996</dt><dd>The first Lights in the Parkway. The city has counted its seasons from this year ever since.</dd>
<dt>2010</dt><dd>Season 15. By then the city counted about two million visitors and more than $400,000 raised for local nonprofit groups.</dd>
<dt>June 20, 2015</dt><dd>A section of the WPA wall on Park Drive, about 50 feet long, collapses in heavy rain.</dd>
<dt>Winter 2015</dt><dd>The city says wall repairs make it impossible to bring two lanes of traffic into the park safely. The show is replaced by &ldquo;Allentown Lights&rdquo; on Hamilton Street, from 10th to 6th. This is the missing year.</dd>
<dt>2016</dt><dd>The lights come home for the 20th season, opening November 25.</dd>
<dt>2020</dt><dd>The show closes two nights early, overwhelmed: more than 15,000 vehicles had come through.</dd>
<dt>December 2025</dt><dd>Vandals wreck displays, including Old Man Winter, 23 feet tall and 45 feet long. The show reopens within days with displays on loan.</dd>
<dt>2026</dt><dd>Season 30: a quarter-million lights over more than a mile, and a new red, white and blue eagle for the nation's 250th.</dd>
</dl>
</div>
<div class="tl">
<h2>If you are going this season</h2>
<dl>
<dt>Dates</dt><dd>Friday, November 27, 2026 through January 6, 2027. Closed Christmas Eve, Christmas Day, New Year's Eve and New Year's Day.</dd>
<dt>Hours</dt><dd>5:30 to 10 p.m.</dd>
<dt>On foot</dt><dd>Mondays are for walking, running and biking through, starting November 30.</dd>
<dt>Tickets</dt><dd>Sold in advance online by the city. <a href="https://www.allentownpa.gov/LITP" target="_blank" rel="noopener">Check the city's page</a> for prices and any changes before you go. Proceeds benefit local nonprofits.</dd>
</dl>
<p class="credit">Sources: City of Allentown; PoliticsPA (2010); WFMZ; CBS Philadelphia (2025); LVP News; Lehigh Valley Public Media. LEHCO is not affiliated with the City of Allentown or the event. Spot a mistake? <a href="mailto:{MAIL}">Tell us</a> and the correction gets pinned.</p>
<p class="lede" style="margin-top:28px">What year did your family first drive through?</p>
{SIGNUP('lights-bottom')}
</div>
</div></section>
</main>"""
out('lights-in-the-parkway.html', page('Lights in the Parkway history: 30 seasons in Allentown, and the year it moved', 'The history of Lights in the Parkway in Allentown, PA: started in 1996, moved downtown in 2015 after a WPA wall collapsed, and opens its 30th season November 27, 2026.', '/lights-in-the-parkway.html', lights))

MALLV = 'Mp7KUzIcNrQ'
mall = f"""{top('st')}
<main>
<section class="pagehead"><div class="wrap">
<h1>Lehigh Valley Mall at 50: the spiral ramp, the fountains and the traffic apology.</h1>
<p class="lede">On October 6, 1976, Whitehall Township got the mall it had been promised for years. Here is how it opened, and what the 1995 makeover took away.</p>
</div></section>
<section class="sec tight"><div class="wrap">
<div class="today">
<a class="card big" href="https://www.youtube.com/shorts/{MALLV}" data-yt="{MALLV}" target="_blank" rel="noopener" aria-label="Play: Lehigh Valley Mall at 50"><img src="https://i.ytimg.com/vi/{MALLV}/hqdefault.jpg" alt=""><span class="play">{TRI}</span><span class="meta"><strong>The whole story in sixty seconds</strong></span></a>
<div><p class="when">Opened Wednesday, October 6, 1976</p><h2>A spiral ramp around a fountain.</h2>
<p class="lede">For years, a big shopping center by Route 22 and MacArthur Road was promised and dropped. Then Kravco built it, and the Lehigh Valley went to the mall.</p>
<div class="acts"><a class="btn" href="https://www.youtube.com/shorts/{MALLV}" data-yt="{MALLV}">{TRI} Watch the story</a></div></div>
</div>
{SIGNUP('mall-top', 'Like this story? Get one every Sunday.')}
<div class="tl">
<h2>How it went</h2>
<dl>
<dt>Before 1976</dt><dd>A big shopping center near Route 22 and MacArthur Road is promised and dropped.</dd>
<dt>The build</dt><dd>Developer Kravco builds it on about 105 acres, for a reported $28 million.</dd>
<dt>Opening ad</dt><dd>Before the doors open, the mall runs a newspaper ad: &ldquo;We're so sorry about the traffic.&rdquo;</dd>
<dt>October 6, 1976</dt><dd>Lehigh Valley Mall opens with two department stores, JCPenney and Bamberger's, and more than 75 other shops.</dd>
<dt>Out back</dt><dd>A three-screen movie theater follows. One of its first films: <i>Freaky Friday</i>.</dd>
<dt>1995</dt><dd>A makeover removes the spiral ramp and the fountains.</dd>
<dt>Later</dt><dd>The Bamberger's store became a Macy's.</dd>
</dl>
<p class="credit">Images in the video: Lehigh Valley Mall by Atwngirl (CC BY-SA 4.0) and Dough4872, MacArthur Road by Dough4872 (CC BY-SA 3.0), via Wikimedia Commons; 1976 mall ad from The Morning Call. LEHCO is not affiliated with Lehigh Valley Mall or its owners. Spot a mistake? <a href="mailto:{MAIL}">Tell us</a> and the correction gets pinned.</p>
<p class="lede" style="margin-top:28px">What store do you miss the most? Tell us on <a href="{IG}" target="_blank" rel="noopener">Instagram</a> or <a href="{TT}" target="_blank" rel="noopener">TikTok</a>.</p>
{SIGNUP('mall-bottom')}
</div>
</div></section>
</main>"""
out('lehigh-valley-mall.html', page('Lehigh Valley Mall at 50: the 1976 opening, the spiral ramp and the fountains', "The history of Lehigh Valley Mall in Whitehall Township, PA: opened October 6, 1976 with JCPenney and Bamberger's, a spiral ramp around a fountain, and a newspaper ad apologizing for the traffic.", '/lehigh-valley-mall.html', mall))

CRUMV = '25cI2pZzr_w'
crum = f"""{top('st')}
<main>
<section class="pagehead"><div class="wrap">
<h1>J. Birney Crum Stadium: 22,000 seats, a helicopter, and the coach it is named for.</h1>
<p class="lede">Allentown High outgrew its old field in 1946. Two years later it had a new stadium with more than 22,000 seats.</p>
</div></section>
<section class="sec tight"><div class="wrap">
<div class="today">
<a class="card big" href="https://www.youtube.com/shorts/{CRUMV}" data-yt="{CRUMV}" target="_blank" rel="noopener" aria-label="Play: J. Birney Crum Stadium"><img src="https://i.ytimg.com/vi/{CRUMV}/hqdefault.jpg" alt=""><span class="play">{TRI}</span><span class="meta"><strong>The whole story in sixty seconds</strong></span></a>
<div><p class="when">Dedicated Friday night, September 17, 1948</p><h2>Thanksgiving 1948: a newspaper helicopter comes down on the field.</h2>
<p class="lede">The new Allentown High School Stadium had more than 22,000 seats. In 1982 it took the name of the coach who was on the sideline that first night.</p>
<div class="acts"><a class="btn" href="https://www.youtube.com/shorts/{CRUMV}" data-yt="{CRUMV}">{TRI} Watch the story</a></div></div>
</div>
{SIGNUP('crum-top', 'Like this story? Get one every Sunday.')}
<div class="tl">
<h2>How it went</h2>
<dl>
<dt>1946</dt><dd>Allentown High has outgrown its old field. At the Thanksgiving game, thousands of fans who can't get in listen on the radio.</dd>
<dt>The plan</dt><dd>The school board approves a new stadium with more than 22,000 seats.</dd>
<dt>September 17, 1948</dt><dd>The dedication game, on a Friday night: 18,500 people watch Allentown beat West Philadelphia, 12 to 6.</dd>
<dt>Thanksgiving 1948</dt><dd>A newspaper helicopter comes down over the field.</dd>
<dt>1951</dt><dd>Villanova beats Penn State there.</dd>
<dt>1960s</dt><dd>The Eagles, Steelers and Jets come for preseason games.</dd>
<dt>The coach</dt><dd>J. Birney Crum won 190 football games for Allentown High, and was still coaching that first night. He died in 1981.</dd>
<dt>1982</dt><dd>The stadium takes his name: J. Birney Crum Stadium.</dd>
</dl>
<p class="credit">Images in the video: A.H.S. Stadium photos, drawing, pin, programs and postcard (1947-1965), J. Birney Crum portraits (c.1921, 1947) and Morning Call / Call-Chronicle clippings (1948, 1951, 1953), via Wikimedia Commons. LEHCO is not affiliated with the Allentown School District. Spot a mistake? <a href="mailto:{MAIL}">Tell us</a> and the correction gets pinned.</p>
<p class="lede" style="margin-top:28px">Were you ever in those stands? Tell us on <a href="{IG}" target="_blank" rel="noopener">Instagram</a> or <a href="{TT}" target="_blank" rel="noopener">TikTok</a>.</p>
{SIGNUP('crum-bottom')}
</div>
</div></section>
</main>"""
out('crum-stadium.html', page("J. Birney Crum Stadium history: Allentown's 1948 high school stadium", 'The history of J. Birney Crum Stadium in Allentown, PA: dedicated September 17, 1948 as Allentown High School Stadium with more than 22,000 seats, renamed for coach J. Birney Crum in 1982.', '/crum-stadium.html', crum))

# story pages: same content, site look, working links
SKIN = '''<!--lehco-skin-->''' + FONTS + '''<style>
:root{--navy:#0b121c;--navy-deep:#0b121c;--gold:#e0aa3e;--gold-bright:#e0aa3e;--gold-dim:#e0aa3e;--cream:#efe6d2;--paper:#17263a;--white:#17263a;--ink:#efe6d2}
body{font-family:'Archivo',Arial,sans-serif;font-size:1.0625rem;background:#0b121c;color:#efe6d2}
h1,h2{font-family:'Fraunces',Georgia,serif;font-weight:600;letter-spacing:-.01em;text-transform:none}
.topbar{background:#0b121c;border-bottom:1px solid rgba(239,230,210,.16)}
.topbar .brand{font-family:'Fraunces',Georgia,serif;font-weight:700;color:#efe6d2;font-size:1.35rem;letter-spacing:.06em}.topbar .brand span{color:#efe6d2}
.topbar a.back{font-family:'Archivo',Arial,sans-serif;font-weight:600;font-size:.98rem;color:#efe6d2;opacity:1;text-transform:none;letter-spacing:.02em}.topbar a.back:hover{color:#e0aa3e}
.hero-band{background:#111c2b;background-image:none}
.hero-band h1{font-size:clamp(2.1rem,5.6vw,3.6rem);line-height:1.04;text-transform:none}
.hero-image{border-radius:6px;box-shadow:0 24px 60px rgba(0,0,0,.5);border:8px solid #efe6d2;background:#efe6d2}
article>p{color:#e6dfcf}
.t-card{border-radius:12px;box-shadow:none;border:1px solid rgba(239,230,210,.16);background:#17263a}
.t-card h3{font-family:'Fraunces',Georgia,serif;font-weight:600;font-size:1.2rem;color:#efe6d2}.t-card p{color:#b9b3a3}
.t-year,.section-label,.merch-tease strong{font-family:'Archivo',Arial,sans-serif;font-weight:700;letter-spacing:.04em;color:#e0aa3e}
.merch-tease{border-radius:12px;background:#17263a}
footer{background:#0b121c;color:#b9b3a3;border-top:1px solid rgba(239,230,210,.16)}
</style>'''
for f, _, _ in STORIES:
    p = os.path.join(site, f)
    if not os.path.exists(p): print('missing', f); continue
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!--lehco-skin-->.*?</style>\n?', '', s, flags=re.S)
    s = s.replace('../lehco-site.html#legends', '/#stories').replace('../lehco-site.html#shop', ETSY).replace('../lehco-site.html#join', '/#write').replace('../lehco-site.html', '/')
    s = s.replace('>Join the List<', '>Write to us<').replace('>History<', '>Stories<')
    s = s.replace('</head>', SKIN + '\n</head>', 1)
    open(p, 'w', encoding='utf-8').write(s)
print('built', len(rows), 'episodes; towns', towns[:6])

exec(open(os.path.join(here, 'build_episode_pages.py'), encoding='utf-8').read())
exec(open(os.path.join(here, 'add_analytics.py'), encoding='utf-8').read())
