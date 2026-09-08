#!/usr/bin/env python3
# Regenerate web/ — the browser-facing mirror of the leather catalogs.
#
# Why this exists: the web version of Leathercraft CAD runs in a browser,
# and neither coffee-craft.net/leathercraft_cad/versions nor GitHub
# Release assets send CORS headers, so a browser cannot fetch them.
# raw.githubusercontent.com DOES send `Access-Control-Allow-Origin: *`,
# so tree copies under web/ (plus web/index.json) are what web clients
# sync from.
#
# Release flow: publish the .lcc_ctlg files as Release assets and update
# the catalogv4 lines in the versions index as usual, then run
#   python3 tools/publish_web_mirror.py
# and commit/push web/. The script reads the same versions index the
# desktop app uses, downloads the current containers, and rewrites
# web/index.json — so web/ can never disagree with the official index.
import json, hashlib, zipfile, os, io, urllib.request, re, sys

VERSIONS_URL = 'https://coffee-craft.net/leathercraft_cad/versions'
RAW_BASE = 'https://raw.githubusercontent.com/LuthierLeather/leathercraft-cad-catalogs/main/web/'
WEBDIR = os.path.join(os.path.dirname(__file__), '..', 'web')

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'lcad-catalog-publish'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

text = fetch(VERSIONS_URL).decode('utf-8', 'replace')
entries = []
for line in text.splitlines():
    m = re.match(r'catalogv4,(\{[0-9A-Fa-f-]+\}),(\d+),(\S+)', line.strip())
    if m:
        entries.append({'guid': m.group(1), 'ver': int(m.group(2)), 'url': m.group(3)})
if not entries:
    sys.exit('no catalogv4 entries found in the versions index')

os.makedirs(WEBDIR, exist_ok=True)
kept = {'index.json'}
out = []
for ent in entries:
    fname = os.path.basename(ent['url'])
    path = os.path.join(WEBDIR, fname)
    if os.path.exists(path):
        data = open(path, 'rb').read()
        print(f'  keeping: {fname} (v{ent["ver"]})')
    else:
        print(f'  downloading: {fname} (v{ent["ver"]}) ...')
        data = fetch(ent['url'])
        open(path, 'wb').write(data)
    kept.add(fname)
    z = zipfile.ZipFile(io.BytesIO(data))
    cat = json.loads(z.read('catalog.json'))
    shop = cat['shop']
    n = 0
    def walk(items):
        global n
        for it in items:
            if it.get('Category') == 'Leather' and it.get('img'):
                n += 1
            walk(it.get('Items', []))
    walk(shop['Items'])
    out.append({
        'file': fname,
        'name': shop['Name'],
        'guid': shop['GUID'],
        'officialVer': ent['ver'],
        'url': RAW_BASE + fname,
        'hash': hashlib.sha1(data).hexdigest(),
        'size': len(data),
        'leathers': n,
        'format': cat['meta']['format'],
    })

for fn in os.listdir(WEBDIR):
    if fn.endswith('.lcc_ctlg') and fn not in kept:
        os.remove(os.path.join(WEBDIR, fn))
        print(f'  removed stale: {fn}')

json.dump({'version': 2, 'source': VERSIONS_URL, 'catalogs': out},
          open(os.path.join(WEBDIR, 'index.json'), 'w'), ensure_ascii=False, indent=1)
print(f'web/index.json: {len(out)} catalogs, {sum(c["leathers"] for c in out)} leathers')
