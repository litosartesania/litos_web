# Configurador funerario por capas · revisión 17/10/2026

## 2026-10-18 · Retirada de cinco motivos devocionales de calidad insuficiente

Tras revisión visual del propietario, los cinco dibujos religiosos incorporados en fase 2 no son aceptables como ejemplos de grabado funerario. Se **retiran del selector público**, sin borrar los recursos originales del repositorio ni atribuir aprobación artística a los dibujos revisados de PR #57.

- IDs suspendidos: `madre`, `corona`, `ala`, `orantes`, `palomamedallon`. Registro `publicSelectable: false` y `commercialReady: false`, con motivo explícito `visualReview`. Los **14** motivos de la fase 2 conservan `commercialReady: false`.
- La categoría «Imágenes religiosas» deja de aparecer en la galería y las cinco entradas se excluyen del selector. El control avanzado se muestra inhabilitado e informa de que la nueva colección está en preparación. No se altera el selector de cruces, florales, marcos y separadores, ni las composiciones técnicas guardadas.
- El compositor también rechaza un recurso suspendido aunque se manipule el estado del navegador. El motor de texto, materiales y exportación PNG sigue operativo con motivos visibles permitidos.
- Se actualizan catálogo, bundle autónomo, SHA-256 del manifiesto, generador UI, tests Chromium y verificador de despliegue; los scripts reciben nueva versión de caché.
- **No se han sustituido estos dibujos por fotografía real alguna**. Los cinco candidatos pictóricos de alta resolución creados previamente siguen en revisión por separado y no se han publicado en esta fase. Los SVG suspendidos continúan siendo recursos genéricos públicos por razones de compatibilidad histórica; ocultar un elemento del selector no lo convierte en privado.
- Próximo trabajo: probar nuevos recursos rasterizados genéricos, con transparencia verificada, acabados gris/negro/blanco y escala comercial orientativa; comprobar detalle en miniatura, placa y PNG. No copiar fotografías originales de clientes.


## Revisión posterior a PR #56 · selector ancho e ilustraciones (rama aislada)

La PR #56 está fusionada y publicada como prototipo orientativo; la nueva rama `work/funerario-legibilidad-galeria-20261018` **no está fusionada ni publicada**. A partir de las observaciones visuales del propietario se reorganiza la interfaz: la selección de piedra, variante, modelo, composición y fuente, más una galería horizontal con miniaturas y aviso de validación, se sitúa sobre una vista de piedra a mayor ancho. Los detalles quedan por debajo en un panel de dos columnas en escritorio y una en móvil. No se duplican controles ni IDs; se trasladan los DOM existentes al iniciar.

Las cinco ilustraciones religiosas de la fase 2 se redibujaron como vectores propios con jerarquía de líneas y detalles más propios de incisión. Se conservaron los mismos IDs, rutas, SVG transparentes y metadatos `commercialReady: false`. No son grabados de fabricación ni fotos originales y requieren validación artística del taller; los otros nueve recursos nuevos tampoco están aprobados comercialmente. Se actualizó el manifiesto SHA-256 y el paquete autónomo de recursos, y el generador deja de sobrescribir los SVG ya refinados.

Protección añadida: cuando un texto se trunca o un layout no admite una capa seleccionada, el compositor indica esa situación y la descarga PNG queda deshabilitada; cambiar de layout no puede ocultar silenciosamente la imagen religiosa. Las selecciones y textos siguen siendo solo locales, sin envío externo. Pendiente de QA en CI, revisión visual en dispositivos reales y contraste del aspecto de los grabados con pruebas físicas.


## Continuación fase 2 · 18/10/2026

Esta sección actualiza el inventario y las pruebas de la revisión anterior; las cifras históricas más abajo describen el estado de la fase 1. Rama `work/funerario-fase2-20261018` basada en `main` tras la fusión de PR #55. Preparada para PR de revisión; **sin permiso para fusionar o desplegar esta fase**.

El inventario fotográfico privado y sus límites están en [la auditoría despersonalizada](FUNERARIO_AUDITORIA_FOTOGRAFICA_FASE2.md). El catálogo aumenta de **19 a 33 ornamentos** mediante 14 SVG originales y genéricos: 3 cruces, 5 figuras religiosas, 2 flores, 2 marcos y 2 separadores. Se agregan composiciones «Imagen a la izquierda» y «Medallón superior», pasando de cuatro a **seis**. Los 14 candidatos declaran `commercialReady: false`; son conceptos pendientes de revisión visual y técnica del taller.

El selector visual muestra miniaturas locales, categorías, nombre y estado de selección. Permite una imagen devocional y un motivo complementario en zonas separadas además de cruz, flor, marco y separador. La escala/posición se ajusta dentro de zonas acotadas. El texto largo advierte cuando no cabe a un tamaño mínimo legible, en vez de seguir reduciéndose. Las opciones y el texto continúan solo en memoria del navegador; la exportación PNG es local.

Para reconstruir **esta** fase, ejecutar `node tools/define-funerario-catalog.mjs` seguido de `node tools/extend-funerario-phase2.mjs`, y después los builders de UI, recursos, sitio, preview funeraria y `node tools/build-funerario-gallery.mjs`. La galería autónoma `preview/LITOS_BIBLIOTECA_FUNERARIA_FASE2.html` y el configurador autónomo se adjuntan como artefactos de CI a la PR. El manifiesto tiene **60 archivos** (14 texturas, 33 SVG, 6 fuentes, 6 licencias y catálogo JSON); cada SVG nuevo se audita por contenido ejecutable y dependencia remota.

Validación local de fase 2: build allowlist, auditoría estática y de publicación, 1080 composiciones en Chromium (360 × 390/768/1440 px), descarga PNG, privacidad/red, y 15 vistas generales en las tres anchuras: PASS. Esta prueba no equivale a validación comercial de materiales, fabricación, Safari/iPhone físico ni despliegue público. Las 14 texturas se conservaron para no degradar una aproximación no calibrada; la corrección de grabado en esta iteración se concentra en legibilidad, posición y advertencia de exceso de texto.

Estado: prototipo funcional para revisión. Rama `work/funerario-capas-20261017`, basada en el commit `b6f33a23` de la PR #54. No autoriza fusión ni despliegue.

## Implementado

- Motor SVG con superficie, geometría, símbolos, ornamentos, texto y efectos separados. Las selecciones permanecen en memoria al cambiar material, modelo, composición o acordeón.
- Cinco geometrías propias: nicho recto, doble con pilastras/cornisa/repisa, columbario cuadrado, portada con arco y losa horizontal de panteón. El nicho utiliza **97/80 = 1,2125** como proporción conceptual. Ninguna geometría define medidas, espesores o anclajes de fabricación.
- Siete materiales, dos recreaciones originales por material. Los mapas son superficies limpias, sin nombres, grabados, símbolos ni herrajes. Geometría y fijaciones opcionales se construyen aparte.
- 19 ornamentos originales SVG: cinco cruces, cuatro separadores, cuatro marcos, tres motivos florales y tres símbolos. Cada categoría admite «Ninguno». Cruz y motivo floral/simbólico tienen escala y posición dentro de zonas reservadas. El marco y los separadores siguen las zonas de la composición.
- Cinco campos independientes: encabezado, denominación, fechas opcionales, epitafio y texto adicional. Contenido, visibilidad, tamaño, interlineado y alineación editables; ajuste de líneas y tamaño según el espacio disponible.
- Cuatro composiciones: centrado clásico, cruz lateral, ornamento superior, texto con separadores. Las zonas de texto y motivos no se superponen.
- Siete elecciones de acabado: automático según piedra, inciso oscuro, inciso claro, blanco, gris/plateado, dorado y relieve suave. Efectos visuales moderados, sin afirmar técnicas de fabricación disponibles.
- PNG local de 2000 × 2000 con material, ornamentos, fuente activa e inscripción; archivo genérico `LITOS-simulacion-orientativa.png`, con aviso de simulación. El grabado usa las mismas fuentes ya cargadas para evitar sustituciones al exportar.
- Interfaz Luz rasante, controles de teclado y táctiles, vista previa fija mientras se editan los controles. Todos los recursos se sirven localmente; el archivo autónomo funciona sin red.

## Materiales: disponibilidad y límites

| Material | Recursos disponibles | Contraste de denominación y aspecto | Pendiente |
| --- | --- | --- | --- |
| Negro Sudáfrica | A y B | [Grupimar](https://grupimar.es/granitos/negro-sudafrica-impala/): fondo gris intenso y grano más claro | Ajustar escala/tono del grano a muestra LITOS |
| Negro Absoluto | A y B | [Cupa Stone](https://www.cupastone.es/productos/negro-absoluto/): negro muy uniforme | Confirmar variedad y pulido del proveedor |
| Negro Tezal | A y B | [Grupimar](https://grupimar.es/granitos/granito-negro-tezal/): gris, negro y blanco de grano medio | Validar tamaño de cristales y tono |
| Blanco Macael | A y B | [Mármoles de Macael](https://www.marmolesmacael.com/catalogo): blanco cristalino con vetas grises ocasionales | Validar veta y selección de tabla |
| Blanco Italia | A y B, provisionales | [Grupo Carmena](https://grupocarmenamarmoles.com/catalogo/marmol-blanco-italia/): confirma denominación comercial; la evidencia no identifica una variedad única | **Identificar piedra exacta y sustituir recreaciones si no corresponden** |
| Blanco Champagne | A y B | [Arteaco](https://arteaco.es/home/materiales/granito/gblanco/blancochampagne/): granito blanco grisáceo con grano negro/gris | Validar distribución y grano; no interpretarlo como mármol crema |
| Gris Quintana | A y B | [Canteras Agustín Tena](https://canterasagustintena.com/gris-quintana/): granito gris de cantera propia | Validar selección, tono y acabado |
| Travertino | A y B | [Familia de travertinos de Levantina](https://www.levantina.com/producto/travertino/). Beige veteado en A y de aspecto más uniforme en B | Contrastar el color, el poro y el acabado con una muestra del taller |

Los 16 WebP son **recreaciones digitales orientativas**. La escala del grano, las vetas y el brillo requieren contraste con muestras del taller. Las catorce primeras texturas proceden de siete celdas de cada uno de los dos atlas de 4 × 2. Las dos de travertino se generaron por separado y se guardaron en `assets/funerario/materiales/travertino-1.webp` y `travertino-2.webp`. La octava celda de cada atlas sigue sin utilizarse.

## Tipografías y licencias

La documentación anónima existente recoge Aldine, Remus, Inglesa, Cataneo, Redonda y Gótica, pero **no aporta fuentes digitales originales o muestras suficientes para demostrar equivalencia**. No se han consultado repositorios internos ni otros proyectos personales, ni se han importado matrices privadas; las fuentes libres proceden del repositorio público oficial de Google Fonts.

| Referencia histórica | Fuente digital real | Etiqueta del selector |
| --- | --- | --- |
| Aldine | EB Garamond | Serif clásica · aproximación |
| Remus | Cinzel | Capital romana · aproximación |
| Inglesa | Great Vibes | Caligráfica · aproximación |
| Cataneo | Libre Baskerville Italic | Itálica · aproximación |
| Redonda | Noto Sans | Sans redonda · aproximación visual |
| Gótica | UnifrakturMaguntia | Fractura · aproximación |

Las seis fuentes se distribuyen con SIL Open Font License 1.1. Se conservan los seis archivos `*-OFL.txt`, con sus titulares y condiciones, junto a los WOFF2; los seis textos de licencia también acompañan las fuentes embebidas en la vista autónoma. Origen: [repositorio oficial Google Fonts](https://github.com/google/fonts/tree/main/ofl), directorios identificados en `catalogo.json`. Se usa el subconjunto latino, con acentos y ñ; otros alfabetos pueden recurrir a sustituciones del navegador. No hay Google Fonts ni CDN en ejecución: los bytes están embebidos en el paquete local.

## Archivos y reproducción

- `funerario.html`, `styles.css`: integración en el estudio existente; navegación y catálogo previo conservados.
- `funerario-personalizador.js`: controles y estado efímero.
- `funerario-compositor.js`: motor SVG, coordenadas, zonas, texto y acabados.
- `funerario-exportar.js`: descarga PNG local.
- `funerario-recursos.js`: paquete determinista de imágenes, fuentes y vectores.
- `assets/funerario/`: 14 texturas, 19 SVG, 6 fuentes, 6 licencias y catálogo JSON; 46 archivos con hashes en `FUNERARIO_ASSETS_MANIFEST.json`.
- `tools/define-funerario-catalog.mjs`, `build-funerario-ui.mjs`, `build-funerario-resources.mjs`: fuentes editables del catálogo, estructura de controles y empaquetado. `prepare-funerario-assets.py` solo empaqueta atlas originales y requiere Pillow al preparar nuevos recursos.
- `scripts/stage-funerario.py`: copia exclusivamente recursos permitidos y verificados por hash, sin copiar directorios completos.
- `scripts/funerario-scenarios.js`, `qa-funerario.py`: escenarios de aceptación compartidos y ejecución Chromium en CI.
- `tools/build-funerario-preview.mjs`: vista previa autónoma del configurador. El builder general conserva también la navegación entre las cinco páginas.

Preparar, sin publicar:

```sh
node tools/define-funerario-catalog.mjs
node tools/build-funerario-ui.mjs
node tools/build-funerario-resources.mjs
sh scripts/build-site.sh
python3 scripts/check-site.py _site
python3 scripts/check-funerario.py
node --check script.js
node --check funerario-compositor.js
node --check funerario-personalizador.js
node --check funerario-exportar.js
node tools/build-preview.mjs
node tools/build-standalone.mjs
node tools/build-funerario-preview.mjs
python3 scripts/check-preview.py preview
python3 scripts/visual-qa.py
python3 scripts/qa-funerario.py
```

Los dos últimos comandos requieren Playwright/Chromium. El motor del visitante no necesita paquetes ni servidor. El HTML autónomo se abre en un navegador; algunos visores de adjuntos desactivan JavaScript.

## Validación ejecutada

- Build y auditoría estática, allowlist de 298 archivos y hashes de recursos anteriores: PASS.
- Sintaxis de todos los módulos nuevos y `script.js`: PASS. Sintaxis Python: PASS.
- Escenarios compartidos ejecutados en Chromium a **390, 768 y 1440 px**: 240 composiciones por anchura, **720 en total** (5 modelos × 4 layouts × 6 fuentes × textos corto/largo). Se comprueban cajas reales de texto, límites y separación de texto/símbolos.
- Selección de 7 materiales × 2 variantes, 19 ornamentos activados/eliminados, seis fuentes, acabados, posición/escala, ocultar/restaurar campos, alineación y texto literal potencialmente hostil: PASS.
- Teclado en las tres anchuras y apertura táctil a 390 px: PASS. Exportación PNG descargada en las tres anchuras: PASS.
- Comparación de PNG y SVG visible para serif, caligráfica y fractura: diferencia media RGB aproximada **0,96–1,17 sobre 255**, con antialiasing y sombreado distintos. Misma fuente y disposición. No se afirma identidad de píxel.
- Regresión de las cinco páginas a las tres anchuras (15 vistas), imágenes y menú: PASS; 21 fichas de mobiliario y selector de granito conservados. Cero errores JavaScript, cero desbordamientos y cero solicitudes HTTP externas en estas pruebas.
- Vistas autónomas general y funeraria: PASS; la funeraria inicializa con **cero solicitudes de red**.
- No se afirma haber probado Safari/WebKit o dispositivos físicos. La ejecución de CI reproduce el runner Python en Linux; el control local de Chromium se ejecutó mediante el navegador de pruebas, porque el sandbox impide lanzar otro proceso Chromium desde el terminal.

## Privacidad y reversibilidad

Sin fotografías originales, retratos, pedidos, inscripciones reales, correos privados, facturas, enlaces internos o datos del visitante en archivos/commits. Solo texto genérico de demostración y datos técnicos públicos. Los nombres de autores en licencias se conservan por obligación de atribución.

El estado de controles e inscripción vive en memoria. No usa almacenamiento web, cookies, URL, registros, analítica, formularios o llamadas de red. Solo una descarga explícita contiene lo escrito. Los campos se insertan como texto, nunca como HTML. Los SVG importados proceden exclusivamente de los 19 vectores del catálogo, no de entradas del visitante.

Se conservan los binarios y precios anteriores del catálogo y no se alteran procesos internos. Reversión mediante los commits de esta rama; sin push forzado. No se ejecuta Pages, no se fusiona y no se modifica `main`. Las condiciones legales anteriores no se reinterpretan ni se alteran en esta fase.

## Pendientes antes de considerarlo definitivo

1. Validación visual de la interfaz y de los 14 mapas con muestras despersonalizadas de piedra; sustituir cualquier recreación que no represente el material.
2. Identificar la variedad exacta de Blanco Italia y las fuentes/matrices reales con su licencia; la equivalencia histórica sigue sin demostrarse.
3. Confirmar geometrías, medidas y técnicas disponibles mediante documentación técnica de taller. Los modelos no son planos constructivos.
4. Revisar la experiencia en Safari/iPhone/iPad reales y aprobar la publicación expresamente.

El prototipo satisface la composición interactiva por capas sin regeneración de imágenes en cada cambio. No satisface todavía una certificación fotográfica o de fabricación.

## Fase 3 · extensión figurativa aprobada para simulación, 18/10/2026

El motor acepta ocho WebP con fondo transparente como capas figurativas, con tamaño y relación de aspecto reales. La figura se muestra opaca sobre cada piedra y recibe una sombra de contacto simulada; la fuente permanece separada del acabado. Tres layouts añaden figura lateral grande, crucifijo lateral vertical y figura/medallón superior. El propietario aprobó estos once elementos para simulación pública: `publicSelectable:true`, `commercialReady:false`. Pages incluye las ocho imágenes completas y ocho miniaturas verificadas; el navegador carga la imagen completa al elegir el motivo, mientras el editor y la exportación PNG permanecen locales.

La cobertura visual, la tabla de candidatos, las capturas y las pruebas de exportación están en `FUNERARIO_FASE3_VALIDACION.md`; los hashes de las imágenes públicas están en `FUNERARIO_ASSETS_MANIFEST.json`. Ninguna imagen nueva es un trabajo del taller ni una propuesta de fabricación aprobada.
