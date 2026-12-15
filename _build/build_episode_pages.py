# One page per LEHCO episode (added 2026-12-14). Runs from the end of build_site.py
# (before add_analytics.py), so it shares build_site's helpers: page, top, SIGNUP, E, nice, ytid, rows, site, here.
#
# Text comes from _build/episode-text.json  {"<videoId>": {"description": "...", ...}}.
# update_from_youtube.py adds new videos' descriptions from the channel feed; older ones were exported
# from the YouTube API on Cole's laptop (tools/lehco_episode_text.py). Episodes without text get no page.
#
# Writes /episodes/<slug>.html, points every episode card's link at its page (the click still opens the
# on-page player), and rewrites sitemap.xml with every page.
import json as _json

_TXT = os.path.join(here, 'episode-text.json')
_texts = _json.load(open(_TXT, encoding='utf-8')) if os.path.exists(_TXT) else {}
_EPDIR = os.path.join(site, 'episodes')
os.makedirs(_EPDIR, exist_ok=True)

_DROP = ('lehcobrand.com', 'etsy.com', 'lehco gear', 'lehigh county gear', 'spot a mistake', 'subscribe', 'http://', 'https://',
         'merch', 'link above', 'made to order', 'ships from', 'made with ai', 'link in bio', 'follow for')
_MIN_CHARS = 250  # less story text than this = no page (thin pages hurt the whole site in search)
_CREDIT = ('images:', 'photos:', 'sources:', 'source:', 'thanks to', 'topic inspired by', 'music:', 'film:', 'footage:')


def _slug(title, used):
    w = re.sub(r"[’'`]", '', title.lower())
    w = re.sub(r'[^a-z0-9]+', ' ', w).split()
    stop = {'the', 'a', 'an', 'and', 'of', 'in', 'on', 'it', 'was', 'is', 'to', 'this', 'that', 'there', 'its', 'for', 'at', 'but'}
    keep = [x for x in w if x not in stop][:8] or w[:6] or ['episode']
    s = '-'.join(keep)[:70].strip('-')
    base, n = s, 2
    while s in used:
        s = f'{base}-{n}'; n += 1
    used.add(s)
    return s


def _clean(desc):
    """description -> (body lines, question, credit lines)"""
    body, credits, ask = [], [], ''
    for para in re.split(r'\n\s*\n', desc.strip()):
        lines = [l.strip() for l in para.split('\n') if l.strip()]
        for l in lines:
            low = l.lower()
            if l.startswith('#') or all(t.startswith('#') for t in l.split()):
                continue
            if any(d in low for d in _DROP):
                continue
            if low.startswith(_CREDIT):
                credits.append(l); continue
            if l.endswith('👇') or (l.endswith('?') and len(l) < 140 and para is not None and len(lines) == 1 and body):
                ask = l.replace('👇', '').strip(); continue
            body.append(l)
    return body, ask, credits


def _strip_emoji(t):
    return re.sub(r'[\U0001F000-\U0001FAFF☀-➿️]', '', t).strip()


_used, _pages = set(), {}
_rows_txt = [r for r in rows if ytid(r['youtube']) in _texts
             and len(' '.join(_clean(_texts[ytid(r['youtube'])].get('description', ''))[0])) >= _MIN_CHARS]
for r in reversed(_rows_txt):  # oldest first, so slugs stay stable as new episodes arrive
    _pages[ytid(r['youtube'])] = _slug(r['title'], _used)

_EP_CSS = '''<style>
.pagehead h1.ep-h1{font-size:clamp(1.9rem,4.2vw,3.1rem);line-height:1.12;max-width:22ch}
.ep-wrap{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:clamp(28px,5vw,64px);align-items:start}
.ep-video{position:sticky;top:90px;aspect-ratio:9/16;border-radius:14px;overflow:hidden;background:#0b121c;box-shadow:0 10px 40px rgba(0,0,0,.35)}
.ep-video iframe{width:100%;height:100%;border:0;display:block}
.ep-text p{font-size:1.08rem;line-height:1.7;margin:0 0 1em}
.ep-text .ask{font-family:'Fraunces',Georgia,serif;font-size:1.35rem;line-height:1.35;margin:1.4em 0}
.ep-text h2{font-size:1.05rem;letter-spacing:.04em;text-transform:uppercase;margin:2em 0 .6em}
.ep-text .src{font-size:.92rem;line-height:1.6;opacity:.8}
.ep-watch{display:flex;flex-wrap:wrap;gap:10px;margin:1.6em 0}
.ep-nav{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:2.4em;font-size:.95rem}
.ep-nav a{max-width:48%}
@media (max-width:820px){.ep-wrap{grid-template-columns:1fr}.ep-video{position:static;max-width:340px;margin:0 auto}.ep-nav a{max-width:100%}}
</style>'''

_order = [r for r in rows if ytid(r['youtube']) in _pages]  # newest first
for i, r in enumerate(_order):
    v = ytid(r['youtube'])
    body, ask, credits = _clean(_texts[v]['description'])
    title = r['title']
    hook = _strip_emoji(body[0]) if body else ''
    rest = body[1:]
    _t = re.sub(r'[^a-z0-9 ]', '', title.lower()).strip()
    if _t[:45] and _t[:45] in re.sub(r'[^a-z0-9 ]', '', hook.lower()):
        hook = ''  # the title already says it
    paras = ''.join(f'<p>{E(_strip_emoji(l))}</p>' for l in rest)
    watch = [f'<a class="btn" href="https://www.youtube.com/shorts/{v}" target="_blank" rel="noopener">Watch on YouTube</a>']
    if r.get('instagram'):
        watch.append(f'<a class="btn ghost" href="{E(r["instagram"])}" target="_blank" rel="noopener">Instagram</a>')
    if r.get('tiktok'):
        watch.append(f'<a class="btn ghost" href="{E(r["tiktok"])}" target="_blank" rel="noopener">TikTok</a>')
    newer = _order[i - 1] if i > 0 else None
    older = _order[i + 1] if i + 1 < len(_order) else None
    nav = '<div class="ep-nav">'
    nav += (f'<a href="/episodes/{_pages[ytid(older["youtube"])]}.html">&larr; {E(older["title"])}</a>' if older else '<span></span>')
    nav += (f'<a href="/episodes/{_pages[ytid(newer["youtube"])]}.html" style="text-align:right">{E(newer["title"])} &rarr;</a>' if newer else '<span></span>')
    nav += '</div>'
    src = (f'<h2>Sources and images</h2>' + ''.join(f'<p class="src">{E(_strip_emoji(c))}</p>' for c in credits)) if credits else ''
    desc_meta = _strip_emoji(' '.join(body))[:155].rsplit(' ', 1)[0] + '...' if body else title
    ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": title,
          "description": _strip_emoji(' '.join(body))[:900] or title, "uploadDate": when_iso(r['date']),
          "thumbnailUrl": f"https://i.ytimg.com/vi/{v}/hqdefault.jpg", "embedUrl": f"https://www.youtube.com/embed/{v}",
          "contentUrl": f"https://www.youtube.com/shorts/{v}",
          "publisher": {"@type": "Organization", "name": "LEHCO", "url": "https://lehcobrand.com/"}}
    html_body = f'''{top('ep')}
<main>
<section class="pagehead"><div class="wrap">
<p class="when"><a href="/episodes.html" style="color:inherit">Every episode</a> &middot; <time datetime="{r['date']}">{nice(r['date'])}</time></p>
<h1 class="ep-h1">{E(title)}</h1>
{f'<p class="lede" style="color:#e6dfcf">{E(hook)}</p>' if hook else ''}
</div></section>
<section class="sec tight"><div class="wrap ep-wrap">
<div class="ep-video"><iframe src="https://www.youtube-nocookie.com/embed/{v}?rel=0&playsinline=1" title="{E(title)}" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>
<article class="ep-text">
{paras}
{f'<p class="ask">{E(_strip_emoji(ask))}</p><p>Tell us in the comments on <a href="https://www.youtube.com/shorts/{v}" target="_blank" rel="noopener">YouTube</a>, or email <a href="mailto:{MAIL}">{MAIL}</a>.</p>' if ask else ''}
<div class="ep-watch">{''.join(watch)}</div>
{src}
{SIGNUP('ep')}
{nav}
</article>
</div></section>
</main>'''
    out(os.path.join('episodes', _pages[v] + '.html'),
        page(f'{title} | LEHCO, Lehigh County history', desc_meta, f'/episodes/{_pages[v]}.html', html_body,
             _EP_CSS + '\n<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False) + '</script>'))

# Episode cards everywhere link to the episode page; the click still opens the player (data-yt).
for _name in ('index.html', 'episodes.html'):
    _p = os.path.join(site, _name)
    if os.path.exists(_p):
        _s = open(_p, encoding='utf-8').read()
        for v, sl in _pages.items():
            _s = _s.replace(f'href="https://www.youtube.com/shorts/{v}" data-yt="{v}"', f'href="/episodes/{sl}.html" data-yt="{v}"')
        open(_p, 'w', encoding='utf-8').write(_s)

# sitemap.xml: every top-level page plus every episode page
_today = datetime.date.today().isoformat()
_top = sorted(f for f in os.listdir(site) if f.endswith('.html') and not f.startswith('google') and f not in ('privacy_1.html',))
_urls = ['https://lehcobrand.com/'] + [f'https://lehcobrand.com/{f}' for f in _top if f != 'index.html']
_urls += [f'https://lehcobrand.com/episodes/{sl}.html' for sl in sorted(_pages.values())]
open(os.path.join(site, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{u}</loc><lastmod>{_today}</lastmod></url>\n' for u in _urls) + '</urlset>\n')
print('episode pages:', len(_pages), 'of', len(rows), 'episodes; sitemap', len(_urls), 'urls')
