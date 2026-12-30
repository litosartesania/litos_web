#!/usr/bin/env python3
"""Check prices in the actual artifact. Works offline, including with edited decimal amounts."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from sync_prices import validated

site = Path(__file__).resolve().parents[1] / '_site'
prices = json.loads(os.environ['LITOS_PRICES'])
validated(prices)


def amount(text, key):
    clean = ' '.join(text.split()).replace('.', '')
    if key == 'mesa-auxiliar-piedra-metal':
        assert clean.startswith('Desde '), clean
        clean = clean[6:]
    if key.startswith('panel__'):
        assert clean.endswith(' / m²'), clean
        clean = clean[:-5]
    euros, rest = divmod(prices[key], 100)
    expected = str(euros) + (f',{rest:02d}' if rest else '') + ' €'
    assert clean == expected, (key, clean, expected)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((site / 'mobiliario.html').as_uri(), wait_until='domcontentloaded')
    cards = page.locator('.piece-grid .piece-card[data-product]')
    assert cards.count() == 25
    result = {}
    for card in cards.all():
        product = card.get_attribute('data-product')
        variants = card.locator('[data-stone], [data-chess-variant]').all()
        single = product in ('mesa-auxiliar-piedra-metal', 'mesa-parchis-taracea-piedra')
        for variant in variants or [None]:
            if variant:
                variant.evaluate('el => el.click()')
            key = product if single else product + '__' + (
                variant.get_attribute('data-stone') or variant.get_attribute('data-chess-variant'))
            result[key] = card.locator('.piece-amount').inner_text()
            amount(result[key], key)
        card.locator('.product-open').first.evaluate('el => el.click()')
        assert page.locator('.detail-copy a').count()==0
        assert page.locator('#detail-index').inner_text()==card.get_attribute('data-category')
        amount(page.locator('#detail-price').inner_text(), key)
        if product=='ajedrez-marmol':
            for option in ('negro','verde','rojo'):
                variant='blanco-'+option
                page.locator(f'.detail-stage [data-chess-variant="{variant}"]').evaluate('el => el.click()')
                amount(page.locator('#detail-price').inner_text(),product+'__'+variant)
        page.locator('.detail-close').evaluate('el => el.click()')
    page.goto((site / 'grabados.html').as_uri(), wait_until='domcontentloaded')
    assert not page.locator('.engraving-picture figcaption').count()
    for variant in page.locator('#paper-stones [data-stone]').all():
        key = 'pisapapeles__' + variant.get_attribute('data-stone')
        variant.evaluate('el => el.click()')
        result[key] = page.locator('#paper-price').inner_text()
        amount(result[key], key)
    assert result.keys() == prices.keys() and not errors, (set(prices) - set(result), errors)
    browser.close()
    print('PASS: 212 rendered prices, 25 product dialogs and nine paperweight variants')
