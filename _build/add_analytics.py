# Cloudflare Web Analytics beacon on every page (added 2026-12-14).
# Runs at the end of build_site.py, so pages rebuilt by the twice-daily workflow keep it.
import glob as _g
_SNIP = "<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"b577bce2d81941959475e8f54dc8748a\"}'></script>"
_pages = _g.glob(os.path.join(site, '*.html')) + _g.glob(os.path.join(site, 'episodes', '*.html'))
_added = 0
for _p in _pages:
    _s = open(_p, encoding='utf-8').read()
    if 'cloudflareinsights' in _s or '</body>' not in _s:
        continue
    open(_p, 'w', encoding='utf-8').write(_s.replace('</body>', _SNIP + '\n</body>', 1))
    _added += 1
print('analytics beacon: added to', _added, 'of', len(_pages), 'pages')
