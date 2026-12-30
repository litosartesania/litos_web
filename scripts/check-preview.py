#!/usr/bin/env python3
"""Validate portable standalone and multi-page preview, without dependencies or network."""
from pathlib import Path
from html.parser import HTMLParser
import sys

root = Path(sys.argv[1] if len(sys.argv)>1 else 'preview')
standalone = root/'LITOS_PREVISUALIZACION_AUTONOMA.html'
assert standalone.is_file(), 'standalone preview missing'
assert 100_000 < standalone.stat().st_size < 4_000_000, 'unexpected standalone size'

class Inspector(HTMLParser):
 def __init__(self):
  super().__init__(); self.views=[];self.external=[];self.forms=[];self.images=0;self.styles=0;self.scripts=0;self.routes=set()
 def handle_starttag(self, tag, attrs):
  a=dict(attrs)
  if 'data-view' in a:self.views.append(a['data-view'])
  if tag=='form':self.forms.append(a)
  if tag=='img':
   self.images+=1
   if not a.get('src','').startswith('data:image/'):self.external.append((tag,a.get('src')))
  if tag=='script':
   if a.get('src'):self.external.append((tag,a['src']))
   else:self.scripts+=1
  if tag=='link' and a.get('rel') in ('stylesheet','preload'):self.external.append((tag,a.get('href')))
  if tag in ('iframe','source','video','audio') and a.get('src'):self.external.append((tag,a.get('src')))
  if tag=='style':self.styles+=1
  if tag=='a' and a.get('href') in ('index.html','funerario.html','mobiliario.html','aviso-legal.html','privacidad.html'):self.routes.add(a['href'])

html=standalone.read_text(encoding='utf-8')
p=Inspector();p.feed(html)
assert p.views==['inicio','funerario','mobiliario','aviso-legal','privacidad'],p.views
assert p.images>=5 and p.styles>=1 and p.scripts>=1
assert not p.external,p.external
assert len(p.forms)==3 and all('data-litos-contact' in f and not f.get('action') for f in p.forms), 'only three local contact forms allowed'
assert html.count('type="submit" disabled')==3 and html.count('id="contact-form"')==3
assert p.routes=={'index.html','funerario.html','mobiliario.html','aviso-legal.html','privacidad.html'},p.routes
assert 'name="robots" content="noindex,nofollow"' in html
# The catalog's inline JavaScript contains literal image-path templates, not loaded resources.
# Inspector above validates actual img/script tags and refuses any remote or relative src.
assert 'window.LITOS_CATALOG_INFO' in html, 'interactive catalog code must be embedded'
for page in ('index.html','funerario.html','mobiliario.html','grabados.html'):
 content=(root/page).read_text()
 local=Inspector();local.feed(content)
 assert len(local.forms)==1 and not local.forms[0].get('action') and 'inert' in local.forms[0],page
 assert 'data-litos-contact-preview' in local.forms[0] and 'type="submit" disabled' in content,page
gallery=root/'LITOS_BIBLIOTECA_FUNERARIA_FASE2.html'
assert gallery.is_file(), 'phase 2 gallery missing'
gp=Inspector();gp.feed(gallery.read_text(encoding='utf-8'))
assert gp.images==16 and not gp.external and not gp.forms, '15 generic review vectors plus main preview, offline'
assert gp.scripts==1 and gp.styles>=1, 'interactive embedded compare gallery'
gallery_html=gallery.read_text(encoding='utf-8')
assert 'id="hero-motif"' in gallery_html and 'class="stone-choices"' in gallery_html
assert all(('data-stone="'+v+'"') in gallery_html for v in ('sudafrica','macael','quintana'))
assert 'data:image/webp;base64,' in gallery_html and 'noindex,nofollow' in gallery_html
review=root/'LITOS_REVISION_CRUCES_6.html'
assert review.is_file(), 'interactive six-cross preview missing'
rp=Inspector();rp.feed(review.read_text(encoding='utf-8'))
assert rp.styles>=1 and rp.scripts>=5 and not rp.external and not rp.forms
assert 'id="review-only-notice"' in review.read_text(encoding='utf-8')
assert 'noindex,nofollow' in review.read_text(encoding='utf-8')

local=root/'LITOS_REVISION_FIGURATIVOS_LOCALES.html'
assert local.is_file(), 'offline PNG/WebP tester missing'
lp=Inspector();lp.feed(local.read_text(encoding='utf-8'))
assert lp.styles>=1 and lp.scripts>=5 and not lp.external and not lp.forms
assert 'id=\\"litos-local-upload\\"' in local.read_text(encoding='utf-8') or 'id="litos-local-upload"' in local.read_text(encoding='utf-8')
assert 'noindex,nofollow' in local.read_text(encoding='utf-8')
print('PASS: portable five-view preview is self-contained, images embedded and commercial forms disabled and no network action')
