#!/usr/bin/env python3
"""Site separation, route integrity, build allowlist and release safety gate."""
from html.parser import HTMLParser
from pathlib import Path
import re,sys,json,hashlib
from urllib.parse import unquote,urlsplit
import ast
root=Path(sys.argv[1] if len(sys.argv)>1 else '_site').resolve()
ast.parse((root.parent/'scripts/check-live-deployment.py').read_text(encoding='utf-8'), filename='scripts/check-live-deployment.py')
pages=['index.html','funerario.html','mobiliario.html','grabados.html','teselas.html','aviso-legal.html','privacidad.html']
contact_pages=('index.html','funerario.html','mobiliario.html','grabados.html')
class Inspect(HTMLParser):
 def __init__(self):
  super().__init__(); self.ids=set();self.hrefs=[];self.assets=[];self.forms=[];self.cards=0;self.prices=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   assert a['id'] not in self.ids,a['id']
   self.ids.add(a['id'])
  if a.get('href'):self.hrefs.append(a['href'])
  if tag in ('img','script') and a.get('src'):self.assets.append(a['src'])
  if tag=='link' and a.get('rel') in ('stylesheet','icon'):self.assets.append(a.get('href'))
  if tag=='img':assert a.get('width') and a.get('height'),'image missing dimensions'
  if tag=='form':self.forms.append(a)
  if tag=='article' and 'catalog-card' in a.get('class','').split():self.cards+=1
  if tag=='p' and 'catalog-price' in a.get('class','').split():self.prices+=1
expected=set(pages+['styles.css','script.js','funerario-personalizador.js','catalogo-precios.js','muestras.js','pisapapeles.js']+[f'assets/{x}' for x in ['favicon.svg','hero-workshop.webp','workshop-strip.webp','limestone-texture.webp','concept-mesa.webp','concept-lavabo.webp','concept-objetos.webp']])
expected.update('assets/catalogo/litos-'+x+'.webp' for x in ["banco-01","banco-02","consola-01","consola-02","lavabo-01","lavabo-02","mesa-auxiliar-01","mesa-auxiliar-02","mesa-centro-01","mesa-centro-02","mesa-comedor-01","mesa-comedor-02"])
hq_images={'assets/catalogo/conceptos/20261108/'+name for name in ('mesa-auxiliar-base-cruzada.png','mesa-parchis-taracea-piedra.png','ajedrez-blanco-negro.webp','ajedrez-blanco-verde.webp','ajedrez-blanco-rojo.webp')}
expected.update(hq_images)
# This package is independent from the 189 historical PNG material variants.
stone_metal_manifest=json.loads((root.parent/'docs/catalogo/mesa-auxiliar-piedra-metal-20261208.json').read_text(encoding='utf-8'))
stone_metal_images=stone_metal_manifest['images']
stone_metal_ids={'travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert stone_metal_manifest['product_id']=='mesa-auxiliar-piedra-metal'
assert len(stone_metal_images)==9 and {i['stone_id'] for i in stone_metal_images}==stone_metal_ids
stone_metal_paths={'assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__'+stone+'.webp' for stone in stone_metal_ids}
assert {i['path'] for i in stone_metal_images}==stone_metal_paths,'unexpected stone-and-metal image path'
def webp_dimensions(blob):
 assert blob[:4]==b'RIFF' and blob[8:12]==b'WEBP','not a WebP image'
 assert int.from_bytes(blob[4:8],'little')+8==len(blob),'invalid WebP length'
 offset=12
 while offset+8<=len(blob):
  kind=blob[offset:offset+4];size=int.from_bytes(blob[offset+4:offset+8],'little')
  payload=blob[offset+8:offset+8+size]
  assert len(payload)==size,'truncated WebP chunk'
  if kind==b'VP8X' and size>=10:
   return int.from_bytes(payload[4:7],'little')+1,int.from_bytes(payload[7:10],'little')+1
  if kind==b'VP8 ' and size>=10 and payload[3:6]==b'\x9d\x01\x2a':
   return int.from_bytes(payload[6:8],'little')&0x3fff,int.from_bytes(payload[8:10],'little')&0x3fff
  if kind==b'VP8L' and size>=5 and payload[0]==0x2f:
   bits=int.from_bytes(payload[1:5],'little')
   return (bits&0x3fff)+1,((bits>>14)&0x3fff)+1
  offset+=8+size+(size&1)
 raise AssertionError('WebP dimensions missing')
for item in stone_metal_images:
 path=item['path']
 assert path=='assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__'+item['stone_id']+'.webp'
 assert re.fullmatch(r'[0-9a-f]{64}',item['sha256']) and item['size_bytes']>0
 blob=(root/path).read_bytes()
 assert len(blob)==item['size_bytes'] and hashlib.sha256(blob).hexdigest()==item['sha256'],('stone-and-metal image integrity',path)
 assert webp_dimensions(blob)==(item['width'],item['height']) and min(item['width'],item['height'])>=1024,('stone-and-metal image dimensions',path)
stone_metal_bytes=sum(i['size_bytes'] for i in stone_metal_images)
expected.update(stone_metal_paths)
cross_base_manifest=json.loads((root.parent/'docs/catalogo/mesa-auxiliar-base-cruzada-9-renders-20261208.json').read_text(encoding='utf-8'))
cross_base_images=cross_base_manifest['images']
cross_base_ids={'travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert cross_base_manifest['product_id']=='mesa-auxiliar-base-cruzada'
assert len(cross_base_images)==9 and {i['stone_id'] for i in cross_base_images}==cross_base_ids
assert cross_base_manifest['legacy_travertine']=='assets/catalogo/conceptos/20261108/mesa-auxiliar-base-cruzada.png'
cross_base_paths=set()
for item in cross_base_images:
 path=item['path'];stone=item['stone_id']
 assert path=='assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__'+stone+'.webp'
 assert path not in cross_base_paths
 assert re.fullmatch(r'[0-9a-f]{64}',item['sha256']) and re.fullmatch(r'[0-9a-f]{40}',item['git_blob_sha'])
 blob=(root/path).read_bytes()
 assert len(blob)==item['size_bytes'] and hashlib.sha256(blob).hexdigest()==item['sha256'],('cross-base render integrity',path)
 gitblob=hashlib.sha1(b'blob '+str(len(blob)).encode('ascii')+b'\x00'+blob).hexdigest()
 assert gitblob==item['git_blob_sha'],('cross-base Git integrity',path)
 assert webp_dimensions(blob)==(item['width'],item['height'])==(1254,1254),('cross-base render dimensions',path)
 cross_base_paths.add(path)
cross_base_bytes=sum(i['size_bytes'] for i in cross_base_images)
expected.update(cross_base_paths)

engraving_paths={'assets/grabados/'+name+'.webp' for name in ('si-mural-jardin','si-placa-a3','paisaje-grabado','velero-grabado','pisapapeles-verde-carrara')}
expected.update(engraving_paths)
sample_paths={'assets/catalogo/muestras/'+stone+'.webp' for stone in stone_metal_ids}
expected.update(sample_paths)
assert all(webp_dimensions((root/p).read_bytes())==(260,260) for p in sample_paths)
assert sum((root/p).stat().st_size for p in sample_paths)<200_000
tessera_paths={'assets/teselas/'+name+'.webp' for name in ('hero-velero','motivos-geometricos','paisajes','elementos-naturales','inspiracion-clasica','mosaico-piscina-peces-circular')}
expected.update(tessera_paths)
# Approved original generated-photo concepts; reject low-res thumbnails.
for filename,byte_count,sha256 in (
 ('si-mural-jardin.webp',460550,'87b5e291c68c5e035b53cdc78874709db7bbd358c2113f540ec1e67836c15d9a'),
 ('si-placa-a3.webp',378416,'c0028d4d2a8dfbe911bf30f91bcb14932020378b836e80787f2a579ee3fca7a9'),
 ('paisaje-grabado.webp',419776,'b2d9da7322f0ab8f766e2614c3f6d0f51c9605534d73c106cb7d3e929e0c24b9'),
 ('pisapapeles-verde-carrara.webp',299462,'eac0b9ea61f04e0acc6d741421eb5b509dd8aeb5c9617c1e648b3c71d64a98b9'),
 ('velero-grabado.webp',333050,'f6984692c5c6a0ffe13aed8192ff323bd6b34e7d08225c57928189633e11c850'),
):
 blob=(root/'assets/grabados'/filename).read_bytes()
 assert len(blob)==byte_count and hashlib.sha256(blob).hexdigest()==sha256,(filename,'asset mismatch')
 assert blob[:4]==b'RIFF' and blob[8:12]==b'WEBP',(filename,'not a WebP image')

# Approved reference design crops: exact expected file lengths, dimensions and hashes.
for model,byte_count,sha256,wh in (
 ('hero-velero',202704,'fc819c5244b1a387c91d5d1820caa5180799c76a9b1f3697190744acac16f0fc',(841,437)),
 ('motivos-geometricos',145396,'8d9745d465b6727023f6cd3b5f236206d1849a4c854b75ee4d54cda247ee02c5',(682,472)),
 ('paisajes',142576,'0cd067453ecf0d7eeb2ebeee4f4159adebace083c2a68c9ef3202708165e48f5',(686,472)),
 ('elementos-naturales',147860,'f7a8cda7c9cdf02cf0f5cad4b19511c2626f75118b76f1fda0a915437aaf0493',(684,472)),
 ('inspiracion-clasica',147818,'ef13564a21a9f5d499391aa81fde1f09062584f1ee18e0b18a4190c2f98c4a8c',(686,472)),
 ('mosaico-piscina-peces-circular',496100,'1c0edee7d1bdbc9159f8c0ab6b8b9a2648b545a8bf1da0367bbd3656ccbe64cb',(1448,1086)),
):
 f=root/'assets/teselas'/(model+'.webp')
 binary=f.read_bytes()
 assert len(binary)==byte_count and hashlib.sha256(binary).hexdigest()==sha256,(model,'approved mosaic image altered')
 assert binary[:4]==b'RIFF' and binary[8:12]==b'WEBP',(model,'not WebP')
# No original full-page screenshot or temporary transfer assets may enter the public build.
assert not any('staging' in path for path in (str(x) for x in root.rglob('*'))),'temporary transfer leaked into publication'

# Original PNG integrity: reject thumbnails, recompressions and wrong products.
for asset, expected_bytes, sha256, wh in (
 ('assets/catalogo/conceptos/20261108/mesa-auxiliar-base-cruzada.png',3624006,'ca4040d010f7268dc727ff15868408f1a76c78cba122fd71f55c7161ef5e1258',(1408,1408)),
 ('assets/catalogo/conceptos/20261108/mesa-parchis-taracea-piedra.png',3851042,'2f9da44af9a54d0f19695cebd4dfaef5e8cea982894117ad46c08029f05dc054',(1122,1402)),
):
 b=(root/asset).read_bytes()
 assert len(b)==expected_bytes and hashlib.sha256(b).hexdigest()==sha256,(asset,'wrong original image')
 assert b[:8]==bytes((137,80,78,71,13,10,26,10)) and (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==wh,(asset,'wrong image dimensions')
# Three chess renders approved by the user, never replaced by generated thumbnails.
for filename,size,digest in (
 ('ajedrez-blanco-negro.webp',243856,'fa5dace3fe083efe6f3c88e260d3d887ba9bd3951a045c5901c892182117b496'),
 ('ajedrez-blanco-verde.webp',211498,'4641587bd0f09621ca3a98766717d6f8bcee1ce2e66baa7a420cb6d13a4d3957'),
 ('ajedrez-blanco-rojo.webp',204944,'881943bf4d95937957576f663b8bed582767bd9c4ea14a06592eb04afea8f010'),
):
 p=root/'assets/catalogo/conceptos/20261108'/filename
 blob=p.read_bytes()
 assert len(blob)==size and hashlib.sha256(blob).hexdigest()==digest,(filename,'hash mismatch')
 assert blob[:4]==b'RIFF' and blob[8:12]==b'WEBP',(filename,'invalid WebP')
manifests=[json.loads((root.parent/p).read_text(encoding='utf-8')) for p in ('docs/LOTE_10_IMAGENES_20261011.json','docs/LOTE_8_IMAGENES_20261011.json','docs/LOTE_9_MESA_OVAL_20261012.json','docs/LOTE_9_MESA_REDONDA_20261012.json','docs/LOTE_9_MESA_RECTANGULAR_20261012.json','docs/LOTE_9_MESA_CENTRO_MON_20261012.json','docs/LOTE_9_MESA_CENTRO_RED_20261012.json')]
assert [len(m['items']) for m in manifests]==[10,8,9,9,9,9,9]
items=[i for m in manifests for i in m['items']]
variants={i['path'] for i in items}
assert len(variants)==63 and all(p.startswith('assets/catalogo/variantes/') and p.endswith('.png') and '..' not in Path(p).parts for p in variants)
expected.update(variants)
plans=json.loads((root.parent/'docs/PLANOS_R2.json').read_text())
plan_paths={p['path'] for p in plans}
assert len(plans)==len(plan_paths)==len({p['product_id'] for p in plans})==26
assert sum(p['size_bytes'] for p in plans)<6000000
shelf_faces={'mesa-aux-bal':[245,275],'mesa-auxiliar-piedra-metal':[132,148]}
assert set(shelf_faces)=={p['product_id'] for p in plans if 'shelf_faces_mm' in p}
for p in plans:
 assert re.fullmatch('[a-z0-9-]+',p['product_id']) and p['path']=='assets/catalogo/planos-r1/'+p['product_id']+'.png'
 assert len(p['chains_mm'])==len(p['dimensions_mm'])==3
 # Las cadenas se extraen de las llamadas de acotación de planta y perfil.
 assert p['view_dimensions_mm']==p['chains_mm'],('missing dimensions',p['product_id'])
 levels=p['levels_mm']
 assert levels==sorted(set(levels)) and levels[0]==0 and levels[-1]==p['dimensions_mm'][2]
 if p['product_id'] in shelf_faces:
  low,high=shelf_faces[p['product_id']]
  assert p['shelf_faces_mm']==[low,high] and low in levels and levels[levels.index(low)+1]==high
  assert high-low in p['view_dimensions_mm'][2]
 for parts,total in zip(p['chains_mm'],p['dimensions_mm']):
  assert parts and min(parts)>0 and sum(parts)==total,(p['product_id'],parts,total)
expected.update(plan_paths)
# Only the nine photographs remain active from this revision.
corrections=[i for i in json.loads((root.parent/'docs/IMPORTACION_CONSOLA_ESC_20261013.json').read_text())['images'] if i['kind']=='material_variant']
stone_ids={'travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert len(corrections)==9 and {i['stone_id'] for i in corrections}==stone_ids
for i in corrections:
 rel=i['path']
 assert rel.startswith('assets/catalogo/revisiones/20261013/') and '..' not in Path(rel).parts and rel.endswith('.png')
 assert rel=="assets/catalogo/revisiones/20261013/variantes/consola-esc__"+i["stone_id"]+".png"
 blob=(root/rel).read_bytes()
 assert len(blob)==i['size_bytes'] and hashlib.sha256(blob).hexdigest()==i['sha256'],('corrected image SHA-256',rel)
 assert blob[:8]==b'\x89PNG\r\n\x1a\n'
 assert (int.from_bytes(blob[16:20],'big'),int.from_bytes(blob[20:24],'big'))==(i['width'],i['height'])
 assert (root/'catalogo-precios.js').read_text(encoding='utf-8').count(rel)==1,('corrected image not selected',rel)
review_paths={x['path'] for x in corrections}
expected.update(review_paths)
# Seven new travertine-only candidates selected from the isolated 20-file QA branch.
selection=json.loads((root.parent/'docs/TRAVERTINO_7_REVISION_20261013.json').read_text(encoding='utf-8'))['images']
expected_ids={'mesa-aux-ped','mesa-aux-bal','lavabo-ped','lavabo-sobre','bandeja','cuenco','balda'}
assert len(selection)==7 and {item['product_id'] for item in selection}==expected_ids
selection_paths=set()
for item in selection:
 path=item['path']
 assert item['stone_id']=='travertino' and item['review_status']=='SELECCION_VISUAL_PROVISIONAL'
 assert path=='assets/catalogo/revisiones/20261013/travertino-seleccion/'+item['product_id']+'__travertino.png'
 assert path not in selection_paths and '..' not in Path(path).parts
 content=(root/path).read_bytes()
 assert len(content)==item['size_bytes'] and hashlib.sha256(content).hexdigest()==item['sha256'], ('new travertine SHA-256',path)
 assert content[:8]==b'\x89PNG\r\n\x1a\n'
 assert (int.from_bytes(content[16:20],'big'),int.from_bytes(content[20:24],'big'))==(1122,1402)
 assert (root/'catalogo-precios.js').read_text(encoding='utf-8').count(path)==1
 selection_paths.add(path)
expected.update(selection_paths)
# Second selected travertine batch: seven unique slugs, original hashes mandatory.
extra_selection=json.loads((root.parent/'docs/TRAVERTINO_7_EXTRAS_INTEGRACION_20261013.json').read_text(encoding='utf-8'))['images']
extra_ids={'consola-rect','banco-rect','encimera-bano','encimera-cocina','panel','peana','macetero'}
assert len(extra_selection)==7 and {i['product_id'] for i in extra_selection}==extra_ids
extra_paths=set()
for i in extra_selection:
 p=i['path']
 assert i['stone_id']=='travertino' and i['review_status']=='SELECCION_VISUAL_PROVISIONAL'
 assert p=='assets/catalogo/revisiones/20261013/travertino-extra-seleccion/'+i['product_id']+'__travertino.png'
 assert p not in extra_paths and '..' not in Path(p).parts
 b=(root/p).read_bytes()
 assert len(b)==i['size_bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'], ('extra SHA256',p)
 assert b[:8]==b'\x89PNG\r\n\x1a\n'
 assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(i['width'],i['height'])==(1086,1448)
 assert (root/'catalogo-precios.js').read_text(encoding='utf-8').count(p)==1
 extra_paths.add(p)
expected.update(extra_paths)
js=(root/'catalogo-precios.js').read_text(encoding='utf-8')
mapped=re.search(r'const approvedTechnicalDrawings=Object\.freeze\((\{[^\n]*\})\);',js)
assert mapped
drawing_map=json.loads(mapped.group(1))
legacy_drawings={i['product_id']:i['path'] for i in plans if i['product_id']!='pisapapeles'}
assert set(drawing_map)=={r[0] for r in json.loads(re.search(r'const products=(.*);',js)[1])}
assert 'No es plano de fabricación' not in js and 'Plano técnico pendiente' not in js
# All 8 original owner-provided stone views of Mesa auxiliar pedestal: exact bytes and selection.
mesa_aux_manifest=json.loads((root.parent/'docs/MESA_AUX_PED_8_VARIANTES_20261013.json').read_text(encoding='utf-8'))
mesa_aux_photos=mesa_aux_manifest['images']
stone_set={'caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert len(mesa_aux_photos)==8 and {x['stone_id'] for x in mesa_aux_photos}==stone_set
assert all(x['product_id']=='mesa-aux-ped' for x in mesa_aux_photos)
mesa_aux_paths=set()
for x in mesa_aux_photos:
 rel=x['path']
 assert rel=='assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__'+x['stone_id']+'.png'
 assert x['source_path']=='assets/catalogo/revisiones/20261013/mesa-aux-ped-candidatas-8/mesa-aux-ped__'+x['stone_id']+'.png'
 assert len(x['sha256'])==64 and len(x['git_blob_sha'])==40 and rel not in mesa_aux_paths
 b=(root/rel).read_bytes()
 assert len(b)==x['size_bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],('mesa auxiliar SHA-256',rel)
 assert b[:8]==b'\x89PNG\r\n\x1a\n'
 assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(x['width'],x['height'])==(1122,1402)
 assert (root/'catalogo-precios.js').read_text(encoding='utf-8').count(rel)==1,('mesa auxiliar selection',rel)
 mesa_aux_paths.add(rel)
js=(root/'catalogo-precios.js').read_text(encoding='utf-8')
all_variants=re.search(r'const approvedVariants=Object\.freeze\((\{[^\n]*\})\);',js)
assert all_variants
chosen=json.loads(all_variants.group(1))
assert len(chosen)==189 and chosen['mesa-aux-ped__travertino']=='assets/catalogo/revisiones/20261013/travertino-seleccion/mesa-aux-ped__travertino.png'
new_variant_map=re.search(r'const stoneMetalVariants=Object\.freeze\((\{.*?\})\);',js,re.S)
assert new_variant_map,'stone-and-metal material map missing'
assert json.loads(new_variant_map.group(1))=={i['stone_id']:i['path'] for i in stone_metal_images},'stone-and-metal map differs from manifest'
assert all(js.count(path)==1 for path in stone_metal_paths),'stone-and-metal material image missing or duplicated'
cross_base_text=next((line for line in js.splitlines() if line.startswith('const crossBaseVariants=Object.freeze(')),None)
cross_base_map=json.loads(cross_base_text[len('const crossBaseVariants=Object.freeze('):-2]) if cross_base_text else None
assert cross_base_map,'cross-base material image mapping missing'
assert cross_base_map=={i['stone_id']:i['path'] for i in cross_base_images},'cross-base mapping differs from manifest'
assert all(js.count(path)==1 for path in cross_base_paths),'missing or duplicated cross-base image mapping'

assert all(chosen['mesa-aux-ped__'+x['stone_id']]==x['path'] for x in mesa_aux_photos)
expected.update(mesa_aux_paths)
# Mesa auxiliar con baldas: eight newly selected original PNGs, with strict SHA-256 and allowlist.
mesa_bal_manifest=json.loads((root.parent/'docs/MESA_AUX_BAL_8_VARIANTES_20261014.json').read_text(encoding='utf-8'))
mesa_bal_photos=mesa_bal_manifest['images']
bal_ids={'caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert mesa_bal_manifest['product_id']=='mesa-aux-bal' and len(mesa_bal_photos)==8 and {x['stone_id'] for x in mesa_bal_photos}==bal_ids
mesa_bal_paths=set()
for x in mesa_bal_photos:
 p=x['path']
 assert p=='assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__'+x['stone_id']+'.png'
 assert x['source_path'].startswith('assets/catalogo/revisiones/20261014/mesa-aux-baldas-candidatas-8/mesa-aux-baldas__')
 assert p not in mesa_bal_paths and len(x['git_blob_sha'])==40 and len(x['sha256'])==64
 data=(root/p).read_bytes()
 assert data[:8]==b'\x89PNG\r\n\x1a\n'
 assert len(data)==x['size_bytes'] and hashlib.sha256(data).hexdigest()==x['sha256'],('Mesa con baldas SHA',p)
 assert (int.from_bytes(data[16:20],'big'),int.from_bytes(data[20:24],'big'))==(1122,1402)==(x['width'],x['height'])
 assert (root/'catalogo-precios.js').read_text(encoding='utf-8').count(p)==1,('Mesa con baldas mapping',p)
 mesa_bal_paths.add(p)
selected_map=json.loads(re.search(r'const approvedVariants=Object\.freeze\((\{[^\n]*\})\);',(root/'catalogo-precios.js').read_text()).group(1))
assert len(selected_map)==189
assert selected_map['mesa-aux-bal__travertino']=='assets/catalogo/revisiones/20261013/travertino-seleccion/mesa-aux-bal__travertino.png'
assert all(selected_map['mesa-aux-bal__'+i['stone_id']]==i['path'] for i in mesa_bal_photos)
assert all(selected_map['mesa-aux-ped__'+i['stone_id']]==i['path'] for i in mesa_aux_photos)
expected.update(mesa_bal_paths)
# Audit new 80 source PNGs: no generated replacement, no duplicate, no other public assets.
new80=json.loads((root.parent/'docs/LOTE_80_ORIGINALES_20261015.json').read_text(encoding='utf-8'))['images']
new80_products={'balda','banco-rect','consola-rect','cuenco','encimera-bano','encimera-cocina','lavabo-ped','lavabo-sobre','panel','peana'}
assert len(new80)==80 and {i['product_id'] for i in new80}==new80_products
new80_pairs={(i['product_id'],i['stone_id']) for i in new80}
assert len(new80_pairs)==80 and all({stone for product,stone in new80_pairs if product==p}==stone_set for p in new80_products)
new80_paths=set()
for i in new80:
 assert i['filename']==i['product_id']+'__'+i['stone_id']+'.png'
 rel='assets/catalogo/revisiones/20261015/lote-80-originales/'+i['filename']
 assert rel not in new80_paths and '..' not in Path(rel).parts
 b=(root/rel).read_bytes()
 assert b[:8]==bytes((137,80,78,71,13,10,26,10))
 assert len(b)==i['size_bytes'] and hashlib.sha256(b).hexdigest()==i['source_sha256'],('original SHA256',rel)
 assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(i['width'],i['height'])
 assert selected_map[i['product_id']+'__'+i['stone_id']]==rel and js.count(rel)==1,('unique map',rel)
 new80_paths.add(rel)
expected.update(new80_paths)
# Eight Bandeja images selected from owner-supplied originals, byte-for-byte.
bandeja=json.loads((root.parent/'docs/BANDEJA_8_SELECCION_20261015.json').read_text(encoding='utf-8'))
bandeja_images=bandeja['images']
assert bandeja['product_id']=='bandeja' and len(bandeja_images)==8
assert {i['stone_id'] for i in bandeja_images}==stone_set and len({i['path'] for i in bandeja_images})==8
bandeja_paths=set()
for i in bandeja_images:
 rel='assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__'+i['stone_id']+'.png'
 assert i['path']==rel and i['filename']=='bandeja__'+i['stone_id']+'.png'
 assert i['product_id']=='bandeja' and rel not in bandeja_paths
 b=(root/rel).read_bytes()
 assert b[:8]==bytes((137,80,78,71,13,10,26,10))
 assert len(b)==i['size_bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],('Bandeja original SHA256',rel)
 assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(i['width'],i['height']),('Bandeja dimensions',rel)
 assert selected_map['bandeja__'+i['stone_id']]==rel and js.count(rel)==1,('Bandeja selected mapping',rel)
 bandeja_paths.add(rel)
assert selected_map['bandeja__travertino']=='assets/catalogo/revisiones/20261013/travertino-seleccion/bandeja__travertino.png'
expected.update(bandeja_paths)
# Macetero mineral: eight exact original PNGs selected; manifest and hashes are binding.
macetero=json.loads((root.parent/'docs/MACETERO_8_SELECCION_20261015.json').read_text(encoding='utf-8'))
macetero_images=macetero['images']
source_macetero=json.loads((root.parent/'docs/MANIFIESTO_MACETERO_8_20261015.json').read_text(encoding='utf-8'))
macetero_checksum=(root.parent/'docs/MACETERO_8_SHA256_20261015.txt').read_text(encoding='utf-8').splitlines()
assert macetero['product_id']=='macetero' and len(macetero_images)==len(source_macetero['archivos'])==len(macetero_checksum)==8
assert {i['stone_id'] for i in macetero_images}==stone_set and len({i['filename'] for i in macetero_images})==8
assert macetero['master_path']==selected_map['macetero__travertino']=='assets/catalogo/revisiones/20261013/travertino-extra-seleccion/macetero__travertino.png'
macetero_paths=set()
for i in macetero_images:
 rel='assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__'+i['stone_id']+'.png'
 assert i['product_id']=='macetero' and i['path']==rel and i['filename']=='macetero__'+i['stone_id']+'.png'
 assert rel not in macetero_paths and i['width']==1024 and i['height']==1536
 assert i['sha256']+'  imagenes/'+i['filename'] in macetero_checksum,('Macetero checksum file',rel)
 assert any(z['filename']==i['filename'] and z['sha256']==i['sha256'] and z['size_bytes']==i['size_bytes'] for z in source_macetero['archivos'])
 b=(root/rel).read_bytes()
 assert b[:8]==bytes((137,80,78,71,13,10,26,10))
 assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(1024,1536),('Macetero native dimensions',rel)
 assert len(b)==i['size_bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],('Macetero SHA-256',rel)
 assert selected_map['macetero__'+i['stone_id']]==rel and js.count(rel)==1,('Macetero selector',rel)
 macetero_paths.add(rel)
expected.update(macetero_paths)
for p in plans:
 data=(root/p['path']).read_bytes()
 assert data[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(data[16:20],'big')==p['width']==2100 and int.from_bytes(data[20:24],'big')==p['height']==1486
 assert len(data)==p['size_bytes'] and hashlib.sha256(data).hexdigest()==p['sha256'], ('technical drawing integrity',p['path'])
 page='grabados.html' if p['product_id']=='pisapapeles' else 'catalogo-precios.js'
 assert p['path'] in (root/page).read_text()

memorial_manifest=json.loads((root.parent/'docs/FUNERARIO_ASSETS_MANIFEST.json').read_text())
memorial_paths={i['path'] for i in memorial_manifest['files']}|{'funerario-recursos.js','funerario-compositor.js','funerario-exportar.js'}
assert len(memorial_manifest['files'])==148
review_manifest=json.loads((root.parent/'docs/FUNERARIO_REVIEW_ASSETS_MANIFEST.json').read_text())
assert len(review_manifest['files'])==0
figure_paths={i['path'] for i in memorial_manifest['files'] if '/ornamentos/religiosas/relieves/' in i['path']}
assert len(figure_paths)==16 and sum('/miniaturas/' in p for p in figure_paths)==8
for i in memorial_manifest['files']:
 b=(root/i['path']).read_bytes()
 assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],i['path']
memorial_bytes=sum((root/p).stat().st_size for p in memorial_paths)
# Includes ten original accessory renders and their thumbnails; full images load on selection.
assert memorial_bytes<4600000,'memorial resource budget exceeded'
expected.update(memorial_paths)
# Los 26 planos originales permanecen en su manifiesto histórico.
angular=json.loads((root.parent/'docs/catalogo/angular.json').read_text(encoding='utf-8'))
angular_ids=set(["a01e","a01h","a01a","a01d","a02a","a02c","a02b","a03a","a03b","a03c","a05a","a05b","a05c","a06d","a06e","a06f","a10a","a12a","a12b","a12c","a21a","a21b","a21c"])
assert {a['product_id'] for a in angular}==angular_ids and len(angular)==23
assert drawing_map=={**legacy_drawings,**{id:'assets/catalogo/angular/'+id+'.png' for id in angular_ids}}
angular_paths=set()
angular_sums=set()
for a in angular:
 model=a['product_id']
 assert a['code']==model.upper()
 assert len(a['dimensions_mm'])==len(a['chains_mm'])==3
 for span,total in zip(a['chains_mm'],a['dimensions_mm']):
  assert min(span)>0 and abs(sum(span)-total)<.00001
  assert sum(round(v*100) for v in span)==total*100
 assert a['levels_mm']==sorted(set(a['levels_mm'])) and a['levels_mm'][-1]==a['dimensions_mm'][2]
 assert a['levels_mm']==[sum(a['chains_mm'][2][:k]) for k in range(len(a['chains_mm'][2])+1)]
 if model=='a12c':
  assert a['shelf_faces_mm']==a['levels_mm'][1:3]==[165,180] and a['chains_mm'][2][:3]==[165,15,520]
 extensions={'.png','.pdf'}|{'__'+m+'.webp' for m in stone_metal_ids}
 assert set(a['assets'])==extensions
 for ext,sha in a['assets'].items():
  name='assets/catalogo/angular/'+model+ext
  blob=(root/name).read_bytes()
  assert sha not in angular_sums and hashlib.sha256(blob).hexdigest()==sha,(name,'identidad de pieza')
  if ext=='.png':
   assert blob.startswith(bytes([137,80,78,71])) and (int.from_bytes(blob[16:20],'big'),int.from_bytes(blob[20:24],'big'))==(2100,1486)
  elif ext=='.pdf':
   assert blob.startswith(b'%PDF-') and blob.rstrip().endswith(b'%%EOF')
  else:
   aw,ah=webp_dimensions(blob)
   assert min(aw,ah)>=900 and aw<ah,name
  angular_paths.add(name)
  angular_sums.add(sha)
assert len(angular_paths)==253 and sum((root/p).stat().st_size for p in angular_paths)<145000000
expected.update(angular_paths)
actual={x.relative_to(root).as_posix() for x in root.rglob('*') if x.is_file()}
assert actual==expected,(actual^expected)
for item in items:
 f=root/item['path']
 data=f.read_bytes()
 assert len(data)==item['size_bytes'], ('wrong PNG size',item['path'])
 assert hashlib.sha256(data).hexdigest()==item['sha256'], ('wrong PNG SHA-256',item['path'])
assert sum((root/p).stat().st_size for p in actual-angular_paths-variants-plan_paths-review_paths-selection_paths-extra_paths-mesa_aux_paths-mesa_bal_paths-new80_paths-bandeja_paths-macetero_paths-memorial_paths-hq_images-stone_metal_paths-cross_base_paths-engraving_paths-tessera_paths)<2500000, 'non-variant site unexpectedly large'
assert sum((root/p).stat().st_size for p in actual-angular_paths)<sum(i['size_bytes'] for i in items)+sum(p['size_bytes'] for p in plans)+sum(i['size_bytes'] for i in corrections)+sum(i['size_bytes'] for i in selection)+sum(i['size_bytes'] for i in extra_selection)+sum(i['size_bytes'] for i in mesa_aux_photos)+sum(i['size_bytes'] for i in mesa_bal_photos)+sum(i['size_bytes'] for i in new80)+sum(i['size_bytes'] for i in bandeja_images)+sum(i['size_bytes'] for i in macetero_images)+2500000+memorial_bytes+sum((root/p).stat().st_size for p in hq_images)+stone_metal_bytes+cross_base_bytes+sum((root/p).stat().st_size for p in engraving_paths)+sum((root/p).stat().st_size for p in tessera_paths), 'site package unexpectedly large'
htmls={p:(root/p).read_text() for p in pages}
# Canonical global navigation must remain byte-equivalent across all pages
# except the current-page accessibility marker.
menu_blocks=[]
for page in pages:
 match=re.search(r'<header class="site-header" id="inicio">.*?</header><noscript>.*?</noscript><nav class="mobile-menu" id="mobile-menu"[^>]*>.*?</nav>',htmls[page],flags=re.S)
 assert match,(page,'global navigation missing')
 menu=match.group(0)
 menu_blocks.append(menu.replace(' aria-current="page"',''))
 for dest in ('index.html','funerario.html','mobiliario.html','grabados.html','teselas.html'):
  assert menu.count('href="'+dest+'"')>=2,(page,'missing shared link',dest)
 expected_current=page if page in ('index.html','funerario.html','mobiliario.html','grabados.html','teselas.html') else None
 current=re.findall(r'<a[^>]+aria-current="page"[^>]*>',menu)
 assert len(current)==(1 if expected_current else 0)*3,(page,'incorrect current page',current)
 if expected_current:
  assert all('href="'+expected_current+'"' in tag for tag in current),(page,'active links')
assert len(set(menu_blocks))==1,'LITOS navigation differs between site pages'
assert all('Ver modelos' not in htmls[page] and 'nav-contact' not in htmls[page] for page in pages),'obsolete Ver modelos link in public HTML'
contact_url='https://docs.google.com/forms/d/e/1FAIpQLSfzOECml2XR6rWViL2FMk-73OZIZPLdsUB4AukcFFuloiEPDQ/formResponse'
parsers={}
for page,html in htmls.items():
 p=Inspect();p.feed(html);parsers[page]=p
 assert 'extremadura' not in html.lower()
 assert 'docs.google.com/forms' not in html.replace(f'action="{contact_url}"','')
 assert 'formsubmit.co' not in html and 'fonts.googleapis.com' not in html
 assert not any(x.startswith(('https:','http:','//')) for x in p.assets)
 for uri in p.hrefs+p.assets:
  if uri.startswith(('mailto:','tel:','https:','http:','//','data:')):continue
  u=urlsplit(uri)
  if u.path:
   name=unquote(u.path)
   assert not name.startswith('/') and '..' not in Path(name).parts
   assert (root/name).is_file(),(page,uri)
   if u.fragment:
    target=Inspect();target.feed(htmls.get(name,(root/name).read_text()))
    assert unquote(u.fragment) in target.ids
  elif u.fragment:assert unquote(u.fragment) in p.ids,(page,uri)
 assert len(p.forms)==(1 if page in contact_pages else 0),(page,'unexpected form count')
assert len(parsers['index.html'].forms)==1 and parsers['index.html'].cards==0 and 'id="precios"' not in htmls['index.html']
assert '<h1 id="hero-title">Productos en piedra natural</h1>' in htmls['index.html']
assert '<section class="landing-choices" id="rutas" aria-label="Categorías del catálogo"><div class="paths">' in htmls['index.html']
assert all('href="'+dest+'"' in htmls['index.html'] for dest in ('funerario.html','mobiliario.html','grabados.html','teselas.html'))
assert all(bad not in htmls['index.html'] for bad in ('La piedra.<br>El oficio.', 'Cada proyecto merece su propio espacio.', 'Explore nuestras especialidades', 'landing-heading'))
assert 'src="assets/hero-workshop.webp"' in htmls['index.html']
assert 'class="hero-actions"' not in htmls['index.html'], 'duplicate hero buttons must remain removed'
assert re.findall(r'<a class="path path-[^"]+" href="([^"]+)">',htmls['index.html'])==['mobiliario.html','grabados.html','teselas.html','funerario.html'], 'four home categories must end with funeral art'
for page in ('mobiliario.html','grabados.html','teselas.html','funerario.html'):
 assert 'styles.css?v=limpieza-20261230-menu' in htmls[page],page
 assert 'script.js?v=contacto-google-20261230-menu' in htmls[page],page
 assert htmls[page].count('<nav class="section-nav"')==1 and htmls[page].index('class="section-nav"')<htmls[page].index('<main '),page
assert 'engraving-shortcuts' not in htmls['grabados.html']
funerary=parsers['funerario.html']
assert funerary.cards==funerary.prices==0 and 'class="catalog-grid"' not in htmls['funerario.html']
assert len(funerary.forms)==1 and 'id="precios"' not in htmls['funerario.html'] and 'id="contacto"' in htmls['funerario.html']
assert all(token not in htmls['mobiliario.html'] for token in ('catalog-guide','catalog-note','Elige la piedra de cada pieza.','Las imágenes son conceptuales.'))
assert all(token not in htmls['grabados.html'] for token in ('Placas limpias, rectangulares','Diseños lineales y figurativos','class="facts"','El texto y el logotipo se quedan en tu dispositivo.'))
assert 'Simulación digital orientativa' not in htmls['grabados.html']
assert htmls['grabados.html'].count('class="engraving-card"')==4,'four independent engraving studies required'
assert 'engraving-hero' not in htmls['grabados.html'],'removed promotional block must not reappear'
assert '<h1 id="inscripciones-title">Inscripciones en piedra</h1>' in htmls['grabados.html']
assert all(token in htmls['grabados.html'] for token in ('Mural «Si…»','Placa «Si…»','Paisaje grabado en piedra','Velero grabado en piedra','data-litos-public-preview="true"'))
assert 'mailto:' not in htmls['grabados.html'] and 'href="#contacto"' in htmls['grabados.html']
assert htmls['grabados.html'].index('id="dibujos"') < htmls['grabados.html'].index('id="contacto"') < htmls['grabados.html'].index('</main>')
assert htmls['teselas.html'].count('class="tessera-card"')==5,'five mosaic models required'
assert '<h1 id="tessera-title">Murales de teselas</h1>' in htmls['teselas.html']
assert all(('data-tessera-model="'+name+'"') in htmls['teselas.html'] for name in ('geometrico','paisaje','olivo','clasico','piscina-peces'))
assert len(parsers['teselas.html'].forms)==0 and 'mailto:' not in htmls['teselas.html']
assert all(p in htmls['teselas.html'] for p in ('Arte en piedra, pieza a pieza.','Inspiración clásica','Precio por presupuesto'))
assert all(p not in htmls['teselas.html'] for p in ('tessera-features','tessera-process','Imágenes conceptuales de referencia','Sin precio publicado'))
assert 'mosaico-piscina-peces-circular.webp' in htmls['teselas.html'] and 'El uso sumergido requiere comprobar' in htmls['teselas.html'], 'pool mosaic disclosures missing'
assert 'id="memorial-workbench"' in htmls['funerario.html'] and 'id="memorial-text"' in htmls['funerario.html']
assert 'Lápida de columbario' in htmls['funerario.html'] and 'Lápida con portada' in htmls['funerario.html'] and 'Losa para panteón' in htmls['funerario.html']
assert 'Composición digital a partir de las medidas indicadas.' in htmls['funerario.html']
assert 'funerario-personalizador.js' in htmls['funerario.html']
assert all('id="memorial-gallery-'+group+'"' in htmls['funerario.html'] for group in ('cruces','religiosas','flores','secondary','marcos','separadores')), 'motif galleries missing'
assert 'id="memorial-gallery-category"' not in htmls['funerario.html'], 'obsolete duplicate tab/gallery remains'
assert not any(token in (root/'funerario-personalizador.js').read_text(encoding='utf8') for token in ('fetch(', 'localStorage', 'sessionStorage', 'XMLHttpRequest', 'sendBeacon', 'innerHTML', 'document.cookie'))
assert 'id="precios"' not in htmls['mobiliario.html']
assert htmls['mobiliario.html'].count('class="catalog-workspace"')==1
assert 'material-picker' not in htmls['mobiliario.html']+js
assert 'material-planner' not in htmls['mobiliario.html']
assert 'id="catalog-count"' in htmls['mobiliario.html']
for page in ('mobiliario.html','grabados.html'):
 assert 'muestras.js?v=hoja-20261230-fichas' in htmls[page]
samples=(root/'muestras.js').read_text(encoding='utf-8')
stones=json.loads(re.search(r'const materials = (\[.*?\n  \]);',samples,re.S).group(1))
assert len(stones)==9 and {s[0] for s in stones}==stone_metal_ids
assert 'radiogroup' in samples and 'aria-checked' in samples
assert 'function publishedPrice(' in samples
price_rows=json.loads(re.search(r'const products=(.*);',js).group(1))
assert len({row[0] for row in price_rows})==48
assert {p[0] for p in price_rows[25:]}==angular_ids
assert all(len(row)==5 and all(isinstance(item,str) for item in row) for row in price_rows)
assert all(len(row)==3 and re.fullmatch(r'#[a-fA-F0-9]{6}', row[2]) for row in stones)
assert all(x in htmls['grabados.html'] for x in ('id="paper-price"','Precio orientativo por unidad','Incluye un nombre o un logotipo sencillo.'))
assert 'const selections = new Map(' in js and 'drawCard(id)' in js
assert all(x in htmls['grabados.html'] for x in ('pisapapeles.js?v=planos-r1','id="pisapapeles"','data-paper-view="dimensions"','id="dimensions"','100 × 100 × 20 mm','80 × 80 mm','Canto recto pulido','Esquina a 90°','Nombre Apellido Apellido','pisapapeles-verde-carrara.webp'))
paper=(root/'pisapapeles.js').read_text(encoding='utf-8')
assert all(x not in paper+samples for x in ('fetch(', 'XMLHttpRequest','sendBeacon','localStorage','sessionStorage','document.cookie','innerHTML'))
assert 'simulación digital de tonalidad' not in htmls['mobiliario.html']
assert htmls['grabados.html'].count('assets/catalogo/planos-r1/pisapapeles.png?v=r2')==2
assert 'catalogo-precios.js?v=angular-1' in htmls['mobiliario.html']
assert 'material-preview' in (root/'catalogo-precios.js').read_text() and 'tonalMockup:false' in (root/'catalogo-precios.js').read_text()
assert 'referenceByProduct' in (root/'catalogo-precios.js').read_text() and 'concept-availability' in (root/'catalogo-precios.js').read_text()
assert all((root/'catalogo-precios.js').read_text().count(item['path'])==(0 if item['path'].startswith('assets/catalogo/variantes/consola-esc__') else 1) for item in items)
assert 'img.width=1122;img.height=1402' in (root/'catalogo-precios.js').read_text()
assert 'material-formula' not in htmls['mobiliario.html']
assert '--stone-photo-filter' not in (root/'styles.css').read_text() and '--stone-preview-tint' not in (root/'styles.css').read_text()
# Check downloaded assets as well as the static catalog shown without JavaScript.
forbidden=('priceByIndex','chessIndices','modelSensitivity','detail-source','material-source',
           'Referencia de mercado','Índice de piedra','Referencia estimada','Estimación de categoría',
           'comparable','precio modelado','Estimación a partir','Valor de referencia','aprox.')
for token in forbidden:
 assert token.casefold() not in (js+paper+samples+htmls['mobiliario.html']).casefold(),token
assert not re.search(r'https?://',js+paper+samples)
assert not re.search(r'<a [^>]*href="(?:https?:)?//',htmls['mobiliario.html'])

assert htmls['mobiliario.html'].count('class="piece-card"')==6
assert htmls['mobiliario.html'].count('class="piece-amount"')==6
assert all(htmls['mobiliario.html'].count('src="assets/catalogo/litos-'+x+'.webp"')==1 for x in ["banco-01","banco-02","consola-01","consola-02","lavabo-01","lavabo-02","mesa-auxiliar-01","mesa-auxiliar-02","mesa-centro-01","mesa-centro-02","mesa-comedor-01","mesa-comedor-02"])
assert all('–' not in x and '€' in x for x in ["4.600 €","2.200 €","3.500 €","1.900 €","2.500 €","1.200 €"])
assert 'class="section-hero hero-furniture"' not in htmls['mobiliario.html']
for page in pages:
 assert 'href="aviso-legal.html"' in htmls[page],(page,'missing legal link')
 assert 'href="privacidad.html"' in htmls[page],(page,'missing privacy link')
for page in ('aviso-legal.html','privacidad.html'):
 assert not parsers[page].forms,(page,'legal pages must not collect data')
assert 'GitHub Pages' in htmls['privacidad.html'] and 'IP' in htmls['privacidad.html'],'host IP logs must be disclosed'
# Cross-speciality links are allowed in the common LITOS navigation.
# Only each speciality's catalogue/workspace must remain isolated.
assert 'class="catalog-workspace"' not in htmls['funerario.html']
assert 'id="material-picker"' not in htmls['funerario.html']
assert 'class="memorial-studio"' not in htmls['mobiliario.html']
assert 'id="memorial-workbench"' not in htmls['mobiliario.html']
assert 'arte funerario' in htmls['index.html'].lower() and 'mobiliario' in htmls['index.html'].lower()
for page in contact_pages:
 assert len(parsers[page].forms)==1,(page,'one contact form expected')
 form=parsers[page].forms[0]
 assert form.get('id')=='contact-form' and 'data-litos-contact' in form,(page,'contact form expected')
 assert form.get('action')==contact_url and form.get('method')=='POST',(page,'contact endpoint missing')
 assert 'type="submit" disabled' not in htmls[page] and 'inert' not in form,(page,'contact form remains disabled')
 assert form.get('target')=='_blank' and form.get('rel')=='noopener noreferrer'
 assert 'id="contact-privacy" type="checkbox" required' in htmls[page],(page,'consent missing')
 for control,key in [('name','279852228'),('email','845205969'),('topic','1039029663'),('message','293461064')]:
  assert f'id="contact-{control}" name="entry.{key}"' in htmls[page],(page,control)
 assert 'script.js?v=contacto-google-20261230' in htmls[page]
 assert 'data-litos-public-preview="true"' in htmls[page]
 assert 'public-preview-note' not in htmls[page]
 assert 'solicitar presupuesto' not in htmls[page].lower(),(page,'outdated CTA')
 assert 'class="project-status"' not in htmls[page] and 'class="made-to-measure"' not in htmls[page],(page,'obsolete blocks')
assert 'Google Forms' in htmls['privacidad.html'] and 'Google Forms' in htmls['aviso-legal.html'] and 'litos.artesania@gmail.com' in htmls['privacidad.html']
assert 'no procesa pagos' in htmls['aviso-legal.html']
css=(root/'styles.css').read_text();js=(root/'script.js').read_text()
assert 'formResponse' not in js and 'fetch(' not in (root/'catalogo-precios.js').read_text() and 'fonts.googleapis.com' not in css and 'formsubmit.co' not in js
assert 'submit.disabled = true' not in js and 'window.location.assign' not in js and 'fetch(' not in js and 'form.reset()' not in js and 'contact-fallback' in js
for link in re.findall(r'url\([\'" ]?([^\)\'" ]+)',css):
 if not link.startswith(('data:','#','https:','http:')):assert (root/link).is_file(),link
if '--production' in sys.argv:
 assert not any('[[PENDIENTE_' in html for html in htmls.values()), 'release blocked: missing verified legal identity/address/tax ID'
 assert not any('pendiente de completar' in html.lower() or 'pendiente de validación' in html.lower() for html in (htmls['aviso-legal.html'],htmls['privacidad.html'])), 'release blocked: provisional legal drafts'
 if 'data-litos-legal-identity-verified="true"' not in htmls['aviso-legal.html']:
  assert all('data-litos-public-preview="true"' in htmls[page] for page in pages), 'release blocked: legal identity missing and noncommercial preview not declared'
  assert 'actualmente no vende piezas ni acepta encargos' in htmls['aviso-legal.html'], 'release blocked: current noncommercial scope missing'
  assert 'ni genera ingresos directos o indirectos' in htmls['aviso-legal.html'], 'release blocked: economic activity claim unclear'
  assert all(f'action="{contact_url}"' in htmls[page] for page in contact_pages), 'release blocked: contact endpoint missing'
  assert 'window.location.assign' not in js, 'release blocked: unreviewed mail handler'
 assert 'no procesa pagos' in htmls['aviso-legal.html'], 'release blocked: legal payment scope missing'
 assert 'publicidad remunerada' in htmls['aviso-legal.html'].lower(), 'release blocked: economic purpose unclear'
 assert 'GitHub Pages' in htmls['privacidad.html'] and 'IP' in htmls['privacidad.html'], 'release blocked: technical data processing not described'
 assert 'Colección conceptual · 48 productos · 9 piedras · 48 planos' in htmls['mobiliario.html']
 assert 'Explora 21 conceptos en una galería' not in htmls['mobiliario.html']
 assert 'Imagen conceptual · Línea en estudio' not in htmls['mobiliario.html']
 assert 'Imágenes conceptuales, no portfolio ejecutado' not in htmls['mobiliario.html']
print(f'PASS: seven pages, five mosaic models, four engraving studies and one personalizable paperweight, nine material options, nine stone-and-metal WebP SHA-256, 12 source WebP, 63 historical PNG SHA-256 + 14 selected travertine original PNG SHA-256, no tint or collection; {len(actual)} allowlisted files')

