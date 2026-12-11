"""Build data/world-observatories.json: every research observatory and research station on Wikidata that has
coordinates: optical and radio telescopes, solar, neutrino and gamma-ray observatories, magnetic, seismic and weather
observatories, field stations, and the bases of Antarctica and the Arctic.

    python3 tools/world_observatories.py [out]

Places are items that are an instance of one of the ROOTS classes or a direct subclass of one. Roots are found by
English label, so no class id is hard-coded; only direct subclasses are taken, because full trees run into every
weather station and lookout tower. Planetariums and public observatories are left to the Wall of Science Centres.
Wikidata is CC0. Runs weekly in GitHub Actions (.github/workflows/world-observatories.yml); the sandbox this was
written in could not reach Wikidata, so the first run there is the first real test.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date

# Closed, or no longer a place you can visit, though Wikidata does not say so yet (Om, 2026-12-10). Same list in all four walls.
CLOSED = {'Q7433553',    # Science Gallery Dublin, closed 2022
          'Q124618436'}  # Science Gallery Atlanta, now pop-ups only, no gallery

UA = {'User-Agent': 'wall-of-observatories-data/1.0 (open data project)', 'Accept': 'application/sparql-results+json'}
ROOTS = ['observatory', 'astronomical observatory', 'radio observatory', 'radio telescope', 'solar observatory', 'neutrino observatory',
         'geophysical observatory', 'magnetic observatory', 'meteorological observatory', 'seismological observatory', 'underground laboratory',
         'research station', 'Antarctic research station', 'Arctic research station', 'field station', 'biological station', 'marine research station']
# Class labels left out: the Wall of Science Centres maps planetariums and public observatories; the rest are too many or not research places.
SKIP = r'planetari|public observatory|weather station|lookout|observation tower|watchtower|bird hide|space telescope|space observatory|satellite'
# Order matters: first match wins.
KINDS = [('particle', r'neutrino|particle|cosmic.ray|gamma|cherenkov|underground lab|gravitational'),
         ('radio', r'radio|interferomet|millimet'),
         ('solar', r'solar|\bsun'),
         ('polar', r'antarctic|arctic|polar'),
         ('earth', r'geophys|magnet|seism|meteorolog|atmospher|ocean|marine|tide|geodetic|volcan|climate'),
         ('field', r'research station|field station|biological station|research base|bird observatory|ecolog'),
         ('optical', r'astronom|optical|infrared|telescope')]


def polar(lat):
    return lat <= -60 or lat >= 66.5


def sparql(query, tries=6):
    for attempt in range(tries):
        try:
            body = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', urllib.parse.urlencode({'query': query}).encode(), UA), timeout=120).read()
            return json.loads(body)['results']['bindings']
        except urllib.error.HTTPError as error:
            if error.code in (400, 500):  # 500 is usually a query timeout: the caller splits the batch
                raise
            print('retry', error, file=sys.stderr)
        except Exception as error:  # 429s, resets and client timeouts: back off
            print('retry', error, file=sys.stderr)
        time.sleep(10 * (attempt + 1))
    raise SystemExit('Wikidata did not answer')


def qid(uri):
    return uri.rsplit('/', 1)[1]


def kind_of(label):
    for kind, pattern in KINDS:
        if re.search(pattern, label or '', re.I):
            return kind
    return 'observatory'


def fetch(batch, classes, seen):
    """One query for a batch of classes; on a server timeout, split the batch in two and try each half."""
    try:
        rows = sparql(f'''SELECT ?a ?aLabel ?c ?coord ?countryLabel WHERE {{ VALUES ?c {{ {' '.join('wd:' + c for c in batch)} }}
          ?a wdt:P31 ?c ; wdt:P625 ?coord . FILTER NOT EXISTS {{ ?a wdt:P576|wdt:P3999 [] }} OPTIONAL {{ ?a wdt:P17 ?country }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul,fr,es,de,it,pt,ru,ja,zh,hi". }} }}''')
    except urllib.error.HTTPError:
        if len(batch) == 1:
            print('gave up on', batch[0], file=sys.stderr); return
        half = len(batch) // 2
        fetch(batch[:half], classes, seen); fetch(batch[half:], classes, seen); return
    for b in rows:
        point = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', b['coord']['value'])
        key = qid(b['a']['value'])
        name = b.get('aLabel', {}).get('value', key)
        if not point or key in seen or key in CLOSED or re.fullmatch(r'Q\d+', name):
            continue
        # 3 decimals is about 100 m, plenty for a world map, and keeps the file small.
        lat, kind = float(point[2]), kind_of(classes.get(qid(b['c']['value']), ''))
        if kind in ('field', 'observatory') and polar(lat):
            kind = 'polar'  # stations in Antarctica and the Arctic are often filed as plain "research station"
        seen[key] = [name, round(lat, 3), round(float(point[1]), 3), b.get('countryLabel', {}).get('value', ''), key, kind]
    time.sleep(0.5)


def main(out):
    labels = ' '.join(f'"{l}"@en' for l in ROOTS)
    found = sparql(f'''SELECT DISTINCT ?c ?cLabel WHERE {{ VALUES ?l {{ {labels} }} ?root rdfs:label ?l ; wdt:P279 [] . ?c wdt:P279? ?root .
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}''')
    classes = {qid(b['c']['value']): b.get('cLabel', {}).get('value', '') for b in found if not re.search(SKIP, b.get('cLabel', {}).get('value', ''), re.I)}
    assert any('astronomical observatory' == l for l in classes.values()), 'astronomical observatory class not found by label'
    seen = {}
    # Specific classes first, so a place that is both "radio telescope" and "observatory" gets the more useful kind.
    order = sorted(classes, key=lambda c: [k for k, _ in KINDS].index(kind_of(classes[c])) if kind_of(classes[c]) != 'observatory' else 9)
    for i in range(0, len(order), 40):
        fetch(order[i:i + 40], classes, seen)
    assert len(seen) > 800, f'only {len(seen)} places: refusing to overwrite'
    json.dump({'source': 'Wikidata (CC0)', 'retrieved': date.today().isoformat(), 'count': len(seen), 'fields': ['name', 'lat', 'lon', 'country', 'wikidata', 'kind'],
               'observatories': sorted(seen.values())}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(seen), 'places from', len(classes), 'classes')


if __name__ == '__main__':
    assert [kind_of(x) for x in ('neutrino observatory', 'radio telescope', 'solar observatory', 'Antarctic research station', 'magnetic observatory', 'field station', 'astronomical observatory', 'observatory')] == ['particle', 'radio', 'solar', 'polar', 'earth', 'field', 'optical', 'observatory']
    assert polar(-77.8) and polar(78.9) and not polar(19.8)
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/world-observatories.json')
