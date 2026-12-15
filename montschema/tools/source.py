#!/usr/bin/env python3
"""MontSchema sourcing: real photos of people/places and brand logos, with licence records.

  source.py person "Ada Lovelace" ada        -> assets/src/ada.jpg       (Wikipedia lead image, Commons licence)
  source.py commons "Googleplex building" google  -> assets/src/google.jpg (best Commons photo for a search)
  source.py logo openai                           -> assets/logos/openai.svg (Simple Icons, else Commons "<x> logo")

Every download appends a line to <project>/credits.json (title, author, licence, source URL) so the
description credits are written from data, never from memory. Run from the episode folder (or set MS_PROJECT).
"""
import json, os, sys, urllib.parse, urllib.request, re

UA = {'User-Agent': 'MontSchema/0.1 (video research tool)'}
HERE = os.path.abspath(os.environ.get('MS_PROJECT', os.getcwd()))


def get(url, raw=False):
    """Polite fetch: Wikimedia answers 429 to bursts, so wait and retry (up to ~2 min) instead of failing."""
    import time, urllib.error
    for k in range(7):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            time.sleep(0.4)
            return data if raw else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == 6:
                raise
            time.sleep(int(e.headers.get('Retry-After') or 0) or 2 ** k * 2)


def credit(rec):
    p = os.path.join(HERE, 'credits.json')
    L = json.load(open(p)) if os.path.exists(p) else []
    L = [x for x in L if x.get('file') != rec['file']] + [rec]
    json.dump(L, open(p, 'w'), indent=1)


def strip(html):
    return re.sub('<[^>]+>', '', html or '').strip()


def commons_info(title, width=1800):
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': title, 'prop': 'imageinfo',
                                'iiprop': 'url|extmetadata|size|mime', 'iiurlwidth': width})
    pages = get('https://commons.wikimedia.org/w/api.php?' + q)['query']['pages']
    pg = next(iter(pages.values()))
    if 'imageinfo' not in pg:
        return None
    ii = pg['imageinfo'][0]; m = ii.get('extmetadata', {})
    return {'title': title, 'url': ii.get('thumburl') or ii['url'], 'page': ii.get('descriptionurl'),
            'author': strip(m.get('Artist', {}).get('value')), 'license': strip(m.get('LicenseShortName', {}).get('value')),
            'w': ii.get('width'), 'h': ii.get('height'), 'mime': ii.get('mime')}


def save(info, sub, name):
    ext = '.png' if 'png' in (info.get('mime') or '') else '.svg' if 'svg' in (info.get('mime') or '') else '.jpg'
    if ext == '.svg':   # keep the rendered PNG thumb for SVG files
        ext = '.png'
    rel = f'assets/{sub}/{name}{ext}'
    os.makedirs(os.path.join(HERE, 'assets', sub), exist_ok=True)
    open(os.path.join(HERE, rel), 'wb').write(get(info['url'], raw=True))
    credit({'file': rel, 'title': info['title'], 'author': info['author'], 'license': info['license'], 'source': info['page']})
    print(rel, '|', info['license'], '|', info['author'][:60])
    return rel


def person(query, name):
    """Lead image of the person's Wikipedia article (the most reliable likeness), licence from Commons."""
    s = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(
        {'action': 'query', 'format': 'json', 'prop': 'pageimages', 'piprop': 'name', 'titles': query, 'redirects': 1}))
    pg = next(iter(s['query']['pages'].values()))
    if 'pageimage' not in pg:
        sys.exit(f'no lead image for {query}; try: source.py commons "{query}" {name}')
    info = commons_info('File:' + pg['pageimage'])
    if not info:
        sys.exit(f'lead image of {query} is not on Commons (non-free); pick another with commons')
    return save(info, 'src', name)


def commons(query, name, pick=0, list_only=False):
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'list': 'search', 'srsearch': query + ' filetype:bitmap',
                                'srnamespace': 6, 'srlimit': 12})
    hits = [h['title'] for h in get('https://commons.wikimedia.org/w/api.php?' + q)['query']['search']]
    if list_only:   # numbered contact sheet to pick from by eye: assets/pick/<query>.jpg
        from PIL import Image, ImageDraw
        import io
        tiles = []
        for i, h in enumerate(hits):
            print(i, h)
            try:
                inf = commons_info(h, 400)
                im = Image.open(io.BytesIO(get(inf['url'], raw=True))).convert('RGB'); im.thumbnail((400, 300))
                t = Image.new('RGB', (400, 300), 'white'); t.paste(im, ((400 - im.width) // 2, (300 - im.height) // 2))
                ImageDraw.Draw(t).rectangle((0, 0, 40, 34), fill='red'); ImageDraw.Draw(t).text((8, 6), str(i), fill='white')
                tiles.append(t)
            except Exception:
                tiles.append(Image.new('RGB', (400, 300), 'grey'))
        sheet = Image.new('RGB', (1600, 300 * ((len(tiles) + 3) // 4)), 'white')
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 4) * 400, (i // 4) * 300))
        os.makedirs(os.path.join(HERE, 'assets', 'pick'), exist_ok=True)
        out = os.path.join(HERE, 'assets', 'pick', re.sub(r'\W+', '_', query) + '.jpg'); sheet.save(out, quality=85)
        print('sheet:', out)
        return
    if not hits:
        sys.exit('no Commons results')
    return save(commons_info(hits[pick]), 'src', name)


def logo(slug, name=None):
    name = name or slug
    os.makedirs(os.path.join(HERE, 'assets', 'logos'), exist_ok=True)
    rel = f'assets/logos/{name}.svg'
    try:
        svg = get(f'https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg', raw=True)
        open(os.path.join(HERE, rel), 'wb').write(svg)
        credit({'file': rel, 'title': f'{slug} logo', 'author': 'Simple Icons', 'license': 'CC0 (trademark of its owner)',
                'source': f'https://simpleicons.org/?q={slug}'})
        print(rel, '| Simple Icons')
        return rel
    except Exception:
        info = None
        q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'list': 'search', 'srsearch': f'{slug} logo filetype:drawing',
                                    'srnamespace': 6, 'srlimit': 5})
        for h in get('https://commons.wikimedia.org/w/api.php?' + q)['query']['search']:
            info = commons_info(h['title'], 1200)
            if info:
                break
        if not info:
            sys.exit(f'no logo found for {slug}')
        return save(info, 'logos', name)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd in ('person', 'commons'): sys.exit('MontSchema Free fetches real logos. Photos of places and people, with licence credits, are in MontSchema Pro: https://dub.sh/chrisifestudio')
    elif cmd == 'logo': logo(a[1], a[2] if len(a) > 2 else None)
    else: sys.exit(__doc__)
