"""Static consistency and privacy checks for the isolated memorial implementation."""
from pathlib import Path
import base64,json,hashlib,re,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
catalog=json.loads((root/'assets/funerario/configuracion/catalogo.json').read_text())
commercial=json.loads((root/'assets/funerario/configuracion/modelos-comerciales.json').read_text())
manifest=json.loads((root/'docs/FUNERARIO_ASSETS_MANIFEST.json').read_text())
review_manifest=json.loads((root/'docs/FUNERARIO_REVIEW_ASSETS_MANIFEST.json').read_text())
assert len(catalog['materials'])==8
assert {m['id'] for m in catalog['materials']}=={'sudafrica','absoluto','tezal','macael','italia','champagne','quintana','travertino'}
assert len(catalog['ornaments'])==60 and len(catalog['fonts'])==10
assert len(catalog['layouts'])==12 and len(catalog['models'])==10
assert len(commercial['models'])==18 and len(catalog['accessories'])==15
assert len(manifest['files'])==148 and len(review_manifest['files'])==0
face=catalog['models'][0]['face'];assert 0<face[2]<=1 and 0<face[3]<=1
bundle=(root/'funerario-recursos.js').read_text()
pack=json.loads(bundle.split('window.LitosMemorialData=',1)[1].rstrip().rstrip(';'))
assert pack['catalog']=={**catalog,'commercialModels':commercial['models']}
for material in catalog['materials']:
    assert [v['id'] for v in material['variants']]==['1','2']
    textures=[(root/v['path']).read_bytes() for v in material['variants']]
    assert textures[0]!=textures[1],material['id']
    for variant,data in zip(material['variants'],textures):
        assert pack['resources'][variant['path']]=='data:image/webp;base64,'+base64.b64encode(data).decode('ascii')
for entry in manifest['files']+review_manifest['files']:
    data=(root/entry['path']).read_bytes()
    assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256']
for item in catalog['ornaments']:
    path=root/item['path']
    if path.suffix=='.svg':
        xml=ET.fromstring(path.read_bytes())
        assert all(el.tag.split('}')[-1] in {'svg','title','path','rect','circle','ellipse','g','line','polyline'} for el in xml.iter())
        assert not re.search(r'\b(?:href|onload|onclick)\s*=',path.read_text(),re.I)
        assert pack['resources'][item['path']]==path.read_text()
    else:
        data=path.read_bytes()
        assert path.suffix=='.webp' and data[:4]==b'RIFF' and data[8:16]==b'WEBPVP8X' and data[20]&0x10
        assert len(data)<250_000 and item['path'] not in pack['resources']
        thumb=root/item['thumbnailPath'];mini=thumb.read_bytes()
        assert mini[:4]==b'RIFF' and mini[8:16]==b'WEBPVP8X' and mini[20]&0x10 and len(mini)<25_000
        assert (item['thumbnailPath'] in pack['resources']) == (item['id'] in {p['state'].get(slot) for p in commercial['models'] for slot in ['symbol','devotional','ornament','secondary']})
    if 'commercialReady' in item:
        assert item['commercialReady'] is False and item['rights'] and item['compatibleLayouts']
        assert all(x>0 for x in item['digitalSize'])
for item in catalog['accessories']:
    assert item['commercialReady'] is False and item['dimensionsMm'] is None and item['mount']
    assert item['finishes'] and item['category']
    path=root/item['path'];ET.fromstring(path.read_bytes())
    assert pack['resources'][item['path']]==path.read_text()
    assert not re.search(r'\b(?:href|onload|onclick)\s*=',path.read_text(),re.I)
for item in commercial['models']:
    assert item['provenance'] in {'inspirado','propuesta'}
    assert item['state']['model'] in {x['id'] for x in catalog['models']}
    assert item['state']['stone'] in {x['id'] for x in catalog['materials']}
    assert item['state']['accessory'] in {'ninguno',*(x['id'] for x in catalog['accessories'])}
    assert item['state'].get('accessory2','ninguno') in {'ninguno',*(x['id'] for x in catalog['accessories'])}
assert sum('commercialReady' in item for item in catalog['ornaments'])==30
assert all(o.get('commercialReady') is False for o in catalog['ornaments'] if o.get('publicSelectable') is False)
# Rejected visuals remain available for review but are not public choices.
rejected={'madre','corona','ala','orantes','palomamedallon'}
candidates={'santiago','doblefilete','moldurada','metalica','florenzada','medalloncruz'}
figuratives={'cristo-corona','cristo-crucificado','virgen-nino','san-jose-nino','angel','paloma-olivo','medallon-mariano','medallon-cristo'}
assert {o['id'] for o in catalog['ornaments'] if o.get('publicSelectable') is False}==rejected
assert all(x.get('publicSelectable') is True for x in catalog['layouts'] if x['id'] in {'relievelateral','crucifijolateral','relievesuperior'})
assert all(o.get('visualReview') and o.get('technicalValidation') and o.get('simulatedTechnique') for o in catalog['ornaments'] if o['id'] in figuratives)
assert all(o.get('publicSelectable') is True and o.get('commercialReady') is False for o in catalog['ornaments'] if o['id'] in figuratives)
assert all(o.get('publicSelectable') is True and o.get('commercialReady') is False for o in catalog['ornaments'] if o['id'] in candidates)
assert all(('value="'+id+'"') in (root/'funerario.html').read_text(encoding='utf8') for id in candidates)
assert all(o.get('commercialReady') is False for o in catalog['ornaments'] if o['id'] in rejected)
assert '<h5 id="memorial-motif-heading-religiosas" class="memorial-motif-heading">Imagen religiosa</h5>' in (root/'funerario.html').read_text(encoding='utf8')
assert 'id="memorial-gallery-religiosas"' in (root/'funerario.html').read_text(encoding='utf8')
assert 'memorial-gallery-category' not in (root/'funerario.html').read_text(encoding='utf8')
assert all(('value="'+id+'"') in (root/'funerario.html').read_text(encoding='utf8') for id in figuratives|{'relievelateral','crucifijolateral','relievesuperior'})
assert not any(('value="'+id+'"') in (root/'funerario.html').read_text(encoding='utf8') for id in rejected)

for font in catalog['fonts']:
    assert 'SIL OPEN FONT LICENSE Version 1.1' in (root/font['license']).read_text()
    assert ' '.join((root/font['license']).read_text().split()) in ' '.join(bundle.split()), 'standalone font license missing'
for path in ['funerario-personalizador.js','funerario-compositor.js','funerario-exportar.js']:
    js=(root/path).read_text()
    for token in ['fetch(', 'XMLHttpRequest','sendBeacon','localStorage','sessionStorage','document.cookie','console.log','innerHTML','URLSearchParams','location.href=']:
        assert token not in js,(path,token)
assert 'SIMULACIÓN ORIENTATIVA' in (root/'funerario-compositor.js').read_text()
assert 'LITOS-simulacion-orientativa.png' in (root/'funerario-exportar.js').read_text()
assert set(pack['resources'])=={v['path'] for m in catalog['materials'] for v in m['variants']}|{f['path'] for f in catalog['fonts']}|{o['path'] for o in catalog['ornaments'] if o.get('format')!='image/webp'}|{p for a in catalog['accessories'] for p in (a['path'],a['thumbnailPath'])}|{o['thumbnailPath'] for o in catalog['ornaments'] if o['id'] in {p['state'].get(slot) for p in commercial['models'] for slot in ['symbol','devotional','ornament','secondary']} and o.get('thumbnailPath')}
assert {x['path'] for x in manifest['files'] if '/ornamentos/religiosas/relieves/' in x['path']}=={p for o in catalog['ornaments'] if o['id'] in figuratives for p in (o['path'],o['thumbnailPath'])}
print('PASS: 148 public assets, 8 stones with two textures each, 18 commercial models, 15 accessory resources, 8 selectable relief prototypes loaded on demand, 5 rejected drawings hidden and local-only runtime')
