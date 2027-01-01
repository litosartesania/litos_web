#!/usr/bin/env python3
"""Offline browser QA for LITOS public pages. Requires local Playwright and Chromium."""
from pathlib import Path
from urllib.parse import parse_qs
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
site=root/'_site'
cross_prices={'calacatta': 990, 'caliza': 550, 'carrara': 730, 'cuarcita': 560, 'granito': 590, 'macael': 670, 'marquina': 740, 'travertino': 600, 'verde-alpi': 1090}
paper_prices={'travertino':45,'caliza':41,'macael':50,'carrara':55,'marquina':56,'granito':44,'cuarcita':42,'calacatta':74,'verde-alpi':82}
chess_prices={'blanco-negro': 990, 'blanco-rojo': 980, 'blanco-verde': 1050}
def check_amount(locator,euros):
 amount=' '.join(locator.inner_text().split()).replace('.','')
 assert amount==f'{euros} €',(amount,euros)
with sync_playwright() as app:
 browser=app.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--allow-file-access-from-files'])
 for width,height in [(390,844),(820,1180),(1440,900)]:
  for file in ['index.html','funerario.html','mobiliario.html','grabados.html','teselas.html','aviso-legal.html','privacidad.html']:
   page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
   errors=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto((site/file).resolve().as_uri(),wait_until='domcontentloaded')
   for image in page.locator('img').all():image.evaluate('(x)=>x.loading="eager"')
   page.wait_for_function("() => [...document.images].every(im => im.complete && im.naturalWidth > 0)", timeout=15000)
   sizes=page.evaluate('''() => ({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,images:[...document.images].every(x=>x.complete&&x.naturalWidth>0)})''')
   assert sizes['scroll']<=sizes['width']+1 and sizes['images'],(file,width,sizes)
   assert not errors,(file,width,errors)
   # All public pages must share the SAME global LITOS header.
   header=page.locator('header.site-header')
   expected_links=['index.html','mobiliario.html','grabados.html','teselas.html','funerario.html']
   assert header.locator('.desktop-nav a').evaluate_all('(els)=>els.map(x=>x.getAttribute("href"))')==expected_links,(file,'desktop nav')
   assert page.locator('.mobile-menu a').evaluate_all('(els)=>els.map(x=>x.getAttribute("href"))')==expected_links,(file,'mobile nav')
   assert header.locator('a.wordmark[href="index.html"]').count()==1
   assert page.get_by_role('link',name='Ver modelos',exact=True).count()==0,(file,width,'obsolete Ver modelos button')
   selected={'index.html':'index.html','funerario.html':'funerario.html','mobiliario.html':'mobiliario.html','grabados.html':'grabados.html','teselas.html':'teselas.html'}.get(file)
   marked=header.locator('.desktop-nav a[aria-current="page"]').evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))')
   assert marked==([selected] if selected else []),(file,'current page',marked)
   assert header.evaluate('(e)=>getComputedStyle(e).position')=='sticky',(file,'sticky header')
   assert header.evaluate('(e)=>getComputedStyle(e).backgroundColor')!='rgba(0, 0, 0, 0)'
   sections={'mobiliario.html':8,'grabados.html':3,'teselas.html':5,'funerario.html':8}
   submenu=page.locator('.section-nav')
   assert submenu.count()==int(file in sections)
   if file in sections:
    assert submenu.locator('.section-links :is(button,a)').count()==sections[file]
    assert submenu.is_visible() and submenu.bounding_box()['height']<=52
    assert submenu.evaluate('(el)=>getComputedStyle(el).position')=='sticky'
   page.evaluate('window.scrollTo(0,720)')
   page.wait_for_timeout(90)
   assert abs(header.bounding_box()['y'])<=2,(file,width,'floating header',header.bounding_box())
   if file in sections:
    assert abs(header.bounding_box()['height']-submenu.bounding_box()['y'])<2,(file,width,'section navigation')
   page.evaluate('window.scrollTo(0,0)')
   if width<=1080:
    page.locator('.menu-button').click()
    if file in sections:assert submenu.evaluate('(el)=>el.inert')
    assert page.locator('.mobile-menu').is_visible()
    assert page.locator('.mobile-menu a[href="index.html"]').is_visible()
    assert page.locator('.mobile-menu a[href="mobiliario.html"]').is_visible()
    assert page.locator('.mobile-menu a[href="grabados.html"]').is_visible()
    assert page.locator('.mobile-menu a[href="teselas.html"]').is_visible()
    page.keyboard.press('Escape')
    assert not page.locator('.mobile-menu').is_visible()
    if file in sections:assert not submenu.evaluate('(el)=>el.inert')
   if file=='index.html':
    assert page.locator('#hero-title').inner_text()=='Productos en piedra natural'
    assert page.locator('.landing-heading').count()==0
    assert page.locator('a.path[href="funerario.html"]').count()==1
    assert page.locator('a.path[href="mobiliario.html"]').count()==1
    assert page.locator('a.path[href="grabados.html"]').count()==1
    assert page.locator('a.path[href="teselas.html"]').count()==1
    assert page.locator('.hero-actions').count()==0
    assert page.locator('.landing-choices .paths > a.path').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))')==['mobiliario.html','grabados.html','teselas.html','funerario.html'],(width,'landing category order')
    hero_box=page.locator('.hero').bounding_box()
    assert hero_box['height']<=570,(width,hero_box)
    assert page.locator('.landing-choices').bounding_box()['y']-hero_box['y']-hero_box['height']<=2
    assert page.locator('form').count()==1
   elif file in ('funerario.html','mobiliario.html'):
    if file=='funerario.html':
     assert page.locator('.catalog-grid, .catalog-card, .catalog-price').count()==0
     assert page.locator('.catalog-funerary + #contacto').count()==1
     assert page.locator('#memorial-workbench').count()==1
     assert page.locator('.memorial-motif-section').count()==6
     assert page.locator('#memorial-gallery-category').count()==0
     assert page.locator('#memorial-model option').count()==10
     assert page.locator('#memorial-stone option').count()==8
     assert page.locator('#memorial-type option').count()==10
     page.wait_for_selector('#memorial-workbench[data-ready="true"]',state='attached')
     submenu.locator('[data-family="columbario"]').click()
     assert page.locator('#memorial-filter-type').input_value()=='columbario'
     assert page.locator('.memorial-case-card').count()==1
     submenu.locator('#memorial-explore').click()
     assert page.locator('.memorial-case-card').count()==18
     page.locator('#memorial-create').click()
     travertino=page.locator('#memorial-swatches button[data-stone="travertino"]')
     travertino.click()
     page.wait_for_selector('#memorial-slab[data-stone="travertino"][data-finish="oscuro"]')
     assert travertino.get_attribute('aria-pressed')=='true'
     assert page.locator('#memorial-stone option:checked').inner_text()=='Travertino'
     assert 'Travertino' in page.locator('#memorial-caption').inner_text()
     page.locator('.memorial-controls details').evaluate_all('(els)=>els.forEach(e=>e.open=true)')
     page.locator('#memorial-model').select_option('columbario')
     page.locator('#memorial-stone').select_option('macael')
     page.locator('#memorial-type').select_option('inglesa')
     page.locator('#memorial-finish').select_option('relieve')
     page.locator('#memorial-gallery-flores .memorial-motif[data-item-id="olivo"]').click()
     page.locator('details').nth(3).evaluate('(e)=>e.open=true')
     page.locator('#memorial-text').fill('SIEMPRE EN NUESTRA MEMORIA')
     page.wait_for_function("()=>document.querySelector('#memorial-slab')?.dataset.type==='inglesa'")
     assert page.locator('#memorial-slab').get_attribute('data-model')=='columbario'
     assert page.locator('#memorial-slab').get_attribute('data-stone')=='macael'
     page.wait_for_function("""()=>document.querySelector('[data-field="name"]')?.textContent.replace(/\s/g,'')==='SIEMPREENNUESTRAMEMORIA'""")
     assert page.locator('[data-ornament="simbolos:olivo"]').count()==1
     page.locator('#memorial-text').fill('<img src=x onerror=alert(1)>')
     assert page.locator('#memorial-rendered img').count()==0
     assert page.locator('form').count()==1
    else:
     assert page.locator('.catalog-guide, .catalog-note').count()==0
     def pick(model,stone):
      card=page.locator(f'.piece-grid [data-product="{model}"]')
      sample=card.locator(f'.stone-sample[data-stone="{stone}"]')
      sample.click()
      assert sample.get_attribute('aria-checked')=='true' and not page.locator('#product-dialog').is_visible()
     assert page.locator('.piece-card').count()==48
     assert page.locator('.piece-photos img').count()==0
     assert page.locator('.piece-amount').count()==48
     # Product 24: user-approved chess images and three synchronized variants.
     chess=page.locator('.piece-grid [data-product="ajedrez-marmol"]')
     assert chess.count()==1 and chess.locator('.chess-variant').count()==3
     for name,price in chess_prices.items():
      chess.locator(f'[data-chess-variant="{name}"]').click()
      check_amount(chess.locator('.piece-amount'),price)
      im=chess.locator('.chess-figure img')
      im.evaluate('(el)=>el.decode()')
      assert im.get_attribute('src')==f'assets/catalogo/conceptos/20261108/ajedrez-{name}.webp'
      assert im.evaluate('(el)=>[el.naturalWidth,el.naturalHeight]')==[1536,1024]
      assert chess.locator(f'[data-chess-variant="{name}"]').get_attribute('aria-pressed')=='true'
     chess.locator('[data-chess-variant="blanco-negro"]').click()
     chess.locator('.product-open').click()
     assert page.locator('.product-dialog').is_visible()
     assert page.locator('.detail-material-row').is_hidden()
     check_amount(page.locator('#detail-price'),chess_prices['blanco-negro'])
     assert page.locator('.detail-copy a').count()==0
     for name in ('blanco-rojo','blanco-verde'):
      page.locator(f'.detail-stage [data-chess-variant="{name}"]').click()
      check_amount(page.locator('#detail-price'),chess_prices[name])
      check_amount(chess.locator('.piece-amount'),chess_prices[name])
      assert chess.locator('.card-material').inner_text() in page.locator('#detail-variant').inner_text()
     assert page.locator('.detail-stage .chess-figure img').get_attribute('src').endswith('ajedrez-blanco-verde.webp')
     assert chess.locator('[data-chess-variant="blanco-verde"]').get_attribute('aria-pressed')=='true'
     page.locator('.detail-close').click()
     # Product 25 has its own conceptual photo and a base estimate independent of stone indices.
     stone_metal=page.locator('.piece-grid [data-product="mesa-auxiliar-piedra-metal"]')
     assert stone_metal.count()==1
     photo=stone_metal.locator('.special-concept-figure img')
     photo.evaluate('(im)=>{im.loading="eager"}')
     photo.evaluate('(im)=>im.decode()')
     assert photo.get_attribute('src')=='assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__travertino.webp'
     assert photo.evaluate('(im)=>Math.min(im.naturalWidth,im.naturalHeight)>=1024')
     assert photo.evaluate('(im)=>getComputedStyle(im).objectFit')=='contain'
     assert ' '.join(stone_metal.locator('.piece-amount').inner_text().split())=='Desde 395 €'
     assert stone_metal.locator('.piece-comparison a').count()==0
     assert 'conceptual' in stone_metal.locator('figcaption').inner_text().lower()
     for model,wh in (('mesa-parchis-taracea-piedra',(1122,1402)),):
      image=page.locator(f'[data-product="{model}"] .special-concept-figure img')
      assert image.count()==1
      assert image.get_attribute('src')=='assets/catalogo/conceptos/20261108/'+model+'.png'
      image.evaluate('(im)=>{im.loading="eager"}')
      image.evaluate('(im)=>im.decode()')
      assert image.evaluate('(im)=>[im.naturalWidth,im.naturalHeight]')==list(wh)
      assert image.evaluate('(im)=>getComputedStyle(im).objectFit')=='contain'
      parchis=page.locator('#mesa-parchis-taracea-piedra')
      check_amount(parchis.locator('.piece-amount'),4500)
      assert 'aprox.' not in parchis.locator('.model-base').inner_text()
      parchis.locator('.product-open').click()
      check_amount(page.locator('#detail-price'),4500)
      assert page.locator('#detail-variant').is_hidden()
      assert page.locator('.detail-copy a').count()==0
      page.locator('.detail-close').click()
      assert page.locator(f'[data-product="{model}"] .piece-comparison a').count()==0
     # Product 22: image must change for every stone; no tinting or stale travertine.
     cross=page.locator('.piece-grid [data-product="mesa-auxiliar-base-cruzada"]')
     assert cross.count()==1
     check_amount(cross.locator('.piece-amount'),cross_prices['travertino'])
     card_img=cross.locator('.cross-base-figure img')
     assert card_img.get_attribute('src')=='assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__travertino.webp'
     for stone in ('caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('mesa-auxiliar-base-cruzada',stone)
      check_amount(cross.locator('.piece-amount'),cross_prices[stone])
      check_amount(parchis.locator('.piece-amount'),4500)
      check_amount(chess.locator('.piece-amount'),chess_prices['blanco-verde'])
      image=cross.locator('.cross-base-figure img')
      expected='assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__'+stone+'.webp'
      assert image.get_attribute('src')==expected,(width,stone,image.get_attribute('src'))
      image.evaluate('(im)=>{im.loading="eager"}')
      image.evaluate('(im)=>im.decode()')
      assert image.evaluate('(im)=>[im.naturalWidth,im.naturalHeight]')==[1254,1254],(width,stone,'cross-base dimensions')
      assert image.evaluate('(im)=>getComputedStyle(im).filter')=='none'
     pick('mesa-auxiliar-base-cruzada','travertino')
     assert card_img.get_attribute('src')=='assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__travertino.webp'
     assert cross.locator('.stone-sample').count()==9
     assert page.evaluate('window.LITOS_CATALOG_INFO.materials')==9
     assert cross.locator('[aria-checked="true"]').get_attribute('data-stone')=='travertino'
     before=page.locator('[data-product="mesa-comedor-oval"] .piece-amount').inner_text()
     pick('mesa-comedor-oval','calacatta')
     after=page.locator('[data-product="mesa-comedor-oval"] .piece-amount').inner_text()
     assert before!=after,(width,before,after)
     assert 'Calacatta' in page.locator('#mesa-comedor-oval .card-material').inner_text()
     pick('mesa-comedor-oval','granito')
     pick('mesa-aux-ped','granito')
     assert page.locator('#mesa-comedor-oval .card-material').inner_text().endswith('Granito gris')
     assert page.locator('.material-preview .material-placeholder').count()==0,(width,'granito must have no placeholders',page.locator('.material-preview .material-placeholder').count())
     assert page.locator('[data-product="mesa-aux-ped"] .material-variant-figure img').get_attribute('src')=='assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__granito.png'
     assert page.locator('.piece-grid .material-variant-figure img').count()==44,(width,'specific granite product pictures',page.locator('.piece-grid .material-variant-figure img').count())
     assert page.locator('.material-preview .piece-photos').count()==0
     assert page.locator('.concept-availability').count()==0
     assert page.locator('.concept-reference').count()==0
     assert page.locator('.material-placeholder').count()==0
     assert page.locator('.material-heading > p').count()==0
     original_images=page.locator('.material-preview img').evaluate_all('(nodes)=>nodes.map(n=>n.getAttribute("src"))')
     assert all(src.startswith('assets/catalogo/') or src.startswith('data:image/webp;') for src in original_images)
     granite_filter=page.locator('.material-variant-figure img').first.evaluate('(e)=>getComputedStyle(e).filter')
     assert granite_filter=='none',(width,granite_filter)
     granite_price=page.locator('[data-product="mesa-comedor-oval"] .piece-amount').inner_text()
     pick('mesa-comedor-oval','verde-alpi')
     green_price=page.locator('[data-product="mesa-comedor-oval"] .piece-amount').inner_text()
     green_filter=page.locator('.material-variant-figure img').first.evaluate('(e)=>getComputedStyle(e).filter')
     assert green_filter=='none',(width,green_filter)
     assert 'Verde Alpi' in page.locator('#mesa-comedor-oval .card-material').inner_text()
     assert green_price!=granite_price,(width,green_price,granite_price)
     assert page.locator('[data-product="macetero"] .material-variant-figure img').count()==1
     assert page.locator('.material-preview img').evaluate_all('(nodes)=>nodes.map(n=>n.getAttribute("src"))')!=original_images
     for model in ('consola-esc','banco-esc','mesa-comedor-oval','mesa-comedor-red','mesa-comedor-rect','mesa-centro-mon','mesa-centro-red'):
      pick(model,'verde-alpi')
      image=page.locator(f'[data-product="{model}"] .material-variant-figure img')
      assert image.get_attribute('src')==(f'assets/catalogo/revisiones/20261013/variantes/consola-esc__verde-alpi.png' if model=='consola-esc' else f'assets/catalogo/variantes/{model}__verde-alpi.png')
      image.evaluate('(el)=>{el.loading="eager"}')
      image.evaluate('(el)=>el.decode()')
      assert image.evaluate('(el)=>el.naturalWidth===1122&&el.naturalHeight===1402')
      assert image.evaluate('(el)=>getComputedStyle(el).filter')=='none'

     # Product 06 now has its nine distinct stone renderings, independently of drawings.
     for stone in ('caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('mesa-aux-ped',stone)
      new=page.locator('[data-product="mesa-aux-ped"] .material-variant-figure img')
      assert new.count()==1
      assert new.get_attribute('src')=='assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__'+stone+'.png'
      new.evaluate('(im)=>{im.loading="eager"}')
      new.evaluate('(im)=>im.decode()')
      assert new.evaluate('(im)=>im.naturalWidth===1122&&im.naturalHeight===1402')
      assert new.evaluate('(im)=>getComputedStyle(im).filter')=='none'
     # Ten newly selected products: correct material-specific graphics.
     for model in ('balda','banco-rect','consola-rect','cuenco','encimera-bano','encimera-cocina','lavabo-ped','lavabo-sobre','panel','peana'):
      pick(model,'granito')
      im=page.locator(f'[data-product="{model}"] .material-variant-figure img')
      assert im.count()==1 and im.get_attribute('src')==f'assets/catalogo/revisiones/20261015/lote-80-originales/{model}__granito.png'
      im.evaluate('(e)=>{e.loading="eager"}')
      im.evaluate('(e)=>e.decode()')
      assert im.evaluate('(e)=>e.naturalWidth>1000&&e.naturalHeight>1300')
     # Bandeja: 8 selected stone-specific originals, 7 at 1122x1402 and granite at 1086x1448.
     for stone in ('caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('bandeja',stone)
      image=page.locator('[data-product="bandeja"] .material-variant-figure img')
      assert image.count()==1 and image.get_attribute('src')==f'assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__{stone}.png'
      image.evaluate('(e)=>{e.loading="eager"}')
      image.evaluate('(e)=>e.decode()')
      assert image.evaluate('(e)=>e.naturalWidth===1086&&e.naturalHeight===1448' if stone=='granito' else '(e)=>e.naturalWidth===1122&&e.naturalHeight===1402')
      assert image.evaluate('(e)=>getComputedStyle(e).filter')=='none'
     # Final product Macetero: identical 1024x1536 originals in all eight stone variants.
     for stone in ('caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('macetero',stone)
      im=page.locator('[data-product="macetero"] .material-variant-figure img')
      assert im.count()==1 and im.get_attribute('src')==f'assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__{stone}.png'
      assert (im.get_attribute('width'),im.get_attribute('height'))==('1024','1536')
      im.evaluate('(e)=>{e.loading="eager"}')
      im.evaluate('(e)=>e.decode()')
      assert im.evaluate('(e)=>e.naturalWidth===1024&&e.naturalHeight===1536')
      assert im.evaluate('(e)=>getComputedStyle(e).filter')=='none'
      assert page.locator('.material-variant-figure img').count()==44 and page.locator('.material-placeholder').count()==0
     # Mesa auxiliar con baldas: all eight additional specific stone materials.
     assert page.evaluate('window.LITOS_CATALOG_INFO.approvedVariantImages')==414
     for stone in ('caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('mesa-aux-bal',stone)
      im=page.locator('[data-product="mesa-aux-bal"] .material-variant-figure img')
      assert im.count()==1 and im.get_attribute('src')=='assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__'+stone+'.png'
      im.evaluate('(x)=>{x.loading="eager"}')
      im.evaluate('(x)=>x.decode()')
      assert im.evaluate('(x)=>x.naturalWidth===1122&&x.naturalHeight===1402')
      assert im.evaluate('(x)=>getComputedStyle(x).filter')=='none'
     # New candidate previews: nine original material views remain untouched, seven added for travertine.
     for model in ('mesa-aux-ped','mesa-aux-bal','lavabo-ped','lavabo-sobre','bandeja','cuenco','balda'):
      pick(model,'travertino')
      image=page.locator(f'[data-product="{model}"] .material-variant-figure img')
      assert image.count()==1
      assert image.get_attribute('src')=='assets/catalogo/revisiones/20261013/travertino-seleccion/'+model+'__travertino.png'
      image.evaluate('(el)=>{el.loading="eager"}')
      image.evaluate('(el)=>el.decode()')
      assert image.evaluate('(el)=>el.naturalWidth===1122&&el.naturalHeight===1402')
     for model in ('consola-rect','banco-rect','encimera-bano','encimera-cocina','panel','peana','macetero'):
      pick(model,'travertino')
      image=page.locator(f'[data-product="{model}"] .material-variant-figure img')
      assert image.count()==1
      assert image.get_attribute('src')=='assets/catalogo/revisiones/20261013/travertino-extra-seleccion/'+model+'__travertino.png'
      image.evaluate('(el)=>{el.loading="eager"}')
      image.evaluate('(el)=>el.decode()')
      assert image.evaluate('(el)=>el.naturalWidth===1086&&el.naturalHeight===1448')
     assert page.locator('.material-variant-figure img').count()==44
     assert page.locator('.material-placeholder').count()==0
     # Nine new renderings must match the catalog material and never reuse outdated console art.
     for stone in ('travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'):
      pick('consola-esc',stone)
      console=page.locator('.piece-grid [data-product="consola-esc"] .material-variant-figure img')
      assert console.count()==1
      assert console.get_attribute('src')=='assets/catalogo/revisiones/20261013/variantes/consola-esc__'+stone+'.png'
      console.evaluate('(e)=>{e.loading="eager"}')
      console.evaluate('(e)=>e.decode()')
      assert console.evaluate('(e)=>e.naturalWidth===1122&&e.naturalHeight===1402')
     pick('mesa-comedor-oval','verde-alpi')
     assert page.locator('[data-product="consola-rect"] .material-variant-figure img').is_visible()
     # Drawings are scoped to the open model. The grid retains its photos and prices.
     dialog=page.locator('#product-dialog')
     drawings={}
     for card in page.locator('.piece-grid .piece-card').all():
      model=card.get_attribute('data-product')
      photo=card.locator('img').first.get_attribute('src')
      card.locator('.product-open').click()
      assert dialog.locator('.detail-copy a').count()==0
      assert dialog.locator('#detail-index').inner_text()==('Angular · '+model.upper()+' · ' if card.get_attribute('data-angular') else '')+card.get_attribute('data-category')
      assert 'aprox.' not in card.inner_text()
      price=dialog.locator('#detail-price').inner_text()
      assert price==card.locator('.piece-amount').inner_text()
      assert 'Sin precio' not in price
      dialog.locator('[data-piece-view="plano-tecnico"]').click()
      assert dialog.locator('.detail-copy a').count()==0
      assert dialog.locator('#detail-price').inner_text()==price
      assert card.locator('img').first.get_attribute('src')==photo
      image=dialog.locator('.technical-drawing-figure img')
      assert image.count()==1
      drawings[model]=image.get_attribute('src')
      image.evaluate('(el)=>el.decode()')
      assert image.evaluate("(el)=>el.naturalWidth===2100&&el.naturalHeight===1486")
      assert dialog.locator('.technical-drawing-figure a').first.get_attribute('href')==drawings[model]
      if card.get_attribute('data-angular'):
       assert dialog.locator('.plan-pdf').get_attribute('href')=='assets/catalogo/angular/'+model+'.pdf'
      else:
       assert dialog.locator('.plan-pdf').count()==0
      dialog.locator('[data-piece-view="material"]').click()
      assert dialog.locator('.technical-placeholder, .technical-drawing-figure').count()==0
      assert dialog.locator('.detail-stage img').first.get_attribute('src')==photo
      assert dialog.locator('.detail-copy a').count()==0
      dialog.locator('.detail-close').click()
     assert len(drawings)==48
     for model in drawings:
      assert drawings[model]==('assets/catalogo/angular/'+model+'.png?v=a1' if model in ["a01e","a01h","a01a","a01d","a02a","a02c","a02b","a03a","a03b","a03c","a05a","a05b","a05c","a06d","a06e","a06f","a10a","a12a","a12b","a12c","a21a","a21b","a21c"] else 'assets/catalogo/planos-r1/'+model+'.png?v=r2')
     page.locator('[data-category-filter="Angular"]').click()
     assert page.locator('.piece-card:visible').count()==23
     assert page.locator('.piece-card[data-angular]:visible').count()==23
     page.locator('[data-category-filter="Baño"]').click()
     assert page.locator('.piece-card:visible').count()==6
     page.locator('[data-category-filter="Todos"]').click()
     assert page.locator('.piece-card:visible').count()==48
    assert page.locator('form').count()==1
    assert page.locator('.project-status').count()==0
    assert page.locator('.made-to-measure').count()==0 and page.locator('.page-pricing').count()==0
   elif file=='teselas.html':
    # Regression: the sailboat must fade into the brown copy panel, never end in a hard vertical edge.
    mask=page.locator('.tessera-hero-image').evaluate('(x)=>getComputedStyle(x).maskImage || getComputedStyle(x).webkitMaskImage')
    if width<=760:
     assert mask=='none',(width,'mobile hero must retain its vertical fade',mask)
    else:
     assert 'linear-gradient' in mask,(width,'desktop hero requires a feathered image edge',mask)
     backdrop=page.locator('.tessera-hero').evaluate('(x)=>getComputedStyle(x,"::before").backgroundImage')
     assert 'linear-gradient' in backdrop,(width,'copy overlay gradient is missing',backdrop)
    assert page.locator('h1#tessera-title').count()==1
    assert page.locator('.tessera-hero').count()==1
    assert page.locator('.tessera-hero-link').count()==0,(width,'tessera hero CTA must not return')
    assert page.locator('.tessera-hero-image').evaluate('(x)=>[x.naturalWidth,x.naturalHeight]')==[841,437]
    assert page.locator('.tessera-hero + .tessera-gallery:last-child').count()==1
    assert page.locator('.tessera-features, .tessera-process').count()==0
    assert page.locator('.tessera-card').count()==5
    assert page.locator('.tessera-visual img').count()==5
    aquatic=page.locator('.tessera-card[data-tessera-model="piscina-peces"]')
    assert aquatic.count()==1
    assert aquatic.locator('img').get_attribute('src')=='assets/teselas/mosaico-piscina-peces-circular.webp'
    assert aquatic.locator('img').evaluate('(x)=>[x.naturalWidth,x.naturalHeight]')==[1448,1086]
    assert aquatic.locator('a.tessera-visual').get_attribute('href')=='assets/teselas/mosaico-piscina-peces-circular.webp'
    assert 'Simulación' in aquatic.locator('img').get_attribute('alt')
    assert page.locator('.tessera-grid + .tessera-collection-note').inner_text()=='Precio por presupuesto'
    for model,photo,wh in (
     ('geometrico','motivos-geometricos',(682,472)),
     ('paisaje','paisajes',(686,472)),
     ('olivo','elementos-naturales',(684,472)),
     ('clasico','inspiracion-clasica',(686,472)),
    ):
     im=page.locator(f'[data-tessera-model="{model}"] .tessera-visual img')
     assert im.evaluate('(x)=>[x.naturalWidth,x.naturalHeight]')==list(wh)
     assert im.get_attribute('src')==f'assets/teselas/{photo}.webp'
    if width==1440:
     assert page.locator('.tessera-grid').evaluate('(x)=>getComputedStyle(x).gridTemplateColumns.split(" ").length')==4
    if width==390:
     assert page.locator('.tessera-grid').evaluate('(x)=>getComputedStyle(x).gridTemplateColumns.split(" ").length')==1
    assert page.locator('form').count()==0
   elif file=='grabados.html':
    assert page.locator('.engraving-hero').count()==0
    assert page.locator('.engraving-shortcuts').count()==0
    assert submenu.locator('a').evaluate_all('(links)=>links.map(a=>a.hash)')==['#inscripciones','#pisapapeles','#dibujos']
    assert page.locator('#dibujos-title:last-child').count()==1
    assert page.locator('.engraving-picture img').evaluate_all('(xs)=>xs.every(x=>x.currentSrc.endsWith(".webp")&&x.naturalWidth>=1000)')
    assert page.locator('.engraving-card').count()==4
    assert page.locator('.engraving-picture figcaption').count()==0
    assert page.locator('#paper-caption').count()==1
    assert page.locator('.engraving-picture img').count()==4
    assert page.locator('#inscripciones .engraving-card').count()==2
    assert page.locator('#dibujos .engraving-card').count()==2
    assert page.locator('.engraving-card details').count()==4
    submenu.locator('a[href="#pisapapeles"]').click()
    paper=page.locator('#pisapapeles')
    assert paper.bounding_box()['y']>=submenu.bounding_box()['y']+submenu.bounding_box()['height']-1
    assert paper.locator('.facts, #personal-name .micro').count()==0
    assert paper.locator('#examples').is_visible() and paper.locator('#examples').get_attribute('src').endswith('pisapapeles-verde-carrara.webp')
    assert paper.locator('#inscription').input_value()=='Nombre Apellido Apellido'
    assert paper.locator('.stone-sample').count()==9
    check_amount(paper.locator('#paper-price'),paper_prices['carrara'])
    for sample in paper.locator('.stone-sample').all():
     sample.click()
     check_amount(paper.locator('#paper-price'),paper_prices[sample.get_attribute('data-stone')])
     assert sample.get_attribute('aria-checked')=='true' and paper.locator('#design').is_visible()
     page.wait_for_function("label=>document.querySelector('#design').getAttribute('aria-label').includes(label)",arg=sample.get_attribute('aria-label'))
    last_price=paper.locator('#paper-price').inner_text()
    paper.locator('[data-kind="logo"]').click()
    assert paper.locator('#paper-price').inner_text()==last_price
    assert 'logotipo' in paper.locator('#design').get_attribute('aria-label')
    paper.locator('[data-kind="name"]').click()
    paper.locator('#inscription').fill('Nombre de prueba')
    assert 'Nombre de prueba' in paper.locator('#design').get_attribute('aria-label')
    paper.locator('[data-paper-view="dimensions"]').click()
    assert paper.locator('#dimensions').is_visible()
    paper.locator('[data-paper-view="examples"]').click()
    assert paper.locator('#examples').is_visible() and paper.locator('#design').is_hidden()
    assert paper.locator('#paper-price').inner_text()==last_price
    if width==390:
     first=page.locator('.engraving-card details').first
     first.locator('summary').click()
     assert first.evaluate('(el)=>el.open')
     assert page.locator('.engraving-grid').first.evaluate('(el)=>getComputedStyle(el).gridTemplateColumns.split(" ").length')==1
    assert page.locator('#dibujos + #contacto #contact-form').count()==1
    assert page.locator('#contact-topic').input_value()=='Grabados e inscripciones'
    assert page.locator('#contact-message').input_value()==''
    assert page.locator('#inscription, #file-logo').evaluate_all('(xs)=>xs.length===2 && xs.every(x=>!x.form)')
    page.locator('.site-footer a[href="#contacto"]').click()
    submenu.locator('[aria-current]').wait_for(state='detached')
    assert page.locator('#contacto').bounding_box()['y']>=submenu.bounding_box()['y']+submenu.bounding_box()['height']-1
    assert page.locator('#contact-title').bounding_box()['y']<height
   else:
    assert page.locator('.legal-content h2').count()>3
    assert page.locator('form').count()==0
   if file in ('index.html','funerario.html','mobiliario.html','grabados.html'):
    form=page.locator('#contact-form')
    assert form.count()==1 and form.locator('#contact-privacy[required]').count()==1
    assert form.locator('button[type="submit"]').is_enabled()
    assert form.get_attribute('inert') is None
    assert page.locator('.public-preview-note').count()==0
    # Interceptar también la primera navegación en la pestaña nueva. Nunca enviar pruebas a la red.
    if width==390:
     # Una dirección reservada evita cualquier envío real incluso si el navegador omite la interceptación.
     assert form.get_attribute('action').startswith('https://docs.google.com/forms/d/e/')
     form.evaluate("el => el.action = 'https://contacto.invalid/formResponse'")
     submissions=[]
     def capture(route):
      submissions.append(route.request)
      route.fulfill(status=200,content_type='text/html',body='<p>Prueba local</p>')
     page.context.route('**/*',capture)
     form.locator('#contact-name').fill('Prueba QA LITOS')
     form.locator('#contact-email').fill('prueba@example.com')
     topic='Grabados e inscripciones' if file=='grabados.html' else 'Mobiliario y objetos'
     if file!='grabados.html':form.locator('#contact-topic').select_option(topic)
     message='Consulta de prueba sobre '+topic
     form.locator('#contact-message').fill(message)
     submit=form.locator('button[type="submit"]')
     submit.click()
     assert not form.locator('#contact-privacy').evaluate('el => el.validity.valid')
     form.locator('#contact-privacy').check()
     form.locator('.contact-honey').fill('spam')
     submit.click()
     assert not submissions and page.locator('.contact-fallback').is_hidden()
     form.locator('.contact-honey').fill('')
     with page.context.expect_page(timeout=5000) as popup:
      submit.click()
     popup.value.wait_for_load_state('domcontentloaded')
     assert len(submissions)==1
     request=submissions[0]
     assert request.method=='POST' and request.url==form.get_attribute('action')
     assert parse_qs(request.post_data)=={
      'entry.279852228':['Prueba QA LITOS'], 'entry.845205969':['prueba@example.com'],
      'entry.1039029663':[topic], 'entry.293461064':[message]}
     popup.value.close()
     alternative=page.locator('.contact-fallback')
     alternative.wait_for(state='visible',timeout=20000)
     assert page.locator('.contact-feedback').inner_text().startswith('Comprueba en la pestaña de Google')
     assert 'mail.google.com/mail/' in alternative.locator('a').first.get_attribute('href')
     assert alternative.locator('a').last.get_attribute('href').startswith('mailto:litos.artesania@gmail.com')
     assert form.locator('#contact-message').input_value()==message
     assert page.url.startswith('file:'),(page.url,'unexpected navigation outside LITOS')
    if width in (390,1440):
     out=root/'contact-screenshots';out.mkdir(parents=True,exist_ok=True)
     form.screenshot(path=str(out/f'CONTACTO_{file[:-5]}_{width}.png'))
   print('PASS',file,width)
   page.close()
 browser.close()

