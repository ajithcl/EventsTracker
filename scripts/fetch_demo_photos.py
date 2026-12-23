"""Download topical, freely licensed demo photos from Wikimedia Commons into demo_assets/.

Run once (needs internet):  venv/bin/python scripts/fetch_demo_photos.py
Writes demo_assets/<collection>/NN.jpg, plus demo_assets/CREDITS.txt and manifest.json.
`manage.py seed_demo` uses these files when present and works offline afterwards.
"""
import io
import json
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / 'demo_assets'
API = 'https://commons.wikimedia.org/w/api.php'
HEADERS = {'User-Agent': 'EventsTrackerDemoPhotoFetcher/1.0 (local demo seeding script)'}
PER_QUERY = 2

QUERIES = {
    'emma': ['child riding bicycle', 'girl birthday party cake', 'toddler walking', 'children science fair', 'girls dance performance stage', 'child swimming pool'],
    'max': ['golden retriever puppy', 'golden retriever beach', 'golden retriever portrait', 'dog birthday'],
    'luna': ['tabby cat sitting', 'cat scratching post', 'cat on bookshelf', 'cat sleeping'],
    'civic': ['Honda Civic', 'car tyre change', 'car battery', 'car driving coast road'],
    'garden': ['raised bed vegetable garden', 'vegetable garden harvest', 'tomatoes growing garden', 'lemon tree in pot', 'compost bin'],
    'kitchen': ['kitchen renovation', 'modern kitchen white cabinets', 'kitchen under construction', 'new kitchen interior'],
    'japan': ['Tokyo street night', 'Kyoto bamboo grove', 'Nikko Toshogu', 'Osaka takoyaki', 'Shinkansen train'],
    'fitness': ['gym dumbbells', '10K road race runners', 'jogging in park'],
    'grandpa': ['elderly man fishing', 'grandfather and grandchild', 'family dinner table', 'grandfather telling story'],
}
BAD = re.compile(r'\b(map|diagram|logo|icon|flag|svg|coat of arms|poster|drawing|painting|stamp)\b', re.I)


def get(params):
    for attempt in range(5):
        r = requests.get(API, params={**params, 'format': 'json'}, headers=HEADERS, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
        data = r.json()
        if 'error' in data:  # e.g. cirrussearch-too-busy: wait and retry
            time.sleep(4 * (attempt + 1))
            continue
        return data
    return {}


def strip(html):
    return re.sub(r'<[^>]+>', '', html or '').strip()


def search(query):
    data = get({
        'action': 'query', 'generator': 'search', 'gsrsearch': f'{query} filetype:bitmap', 'gsrnamespace': 6,
        'gsrlimit': 20, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': 1600,
    })
    pages = sorted(data.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
    for page in pages:
        info = (page.get('imageinfo') or [{}])[0]
        meta = info.get('extmetadata', {})
        if info.get('mime') != 'image/jpeg' or info.get('width', 0) < 1200 or info.get('height', 0) < 700:
            continue
        if BAD.search(page['title']) or not info.get('thumburl'):
            continue
        yield {
            'title': page['title'], 'url': info['thumburl'], 'page': info['descriptionurl'],
            'author': strip(meta.get('Artist', {}).get('value')) or 'Unknown',
            'license': strip(meta.get('LicenseShortName', {}).get('value')) or 'See page',
        }


def main():
    ROOT.mkdir(exist_ok=True)
    manifest, seen = {}, set()
    wanted = sys.argv[1:] or list(QUERIES)  # optionally limit to some collections
    for slug, queries in QUERIES.items():
        if slug not in wanted:
            continue
        folder = ROOT / slug
        folder.mkdir(exist_ok=True)
        manifest[slug] = []
        for query in queries:
            got = 0
            for hit in search(query):
                if hit['title'] in seen:
                    continue
                name = f'{len(manifest[slug]) + 1:02d}.jpg'
                if not (folder / name).exists():  # already downloaded: only record its credit
                    time.sleep(1)
                    resp = requests.get(hit['url'], headers=HEADERS, timeout=60)
                    if resp.status_code != 200:
                        continue
                    img = Image.open(io.BytesIO(resp.content)).convert('RGB')
                    img.thumbnail((1600, 1600))
                    img.save(folder / name, 'JPEG', quality=85, optimize=True)
                seen.add(hit['title'])
                manifest[slug].append({'file': f'{slug}/{name}', 'query': query, **hit})
                got += 1
                print(f'{slug}/{name}  {hit["title"]}  [{hit["license"]}]', flush=True)
                if got >= PER_QUERY:
                    break
            time.sleep(1)
    old = ROOT / 'manifest.json'
    if old.exists():  # keep credits of collections not fetched in this run
        manifest = {**json.loads(old.read_text()), **manifest}
    old.write_text(json.dumps(manifest, indent=2))
    lines = ['Demo photos from Wikimedia Commons. Each is used under its own licence.\n']
    for items in manifest.values():
        for m in items:
            lines.append(f'{m["file"]}: {m["title"]} - {m["author"]} - {m["license"]} - {m["page"]}')
    (ROOT / 'CREDITS.txt').write_text('\n'.join(lines) + '\n')
    print(f'\nDone: {sum(len(v) for v in manifest.values())} photos')


if __name__ == '__main__':
    sys.exit(main())
