"""Check public-like HTTP loading of visual prototypes and local PNG export."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root/'_site')))
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
  requests=[];errors=[]
  page.on('request',lambda request:requests.append(request.url))
  page.on('pageerror',lambda error:errors.append(str(error)))
  page.goto(f'http://127.0.0.1:{server.server_port}/funerario.html#personalizar')
  page.wait_for_selector('#memorial-workbench[data-ready="true"]',state='attached')
  page.locator('#memorial-create').click()
  def full_art():return [u for u in requests if '/relieves/' in urlsplit(u).path and '/miniaturas/' not in u]
  assert not full_art(),full_art()
  assert not any('/accesorios/renders/' in u for u in requests),requests
  assert page.locator('#memorial-layout option').count()==12
  assert page.locator('#memorial-devotional option').count()==9
  page.locator('.memorial-controls > details').evaluate_all('(els)=>els.forEach(e=>e.open=true)')
  page.locator('#memorial-gallery-religiosas').scroll_into_view_if_needed()
  page.wait_for_function('()=>[...document.querySelectorAll("#memorial-gallery-religiosas img")].length===8&&[...document.querySelectorAll("#memorial-gallery-religiosas img")].every(x=>x.complete&&x.naturalWidth>0)')
  assert not full_art(),full_art()
  page.locator('#memorial-gallery-religiosas .memorial-motif[data-item-id="cristo-corona"]').click()
  page.wait_for_selector('[data-slot="devotional"] image')
  assert len(full_art())==1 and full_art()[0].endswith('/cristo-corona.webp'),full_art()
  assert page.locator('[data-slot="devotional"] image').get_attribute('href').startswith('data:image/webp;base64,')
  page.locator('#memorial-stone').select_option('quintana')
  page.wait_for_function('()=>document.querySelector("#memorial-slab")?.dataset.stone==="quintana"')
  assert len(full_art())==1,full_art()
  # A failed full accessory must not export the previous composition or the thumbnail.
  page.route('**/accesorios/renders/bucaro.webp',lambda route:route.abort())
  page.locator('#memorial-accessory').select_option('bucaro')
  page.wait_for_function('()=>document.querySelector("#memorial-status").textContent.includes("No se pudo cargar")')
  assert page.locator('#memorial-download').is_disabled()
  assert page.locator('#memorial-plan-download').is_disabled()
  page.unroute('**/accesorios/renders/bucaro.webp')
  page.locator('#memorial-accessory').select_option('bucaro')
  page.wait_for_selector('[data-accessory="bucaro"] image')
  assert page.locator('[data-accessory="bucaro"] image').get_attribute('href').startswith('data:image/webp;')
  page.wait_for_function('()=>!document.querySelector("#memorial-download").disabled')
  # Non-religious raster: lazy load, retry and export use the same full asset.
  assert not any('/simbolos/renders/' in u for u in requests)
  page.route('**/simbolos/renders/arbol-memoria.webp',lambda route:route.abort())
  tree=page.locator('#memorial-gallery-flores [data-item-id="arbol-memoria"]')
  tree.click()
  page.wait_for_function('()=>document.querySelector("#memorial-status").textContent.includes("No se pudo cargar")')
  assert page.locator('#memorial-download').is_disabled()
  page.unroute('**/simbolos/renders/arbol-memoria.webp')
  tree.click()
  page.wait_for_selector('[data-slot=ornament] image')
  assert page.locator('[data-slot=ornament]').get_attribute('filter')=='url(#pictorial-engraved)'
  assert page.locator('[data-slot=ornament] image').get_attribute('href').startswith('data:image/webp;base64,')
  page.wait_for_function('()=>!document.querySelector("#memorial-download").disabled')
  page.locator('#memorial-text').evaluate('(el)=>{el.value="TEXTO DE PRUEBA PRIVADO";el.dispatchEvent(new Event("input",{bubbles:true}))}')
  with page.expect_download() as pending:page.locator('#memorial-download').click()
  data=Path(pending.value.path()).read_bytes()
  assert data[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(data[16:20],'big')==2000
  # The outline tree is a separate vector, selectable in either slot without a full-image request.
  for group,slot in [('flores','ornament'),('secondary','secondary')]:
   button=page.locator(f'#memorial-gallery-{group} [data-item-id="arbol-lineal"]')
   button.click()
   layer=page.locator(f'[data-slot="{slot}"][data-ornament="simbolos:arbol-lineal"] svg')
   layer.wait_for()
   assert button.get_attribute('aria-pressed')=='true'
   assert page.locator('#memorial-'+slot).input_value()=='arbol-lineal'
   path=layer.locator('path')
   assert path.get_attribute('fill')=='none' and path.get_attribute('stroke')=='currentColor'
   assert layer.evaluate('el=>{const b=el.getBBox(),v=el.viewBox.baseVal;return b.x>=v.x&&b.y>=v.y&&b.x+b.width<=v.x+v.width&&b.y+b.height<=v.y+v.height}')
  assert page.locator('[data-ornament="simbolos:arbol-lineal"]').count()==2
  # Both trees must reach the full face, even when the layout suggests a small motif.
  for slot in ['ornament','secondary','devotional']:
   scale=page.locator(f'#memorial-{slot}-scale')
   scale.evaluate('el=>{el.value=el.max;el.dispatchEvent(new Event("input"))}')
   page.wait_for_function('slot=>document.getElementById(slot+"-scale-value").textContent==="100 %"',arg=slot)
   bounds=page.locator(f'[data-slot="{slot}"] svg').evaluate('el=>["x","y","width","height"].map(k=>+el.getAttribute(k))')
   x,y,w,h=bounds
   fx,fy,fw,fh=page.evaluate('()=>window.LitosMemorialData.catalog.models.find(m=>m.id===document.querySelector("#memorial-slab").dataset.model).face.map(n=>n*1000)')
   assert x>=fx-.01 and y>=fy-.01 and x+w<=fx+fw+.01 and y+h<=fy+fh+.01,bounds
   assert abs(max(w/fw,h/fh)-1)<.0001,bounds
   if slot!='devotional':assert abs(w/h-.796)<.0001,bounds
  assert not any('TEXTO%20DE%20PRUEBA' in u for u in requests)
  assert not errors,errors
  assert all(u.startswith('blob:') or urlsplit(u).hostname=='127.0.0.1' for u in requests),requests
  print('PASS: eight thumbnails, one selected full image, stone change reuses art, accessory retry recovery, full-size symbols, PNG 2000 px, no visitor text requests')
  browser.close()
finally:
 server.shutdown();server.server_close();thread.join(timeout=2)
