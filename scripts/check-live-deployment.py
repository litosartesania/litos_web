#!/usr/bin/env python3
"""Verify release files and all allowlisted catalog assets from the public Pages URL."""
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from pathlib import Path
import hashlib
import json
import os
import re
import sys
import time

BASE = os.getenv("LITOS_BASE_URL", "https://litosartesania.github.io/litos_web/").rstrip("/") + "/"
RELEASE = os.getenv("GITHUB_SHA", "manual-check")
ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = [json.loads((ROOT / p).read_text(encoding="utf-8")) for p in ("docs/LOTE_10_IMAGENES_20261011.json", "docs/LOTE_8_IMAGENES_20261011.json", "docs/LOTE_9_MESA_OVAL_20261012.json", "docs/LOTE_9_MESA_REDONDA_20261012.json", "docs/LOTE_9_MESA_RECTANGULAR_20261012.json", "docs/LOTE_9_MESA_CENTRO_MON_20261012.json", "docs/LOTE_9_MESA_CENTRO_RED_20261012.json")]
assert [len(m["items"]) for m in MANIFESTS] == [10, 8, 9, 9, 9, 9, 9]
ITEMS = [i for m in MANIFESTS for i in m["items"]]
MEMORIAL = json.loads((ROOT / "docs/FUNERARIO_ASSETS_MANIFEST.json").read_text(encoding="utf-8"))
assert len(MEMORIAL["files"]) == 148
STONE_METAL = json.loads((ROOT/'docs/catalogo/mesa-auxiliar-piedra-metal-20261208.json').read_text(encoding='utf-8'))
STONE_METAL_IDS = {'travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert STONE_METAL['product_id']=='mesa-auxiliar-piedra-metal' and len(STONE_METAL['images'])==9
assert {item['stone_id'] for item in STONE_METAL['images']}==STONE_METAL_IDS
for item in STONE_METAL['images']:
    assert item['path']=='assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__'+item['stone_id']+'.webp'
    assert re.fullmatch(r'[0-9a-f]{64}',item['sha256']) and item['size_bytes']>0
    assert min(item['width'],item['height'])>=1024
CROSS_BASE = json.loads((ROOT/'docs/catalogo/mesa-auxiliar-base-cruzada-9-renders-20261208.json').read_text(encoding='utf-8'))
CROSS_BASE_IDS = {'travertino','caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}
assert CROSS_BASE['product_id']=='mesa-auxiliar-base-cruzada'
assert len(CROSS_BASE['images'])==9 and {item['stone_id'] for item in CROSS_BASE['images']}==CROSS_BASE_IDS
assert CROSS_BASE['legacy_travertine']=='assets/catalogo/conceptos/20261108/mesa-auxiliar-base-cruzada.png'
for item in CROSS_BASE['images']:
 assert item['path']=='assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__'+item['stone_id']+'.webp'
 assert re.fullmatch(r'[0-9a-f]{64}',item['sha256']) and re.fullmatch(r'[0-9a-f]{40}',item['git_blob_sha'])
 assert item['width']==item['height']==1254 and item['size_bytes']>5000
# Read the release URLs from the actual HTML; do not keep a second, stale version string.
MEMORIAL_URLS = re.findall(r'(?:href|src)="((?:styles\.css|funerario-[a-z]+\.js)\?v=[^"]+)"', (ROOT/'funerario.html').read_text())
assert len(MEMORIAL_URLS) == 5
CONTACT_ACTION = 'action="https://docs.google.com/forms/d/e/1FAIpQLSfzOECml2XR6rWViL2FMk-73OZIZPLdsUB4AukcFFuloiEPDQ/formResponse" method="POST" target="_blank"'
FILES = {
    "index.html": (
        'data-litos-public-preview="true"',
        CONTACT_ACTION,
        '<main id="contenido"><section class="hero"',
        '<h1 id="hero-title">Productos en piedra natural</h1>',
        'class="landing-choices" id="rutas" aria-label="Categorías del catálogo"',
    ),
    "funerario.html": (
        'id="memorial-workbench"',
        '<option value="travertino">Travertino</option>',
        *MEMORIAL_URLS,
        "Composición digital a partir de las medidas indicadas.",
        CONTACT_ACTION,
    ),
    "mobiliario.html": (
        "muestras.js?v=hoja-20261230-fichas",
        "styles.css?v=limpieza-20261230-menu-planos-r1-angular1",
        "catalogo-precios.js?v=angular-1",
        "Colección conceptual · 48 productos · 9 piedras · 48 planos",
        'class="catalog-workspace"',
        CONTACT_ACTION,
    ),
    "grabados.html": (
        "Inscripciones en piedra",
        "Pisapapeles de piedra", "Nombre Apellido Apellido", 'data-paper-view="dimensions"', "Canto recto pulido", "Esquina a 90°",
        "muestras.js?v=hoja-20261230-fichas", "pisapapeles.js?v=planos-r1",
        "pisapapeles-verde-carrara.webp", "pisapapeles.png?v=r2",
        'id="paper-price"', "Precio orientativo por unidad",
        "Mural «Si…»",
        "Placa «Si…»",
        "Paisaje grabado en piedra",
        "Velero grabado en piedra",
        'id="contacto"', 'Hablemos<br>de tu idea.', 'href="#contacto"',
        CONTACT_ACTION,
        'data-litos-public-preview="true"',
    ),
    "teselas.html": (
        '<h1 id="tessera-title">Murales de teselas</h1>',
        "Motivos geométricos",
        "Paisajes",
        "Elementos naturales",
        "Inspiración clásica",
        "Arte en piedra, pieza a pieza.", "Precio por presupuesto",
        'data-litos-public-preview="true"',
    ),
    "aviso-legal.html": ("actualmente no vende piezas ni acepta encargos", "formulario permite enviar mensajes"),
    "privacidad.html": ("Google Forms", "GitHub Pages"),
    "script.js": ("const menuButton =", "const litosContactRecipient =", "Comprueba en la pestaña de Google", "contact-fallback"),
    "styles.css": (
        ".memorial-studio",
        ".material-preview",
        ".concept-availability",
        "object-fit:contain",
        ".stone-samples", ".stone-tile", ".paper-layout",
        "filter:none",
    ),
    "muestras.js": ("radiogroup", "aria-checked", "publishedPrice", "assets/catalogo/muestras/"),
    "pisapapeles.js": ("Nombre Apellido Apellido", "markStone", "URL.revokeObjectURL"),
    "catalogo-precios.js": (
        "const selections = new Map(",
        "function catalogPrice(", "detail-price", "detail-variant",
        "const approvedVariants=Object.freeze(",
        "const stoneMetalVariants=Object.freeze(",
        "mesa-auxiliar-piedra-metal__macael.webp",
        "mesa-auxiliar-piedra-metal__verde-alpi.webp",
        "consola-esc__travertino",
        "banco-esc__marquina",
        "mesa-comedor-oval__calacatta",
        "mesa-comedor-red__calacatta",
        "mesa-comedor-rect__calacatta",
        "mesa-centro-mon__calacatta",
        "mesa-centro-red__calacatta",
        "macetero__verde-alpi",
        "mesa-auxiliar-base-cruzada__travertino.webp",
        "mesa-parchis-taracea-piedra.png",
        "ajedrez-blanco-negro.webp",
        "ajedrez-blanco-verde.webp",
        "ajedrez-blanco-rojo.webp",
        "tonalMockup:false",
    ),
}
FORBIDDEN = {
    "index.html": ('href="mailto:', "Imagen conceptual · portfolio real en preparación", "data-litos-contact-preview inert", "public-preview-note", "La piedra.<br>El oficio.", "Cada proyecto merece su propio espacio.", "landing-heading", 'class="hero-actions"'),
    "funerario.html": ('href="mailto:', "public-preview-note",
        'catalog-grid', 'catalog-card', 'catalog-price'),
    "grabados.html": ('mailto:', 'href="tel:', "public-preview-note", "data-litos-contact-preview",
        'Simulación digital orientativa', 'Placas limpias, rectangulares', 'Diseños lineales y figurativos', 'class="facts"', 'El texto y el logotipo se quedan en tu dispositivo.'),
    "teselas.html": ('mailto:', 'href="tel:', "public-preview-note", "data-litos-contact-preview",
        'tessera-features', 'tessera-process', 'Imágenes conceptuales de referencia', 'Sin precio publicado'),
    "mobiliario.html": ("material-picker", "material-planner", "public-preview-note", "simulación digital de tonalidad", 'href="mailto:', "Imagen conceptual · Línea en estudio, no portfolio ejecutado.", "Explora 21 conceptos en una galería", "Imágenes conceptuales, no portfolio ejecutado",
        'catalog-guide', 'catalog-note', 'piece-comparison', 'Valor de referencia'),
    "script.js": ("window.location.assign",),
    "styles.css": ("--stone-photo-filter", "--stone-preview-tint",
                   ".catalog-mobiliario .material-heading > p{visibility:hidden}"),
    "muestras.js": ("priceByIndex", "https://", "/* preview */"),
    "pisapapeles.js": ("priceByIndex", "https://"),
    "catalogo-precios.js": ("detail-source", "material-source", "modelSensitivity", "chessIndices", "https://",
                           "Referencia estimada", "Estimación de categoría", "comparable", "--stone-photo-filter", "const visual=",
                           "const approvedVariants=Object.freeze({});"),
}

def read_live(file, attempt):
    url = BASE + file + "?verification=" + RELEASE[:12] + "-" + str(attempt)
    req = Request(url, headers={
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "User-Agent": "LITOS-release-verification/2.0",
    })
    with urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise AssertionError(f"{file}: HTTP {response.status}")
        content = response.read()
        print(f"  {file}: HTTP 200, bytes={len(content)}, "
              f"cache-age={response.headers.get('Age','unknown')}", flush=True)
        return content

def check(attempt):
    for file, expected in FILES.items():
        content = read_live(file, attempt).decode("utf-8")
        if file in ('mobiliario.html','grabados.html','teselas.html','funerario.html'):
            assert '<nav class="section-nav"' in content and 'script.js?v=contacto-google-20261230-menu' in content,file
        for needle in expected:
            if needle not in content:
                raise AssertionError(f"{file}: missing release marker: {needle}")
        for needle in FORBIDDEN.get(file, ()):
            if needle in content:
                raise AssertionError(f"{file}: stale or forbidden content: {needle}")
        if file == "catalogo-precios.js":
            for item in ITEMS:
                expected_count=0 if item["path"].startswith("assets/catalogo/variantes/consola-esc__") else 1
                if content.count(item["path"]) != expected_count:
                    raise AssertionError(f"{file}: missing/duplicated PNG map: {item['path']}")
    for name in ("index.html", "funerario.html", "mobiliario.html", "grabados.html", "teselas.html", "aviso-legal.html", "privacidad.html", "styles.css", "script.js", "catalogo-precios.js", "muestras.js", "pisapapeles.js", "funerario-recursos.js", "funerario-compositor.js", "funerario-exportar.js", "funerario-personalizador.js"):
        # The production build includes the current validated prices and cache keys.
        directory = ROOT / '_site' if name in ('muestras.js', 'mobiliario.html', 'grabados.html') else ROOT
        expected = (directory / name).read_bytes()
        actual = read_live(name, attempt)
        assert hashlib.sha256(actual).digest() == hashlib.sha256(expected).digest(), ("release file mismatch", name)
    for name,size,digest in (
      ("pisapapeles-verde-carrara",299462,"eac0b9ea61f04e0acc6d741421eb5b509dd8aeb5c9617c1e648b3c71d64a98b9"),
      ("si-mural-jardin",460550,"87b5e291c68c5e035b53cdc78874709db7bbd358c2113f540ec1e67836c15d9a"),
      ("si-placa-a3",378416,"c0028d4d2a8dfbe911bf30f91bcb14932020378b836e80787f2a579ee3fca7a9"),
      ("paisaje-grabado",419776,"b2d9da7322f0ab8f766e2614c3f6d0f51c9605534d73c106cb7d3e929e0c24b9"),
      ("velero-grabado",333050,"f6984692c5c6a0ffe13aed8192ff323bd6b34e7d08225c57928189633e11c850"),
    ):
        asset="assets/grabados/"+name+".webp"
        data=read_live(asset,attempt)
        assert len(data)==size and hashlib.sha256(data).hexdigest()==digest,(asset,"published photo mismatch")
    for stone in sorted(STONE_METAL_IDS):
        rel="assets/catalogo/muestras/"+stone+".webp"
        assert read_live(rel,attempt)==(ROOT/rel).read_bytes(),("stone sample changed",stone)
    assert b'engraving-hero' not in read_live("grabados.html",attempt), "removed hero block reappeared"
    # Verify the five exact crops of the approved visual, without published staging files.
    for name,size,digest in (
      ("hero-velero",202704,"fc819c5244b1a387c91d5d1820caa5180799c76a9b1f3697190744acac16f0fc"),
      ("motivos-geometricos",145396,"8d9745d465b6727023f6cd3b5f236206d1849a4c854b75ee4d54cda247ee02c5"),
      ("paisajes",142576,"0cd067453ecf0d7eeb2ebeee4f4159adebace083c2a68c9ef3202708165e48f5"),
      ("elementos-naturales",147860,"f7a8cda7c9cdf02cf0f5cad4b19511c2626f75118b76f1fda0a915437aaf0493"),
      ("inspiracion-clasica",147818,"ef13564a21a9f5d499391aa81fde1f09062584f1ee18e0b18a4190c2f98c4a8c"),
    ):
        asset="assets/teselas/"+name+".webp"
        b=read_live(asset,attempt)
        assert len(b)==size and hashlib.sha256(b).hexdigest()==digest,(asset,"image differs from approved design")
    # Confirm that GitHub Pages serves exactly the full-resolution owner-approved files.
    for asset, sha, size in (
      ("assets/catalogo/conceptos/20261108/mesa-auxiliar-base-cruzada.png","ca4040d010f7268dc727ff15868408f1a76c78cba122fd71f55c7161ef5e1258",3624006),
      ("assets/catalogo/conceptos/20261108/mesa-parchis-taracea-piedra.png","2f9da44af9a54d0f19695cebd4dfaef5e8cea982894117ad46c08029f05dc054",3851042),
    ):
        data=read_live(asset,attempt)
        assert len(data)==size and hashlib.sha256(data).hexdigest()==sha,(asset,"invalid live HQ PNG")
    for name,digest,size in (
      ("ajedrez-blanco-negro.webp","fa5dace3fe083efe6f3c88e260d3d887ba9bd3951a045c5901c892182117b496",243856),
      ("ajedrez-blanco-verde.webp","4641587bd0f09621ca3a98766717d6f8bcee1ce2e66baa7a420cb6d13a4d3957",211498),
      ("ajedrez-blanco-rojo.webp","881943bf4d95937957576f663b8bed582767bd9c4ea14a06592eb04afea8f010",204944),
    ):
        target="assets/catalogo/conceptos/20261108/"+name
        data=read_live(target,attempt)
        assert len(data)==size and hashlib.sha256(data).hexdigest()==digest,(target,"published asset mismatch")
    script = read_live("catalogo-precios.js", attempt).decode("utf-8")
    for item in CROSS_BASE['images']:
        path=item['path']
        assert script.count(path)==1,('missing or duplicated cross-base render path',path)
        blob=read_live(path,attempt)
        assert len(blob)==item['size_bytes'] and blob[:4]==b'RIFF' and blob[8:12]==b'WEBP',('invalid live WebP size/type',path)
        assert hashlib.sha256(blob).hexdigest()==item['sha256'],('published cross-base WebP SHA-256 differs',path)
        sha=hashlib.sha1(b'blob '+str(len(blob)).encode('ascii')+b'\x00'+blob).hexdigest()
        assert sha==item['git_blob_sha'],('public cross-base render changed',path)
    for item in MEMORIAL["files"]:
        path = item["path"]
        assert path.startswith("assets/funerario/") and ".." not in Path(path).parts, ("unexpected memorial path", path)
        actual = read_live(path, attempt)
        assert len(actual) == item["bytes"] and hashlib.sha256(actual).hexdigest() == item["sha256"], ("memorial asset mismatch", path)
    for item in STONE_METAL['images']:
        path=item['path']
        assert script.count(path)==1,('stone-and-metal image mapping missing or duplicated',path)
        actual=read_live(path,attempt)
        assert len(actual)==item['size_bytes'] and hashlib.sha256(actual).hexdigest()==item['sha256'],('stone-and-metal live image differs from manifest',path)
        assert actual[:4]==b'RIFF' and actual[8:12]==b'WEBP',('stone-and-metal asset is not WebP',path)
    for item in REVISIONS:
        rel=item["path"]
        assert rel.startswith("assets/catalogo/revisiones/20261013/") and ".." not in Path(rel).parts
        assert script.count(rel)==1,("revised image not referenced",rel)
        blob=read_live(rel, attempt)
        assert len(blob)==item["size_bytes"] and hashlib.sha256(blob).hexdigest()==item["sha256"],("revised image hash mismatch",rel)
    for item in TRAVERTINE:
        path=item["path"]
        assert path=='assets/catalogo/revisiones/20261013/travertino-seleccion/'+item['product_id']+'__travertino.png'
        assert script.count(path)==1,('new travertine missing in mapping',path)
        blob=read_live(path,attempt)
        assert len(blob)==item['size_bytes'] and hashlib.sha256(blob).hexdigest()==item['sha256'],('new travertine SHA-256',path)
    for i in EXTRA_TRAVERTINE:
        p=i['path']
        assert p=='assets/catalogo/revisiones/20261013/travertino-extra-seleccion/'+i['product_id']+'__travertino.png'
        assert script.count(p)==1,('extra travertine mapping',p)
        b=read_live(p,attempt)
        assert len(b)==i['size_bytes'] and hashlib.sha256(b).hexdigest()==i['sha256'],('extra travertine SHA-256',p)
    for x in MESA_AUX_PHOTOS:
        rel=x['path']
        assert rel=='assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__'+x['stone_id']+'.png'
        assert script.count(rel)==1,('mesa auxiliar original missing',rel)
        data=read_live(rel,attempt)
        assert len(data)==x['size_bytes'] and hashlib.sha256(data).hexdigest()==x['sha256'],('mesa auxiliar original SHA256',rel)
    for x in MESA_BAL_PHOTOS:
        rel=x['path']
        assert rel=='assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__'+x['stone_id']+'.png'
        assert script.count(rel)==1,('Mesa auxiliar baldas mapping',rel)
        data=read_live(rel,attempt)
        assert len(data)==x['size_bytes'] and hashlib.sha256(data).hexdigest()==x['sha256'],('Mesa auxiliar baldas SHA-256',rel)
    for item in MACETERO8:
        rel=item['path']
        assert rel=='assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__'+item['stone_id']+'.png'
        assert script.count(rel)==1,('Macetero mapping missing',rel)
        b=read_live(rel,attempt)
        assert b[:8]==bytes((137,80,78,71,13,10,26,10))
        assert (int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big'))==(1024,1536)
        assert len(b)==item['size_bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'],('Macetero public SHA-256',rel)
    for item in BANDEJA8:
        rel=item['path']
        assert script.count(rel)==1,('Bandeja selection missing',rel)
        b=read_live(rel,attempt)
        assert len(b)==item['size_bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'],('Bandeja SHA256',rel)
    for item in NEW80:
        rel='assets/catalogo/revisiones/20261015/lote-80-originales/'+item['filename']
        assert script.count(rel)==1,('missing new mapping',rel)
        b=read_live(rel,attempt)
        assert len(b)==item['size_bytes'] and hashlib.sha256(b).hexdigest()==item['source_sha256'],('original SHA256',rel)
    for item in ITEMS:
        rel = item["path"]
        if not rel.startswith("assets/catalogo/variantes/") or ".." in Path(rel).parts:
            raise AssertionError(f"Unexpected manifest path: {rel}")
        data = read_live(rel, attempt)
        if len(data) != item["size_bytes"]:
            raise AssertionError(f"{rel}: unexpected file size")
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise AssertionError(f"{rel}: SHA-256 differs from original")

REVISIONS = json.loads((ROOT/'docs/IMPORTACION_CONSOLA_ESC_20261013.json').read_text())['images']
TRAVERTINE = json.loads((ROOT/'docs/TRAVERTINO_7_REVISION_20261013.json').read_text())['images']
assert len(TRAVERTINE)==7 and len({x['product_id'] for x in TRAVERTINE})==7
EXTRA_TRAVERTINE=json.loads((ROOT/'docs/TRAVERTINO_7_EXTRAS_INTEGRACION_20261013.json').read_text())['images']
assert len(EXTRA_TRAVERTINE)==7 and len({x['product_id'] for x in EXTRA_TRAVERTINE})==7
REVISIONS=[i for i in REVISIONS if i['kind']=='material_variant']
assert len(REVISIONS)==9
PLANS=json.loads((ROOT/'docs/PLANOS_R2.json').read_text())
assert len(PLANS)==26 and len({p['product_id'] for p in PLANS})==26

MESA_AUX_PHOTOS=json.loads((ROOT/'docs/MESA_AUX_PED_8_VARIANTES_20261013.json').read_text(encoding='utf-8'))['images']
assert len(MESA_AUX_PHOTOS)==8 and len({x['stone_id'] for x in MESA_AUX_PHOTOS})==8

MESA_BAL_PHOTOS=json.loads((ROOT/'docs/MESA_AUX_BAL_8_VARIANTES_20261014.json').read_text(encoding='utf-8'))['images']
assert len(MESA_BAL_PHOTOS)==8 and {x['stone_id'] for x in MESA_BAL_PHOTOS}=={'caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}

NEW80=json.loads((ROOT/'docs/LOTE_80_ORIGINALES_20261015.json').read_text(encoding='utf-8'))['images']
assert len(NEW80)==80 and len({(i['product_id'],i['stone_id']) for i in NEW80})==80

BANDEJA8=json.loads((ROOT/'docs/BANDEJA_8_SELECCION_20261015.json').read_text(encoding='utf-8'))['images']
assert len(BANDEJA8)==8 and {i['stone_id'] for i in BANDEJA8}=={'caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}

MACETERO8=json.loads((ROOT/'docs/MACETERO_8_SELECCION_20261015.json').read_text(encoding='utf-8'))['images']
assert len(MACETERO8)==8 and {i['stone_id'] for i in MACETERO8}=={'caliza','macael','carrara','marquina','granito','cuarcita','calacatta','verde-alpi'}

ANGULAR = json.loads((ROOT/'docs/catalogo/angular.json').read_text(encoding='utf-8'))
assert len(ANGULAR)==23

for attempt in range(1, 25):
    try:
        check(attempt)
        script=read_live('catalogo-precios.js',attempt).decode('utf-8')
        for p in PLANS:
            source=read_live('grabados.html',attempt).decode('utf-8') if p['product_id']=='pisapapeles' else script
            assert p['path'] in source, 'stale drawing map'
            data=read_live(p['path'],attempt)
            assert len(data)==p['size_bytes'] and hashlib.sha256(data).hexdigest()==p['sha256'], 'drawing SHA-256 mismatch'

        for model in ANGULAR:
            prefix='assets/catalogo/angular/'+model['product_id']
            assert prefix+'.png' in script
            for suffix in ['.png', '.pdf'] + ['__'+stone+'.webp' for stone in sorted(STONE_METAL_IDS)]:
                blob=read_live(prefix+suffix,attempt)
                assert hashlib.sha256(blob).hexdigest()==model['assets'][suffix], (prefix,suffix)
        print("PASS: seven HTML views, CSS/JS, memorial configurator, 148 memorial assets, 207 Angular images, 23 Angular drawings and PDFs, and catalog source images hash-verified.", flush=True)
        sys.exit(0)
    except (AssertionError, URLError, HTTPError, TimeoutError, UnicodeDecodeError) as exc:
        print(f"WAIT {attempt}/24: {exc}", flush=True)
        if attempt < 24:
            time.sleep(10)
raise SystemExit("FAIL: public GitHub Pages did not pass release verification.")

