#!/usr/bin/env python3
"""Read just the published two-column price feed. Never fetch the editing document."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
FEED = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQvxUGh6URzZtLXiNBmcTo7DM_ZNonEAY-U6ea7xjlpx6oN0XETiHWIcgWOB4vtbB9D_syTt4bM5l4O/pub?gid=915040405&single=true&output=csv'
LIVE = 'https://litosartesania.github.io/litos_web/muestras.js'
PREVIEW = re.compile(r'const priceCents = Object\.freeze\(/\* preview \*/(\{[^\n]*?\})\);')
LIMIT = 65536


def product_keys():
    """Only combinations supported by the actual website may enter the public bundle."""
    products = (ROOT / 'catalogo-precios.js').read_text(encoding='utf-8')
    samples = (ROOT / 'muestras.js').read_text(encoding='utf-8')
    rows = json.loads(re.search(r'const products=(.*);', products)[1])
    stones = json.loads(re.search(r'const materials = (\[.*?\n  \]);', samples, re.S)[1])
    single = {'mesa-parchis-taracea-piedra', 'mesa-auxiliar-piedra-metal'}
    other = {p[0] for p in rows} - single - {'ajedrez-marmol'}
    result = single | {'ajedrez-marmol__blanco-' + c for c in ('negro', 'verde', 'rojo')}
    result.update(p + '__' + m[0] for p in other | {'pisapapeles'} for m in stones)
    if len(result) != 419 or not all(re.fullmatch('[a-z0-9_-]+', k) for k in result):
        raise ValueError('Review the catalog and price sheet together')
    return result


def validated(prices):
    if not isinstance(prices, dict) or set(prices) != product_keys():
        raise ValueError('The price list is incomplete or contains unknown products')
    if not all(type(c) is int and 1 <= c <= 99999999 for c in prices.values()):
        raise ValueError('Invalid cent amounts')
    return json.dumps(prices, separators=(',', ':'), sort_keys=True)


def parse(text):
    rows = csv.reader(io.StringIO(text), strict=True)
    if next(rows, []) != ['codigo', 'centimos']:
        raise ValueError('Expected only codigo,centimos')
    result = {}
    for i, row in enumerate(rows, start=2):
        if len(row) != 2 or row[0] in result or not re.fullmatch('[1-9][0-9]{0,7}', row[1]):
            raise ValueError('Invalid or duplicate price in Web row %d' % i)
        result[row[0]] = int(row[1])
    return validated(result)


def read_url(url):
    for attempt in range(3):
        try:
            request = Request(url, headers={'Cache-Control': 'no-cache', 'User-Agent': 'LITOS-PriceSync/1.0'})
            with urlopen(request, timeout=22) as response:
                raw = response.read(LIMIT + 1)
                if len(raw) > LIMIT or response.status != 200:
                    raise ValueError('Unexpected response for prices')
                return raw.decode('utf-8-sig')
        except OSError:
            if attempt == 2:
                raise RuntimeError('Cannot read prices. Retaining last deployment') from None
            time.sleep(4 * (attempt + 1))


def code(data):
    return 'const priceCents = Object.freeze(' + data + ');'


def collect():
    data = parse(read_url(FEED))
    changed = True
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule':
        current = read_url(LIVE + '?prices=' + str(int(time.time())))
        changed = code(data) not in current
    print('Validated 419 prices. Deployment needed:', changed)
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
        print('changed=' + str(changed).lower(), file=output)
        print('prices=' + data, file=output)


def euros(cents):
    value, rest = divmod(cents, 100)
    return f'{value:,}'.replace(',', '.') + (f',{rest:02d}' if rest else '') + ' €'


def install(site, prices):
    """Only known IDs and integer cents are serialized. No CSV or spreadsheet URL is copied."""
    data = validated(prices)
    script = site / 'muestras.js'
    original = script.read_text(encoding='utf-8')
    if len(PREVIEW.findall(original)) != 1:
        raise ValueError('Build a clean site before applying prices')
    version = hashlib.sha256(data.encode()).hexdigest()[:16]
    for name in ('mobiliario.html', 'grabados.html'):
        path = site / name
        html = path.read_text(encoding='utf-8')
        marker = 'muestras.js?v=hoja-20261230-fichas'
        if html.count(marker) != 1:
            raise ValueError('Missing price cache key')
        html = html.replace(marker, marker + '-' + version)
        if name == 'mobiliario.html':
            # Six initial cards are also visible without JavaScript.
            fallback = ('mesa-comedor-oval', 'mesa-centro-mon', 'consola-esc',
                        'banco-esc', 'lavabo-ped', 'mesa-aux-ped')
            amounts = iter(euros(prices[k+'__travertino']) for k in fallback)
            html, count = re.subn(r'(<strong class="piece-amount">)[^<]*(</strong>)',
                                  lambda m: m[1]+next(amounts)+m[2], html)
            if count != len(fallback):
                raise ValueError('Check the static furniture cards')
        path.write_text(html, encoding='utf-8')
    script.write_text(PREVIEW.sub(code(data), original), encoding='utf-8')
    print('Installed 419 verified prices. Version', version)


if __name__ == '__main__':
    if sys.argv[1:] == ['collect']:
        collect()
    elif sys.argv[1:] == ['install']:
        install(ROOT / '_site', json.loads(os.environ['LITOS_PRICES']))
    else:
        sys.exit('Usage: sync_prices.py collect|install')
