/* Catálogo experimental. Solo lectura: sin red, formularios, pedidos ni datos personales.
 Estimación por material con el índice de la colección. Sensibilidad del 30 % supuesta.
 Los índices son €/m² de placas/revestimientos, no de bloque tallado.
 La mesa auxiliar de piedra y metal tiene una orientación base propia; no usa esa fórmula.
*/
(()=>{'use strict';const root=document.querySelector('.catalog-mobiliario');if(!root)return;
const {materials, selector, mark, priceByIndex, publishedPrice} = window.LitosPiedras;
const PARCHIS_ID='mesa-parchis-taracea-piedra';
const CROSS_BASE_ID='mesa-auxiliar-base-cruzada';
const STONE_METAL_ID='mesa-auxiliar-piedra-metal';
const STONE_METAL_PRICE_NOTE='Orientación inicial para la versión base; precio según piedra, medidas y acabado pendiente de validar. No es una oferta comercial.';
const products=[["mesa-comedor-oval","Mesa de comedor ovalada","Mesas",4600,"mesa-comedor","west","Mesa de gran formato con apoyos escultóricos",1],["mesa-comedor-red","Mesa de comedor redonda","Mesas",1600,"","west","Tablero circular y pedestal cilíndrico central; concepto visual",1],["mesa-comedor-rect","Mesa de comedor rectangular","Mesas",2700,"","west","Sobre rectangular de cantos redondeados y dos soportes cilíndricos de igual diámetro; concepto visual",1],["mesa-centro-mon","Mesa de centro monolítica","Mesas",2200,"mesa-centro","west","Centro de salón con presencia mineral",1],["mesa-centro-red","Mesa de centro circular","Mesas",2000,"","west","Centro de salón en formato circular",1],["mesa-aux-ped","Mesa auxiliar pedestal","Mesas",1200,"mesa-auxiliar","west","Sobre y apoyo mineral de pequeño formato",1],["mesa-aux-bal","Mesa auxiliar con baldas","Mesas",1050,"","west","Mesa de apoyo con dos superficies",1],["consola-esc","Consola escultórica","Consolas",3500,"consola","nat","Consola de volumen arquitectónico",1],["consola-rect","Consola recta","Consolas",2440,"","one","Consola de sobre rectangular",1],["banco-esc","Banco escultórico","Bancos",1900,"banco","bench","Banco de piedra con cantos orgánicos",1],["banco-rect","Banco lineal","Bancos",1900,"","bench","Asiento rectilíneo mineral, viabilidad pendiente",0],["lavabo-ped","Lavabo pedestal","Baño",2500,"lavabo","basin","Pieza de baño con taza y pie",1],["lavabo-sobre","Lavabo de sobreponer","Baño",310,"","san","Lavabo circular de travertino Ø40 cm",1],["encimera-bano","Encimera de baño","Baño",650,"","slab","Encimera suspendida con lavabo integrado; concepto visual",0],["encimera-cocina","Encimera de cocina","Arquitectura",1600,"","slab","Superficie de cocina; montaje no incluido",0],["balda","Balda / repisa de piedra","Arquitectura",250,"","bald","Pieza de balda con canto trabajado",0],["panel","Panel de revestimiento (m²)","Arquitectura",140,"","slab","Importe por m², no por objeto",0],["bandeja","Bandeja de piedra","Objetos",180,"","tray","Bandeja de travertino; comparable directo",1],["peana","Peana escultórica","Objetos",750,"","pedestal","Referente indirecto, precio modelado",0],["cuenco","Cuenco decorativo","Objetos",95,"","small","Pieza tallada pequeña, analogía de accesorio",0],["macetero","Macetero mineral","Objetos",360,"","slab","Macetero de piedra con olivo decorativo; concepto visual",0],["mesa-auxiliar-base-cruzada","Mesa auxiliar de piedra con base cruzada","Mesas",1100,"","","Tablero rectangular de piedra natural sobre dos apoyos verticales cruzados",0],["mesa-parchis-taracea-piedra","Mesa de parchís en piedra natural","Mesas",4500,"","","Mesa con tablero de taracea de piedra multicolor y estructura de madera oscura",0],["ajedrez-marmol","Juego de ajedrez de mármol","Objetos",345,"","chess","Tablero de mármol con piezas geométricas a juego",1],["mesa-auxiliar-piedra-metal","Mesa auxiliar de piedra y metal","Mesas",395,"","","Tapa y balda inferior de piedra natural sobre un bastidor metálico abierto de acabado bronce envejecido. Medidas de diseño orientativas: 60 × 45 × 61 cm (ancho × fondo × alto)",0]];
const links={"chess":"https://www.banounico.com/otros-unicos/121-ajedrez-de-marmol.html","west":"https://www.westwing.es/muebles/~travertino/","one":"https://www.1stdibs.com/es/muebles/mesas/mesas-de-consola/mesa-consola-contempor%C3%A1nea-de-travertino/id-f_40367552/","nat":"https://www.naturshome.es/producto/consola-de-travertino/","san":"https://www.sanitino.es/sapho-blok-lavabo-de-piedra-de-400-mm-de-diametro-travertino-beige-pulido-2401-01","tray":"https://t-domecq.com/producto/bandeja-rectangular-con-bordes-de-travertino/","slab":"https://preciom2.com/guias/revestimientos/piedra-natural/","pedestal":"https://www.1stdibs.com/es/muebles/mesas/pedestales/pedestal-de-m%C3%A1rmol-travertino-redondo-facetado-italiano-de-mediados-del-siglo-xx-mina/id-f_34574532/","basin":"https://www.leroymerlin.es/productos/banos/lavabos/lavabo-sobreponer/lavabos-de-travertino-p.html","bench":"https://artemest.com/es-es/products/banco-de-exterior-de-piedra-travertino-gris-tempore","bald":"https://memorialspain.com/products/marmol-blanco-macael-pulido-lapida-columbario","small":"https://www2.hm.com/es_es/productpage.1216320002.html"};
const grid=root.querySelector('.piece-grid');
const sourcePhotos=[...grid.querySelectorAll('.piece-photos')];
const imageSources=Object.fromEntries(['mesa-comedor','mesa-centro','consola','banco','lavabo','mesa-auxiliar'].map((name,i)=>[name,sourcePhotos[i]?.outerHTML]));
const filters=[...root.querySelectorAll('[data-category-filter]')];
const formatter=new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR',maximumFractionDigits:0});
const stoneMetalPrice='Desde '+formatter.format(395);
const safe=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
// Only files that passed source-image and material-specific visual QA belong here.
// Only manifest-verified image paths are approved; never substitute a procedural tint.
const approvedVariants=Object.freeze({"consola-esc__travertino":"assets/catalogo/revisiones/20261013/variantes/consola-esc__travertino.png","consola-esc__macael":"assets/catalogo/revisiones/20261013/variantes/consola-esc__macael.png","consola-esc__verde-alpi":"assets/catalogo/revisiones/20261013/variantes/consola-esc__verde-alpi.png","consola-esc__granito":"assets/catalogo/revisiones/20261013/variantes/consola-esc__granito.png","consola-esc__marquina":"assets/catalogo/revisiones/20261013/variantes/consola-esc__marquina.png","banco-esc__travertino":"assets/catalogo/variantes/banco-esc__travertino.png","banco-esc__macael":"assets/catalogo/variantes/banco-esc__macael.png","banco-esc__verde-alpi":"assets/catalogo/variantes/banco-esc__verde-alpi.png","banco-esc__granito":"assets/catalogo/variantes/banco-esc__granito.png","banco-esc__marquina":"assets/catalogo/variantes/banco-esc__marquina.png","consola-esc__caliza":"assets/catalogo/revisiones/20261013/variantes/consola-esc__caliza.png","consola-esc__carrara":"assets/catalogo/revisiones/20261013/variantes/consola-esc__carrara.png","consola-esc__cuarcita":"assets/catalogo/revisiones/20261013/variantes/consola-esc__cuarcita.png","consola-esc__calacatta":"assets/catalogo/revisiones/20261013/variantes/consola-esc__calacatta.png","banco-esc__caliza":"assets/catalogo/variantes/banco-esc__caliza.png","banco-esc__carrara":"assets/catalogo/variantes/banco-esc__carrara.png","banco-esc__cuarcita":"assets/catalogo/variantes/banco-esc__cuarcita.png","banco-esc__calacatta":"assets/catalogo/variantes/banco-esc__calacatta.png","mesa-comedor-oval__travertino":"assets/catalogo/variantes/mesa-comedor-oval__travertino.png","mesa-comedor-oval__caliza":"assets/catalogo/variantes/mesa-comedor-oval__caliza.png","mesa-comedor-oval__macael":"assets/catalogo/variantes/mesa-comedor-oval__macael.png","mesa-comedor-oval__carrara":"assets/catalogo/variantes/mesa-comedor-oval__carrara.png","mesa-comedor-oval__marquina":"assets/catalogo/variantes/mesa-comedor-oval__marquina.png","mesa-comedor-oval__granito":"assets/catalogo/variantes/mesa-comedor-oval__granito.png","mesa-comedor-oval__cuarcita":"assets/catalogo/variantes/mesa-comedor-oval__cuarcita.png","mesa-comedor-oval__calacatta":"assets/catalogo/variantes/mesa-comedor-oval__calacatta.png","mesa-comedor-oval__verde-alpi":"assets/catalogo/variantes/mesa-comedor-oval__verde-alpi.png","mesa-comedor-red__travertino":"assets/catalogo/variantes/mesa-comedor-red__travertino.png","mesa-comedor-red__caliza":"assets/catalogo/variantes/mesa-comedor-red__caliza.png","mesa-comedor-red__macael":"assets/catalogo/variantes/mesa-comedor-red__macael.png","mesa-comedor-red__carrara":"assets/catalogo/variantes/mesa-comedor-red__carrara.png","mesa-comedor-red__marquina":"assets/catalogo/variantes/mesa-comedor-red__marquina.png","mesa-comedor-red__granito":"assets/catalogo/variantes/mesa-comedor-red__granito.png","mesa-comedor-red__cuarcita":"assets/catalogo/variantes/mesa-comedor-red__cuarcita.png","mesa-comedor-red__calacatta":"assets/catalogo/variantes/mesa-comedor-red__calacatta.png","mesa-comedor-red__verde-alpi":"assets/catalogo/variantes/mesa-comedor-red__verde-alpi.png","mesa-comedor-rect__travertino":"assets/catalogo/variantes/mesa-comedor-rect__travertino.png","mesa-comedor-rect__caliza":"assets/catalogo/variantes/mesa-comedor-rect__caliza.png","mesa-comedor-rect__macael":"assets/catalogo/variantes/mesa-comedor-rect__macael.png","mesa-comedor-rect__carrara":"assets/catalogo/variantes/mesa-comedor-rect__carrara.png","mesa-comedor-rect__marquina":"assets/catalogo/variantes/mesa-comedor-rect__marquina.png","mesa-comedor-rect__granito":"assets/catalogo/variantes/mesa-comedor-rect__granito.png","mesa-comedor-rect__cuarcita":"assets/catalogo/variantes/mesa-comedor-rect__cuarcita.png","mesa-comedor-rect__calacatta":"assets/catalogo/variantes/mesa-comedor-rect__calacatta.png","mesa-comedor-rect__verde-alpi":"assets/catalogo/variantes/mesa-comedor-rect__verde-alpi.png","mesa-centro-mon__travertino":"assets/catalogo/variantes/mesa-centro-mon__travertino.png","mesa-centro-mon__caliza":"assets/catalogo/variantes/mesa-centro-mon__caliza.png","mesa-centro-mon__macael":"assets/catalogo/variantes/mesa-centro-mon__macael.png","mesa-centro-mon__carrara":"assets/catalogo/variantes/mesa-centro-mon__carrara.png","mesa-centro-mon__marquina":"assets/catalogo/variantes/mesa-centro-mon__marquina.png","mesa-centro-mon__granito":"assets/catalogo/variantes/mesa-centro-mon__granito.png","mesa-centro-mon__cuarcita":"assets/catalogo/variantes/mesa-centro-mon__cuarcita.png","mesa-centro-mon__calacatta":"assets/catalogo/variantes/mesa-centro-mon__calacatta.png","mesa-centro-mon__verde-alpi":"assets/catalogo/variantes/mesa-centro-mon__verde-alpi.png","mesa-centro-red__travertino":"assets/catalogo/variantes/mesa-centro-red__travertino.png","mesa-centro-red__caliza":"assets/catalogo/variantes/mesa-centro-red__caliza.png","mesa-centro-red__macael":"assets/catalogo/variantes/mesa-centro-red__macael.png","mesa-centro-red__carrara":"assets/catalogo/variantes/mesa-centro-red__carrara.png","mesa-centro-red__marquina":"assets/catalogo/variantes/mesa-centro-red__marquina.png","mesa-centro-red__granito":"assets/catalogo/variantes/mesa-centro-red__granito.png","mesa-centro-red__cuarcita":"assets/catalogo/variantes/mesa-centro-red__cuarcita.png","mesa-centro-red__calacatta":"assets/catalogo/variantes/mesa-centro-red__calacatta.png","mesa-centro-red__verde-alpi":"assets/catalogo/variantes/mesa-centro-red__verde-alpi.png","mesa-aux-ped__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/mesa-aux-ped__travertino.png","mesa-aux-bal__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/mesa-aux-bal__travertino.png","lavabo-ped__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/lavabo-ped__travertino.png","lavabo-sobre__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/lavabo-sobre__travertino.png","bandeja__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/bandeja__travertino.png","cuenco__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/cuenco__travertino.png","balda__travertino":"assets/catalogo/revisiones/20261013/travertino-seleccion/balda__travertino.png","consola-rect__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/consola-rect__travertino.png","banco-rect__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/banco-rect__travertino.png","encimera-bano__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/encimera-bano__travertino.png","encimera-cocina__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/encimera-cocina__travertino.png","panel__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/panel__travertino.png","peana__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/peana__travertino.png","macetero__travertino":"assets/catalogo/revisiones/20261013/travertino-extra-seleccion/macetero__travertino.png","mesa-aux-ped__caliza":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__caliza.png","mesa-aux-ped__macael":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__macael.png","mesa-aux-ped__carrara":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__carrara.png","mesa-aux-ped__marquina":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__marquina.png","mesa-aux-ped__granito":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__granito.png","mesa-aux-ped__cuarcita":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__cuarcita.png","mesa-aux-ped__calacatta":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__calacatta.png","mesa-aux-ped__verde-alpi":"assets/catalogo/revisiones/20261013/mesa-aux-ped-8-seleccion/mesa-aux-ped__verde-alpi.png","mesa-aux-bal__caliza":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__caliza.png","mesa-aux-bal__macael":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__macael.png","mesa-aux-bal__carrara":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__carrara.png","mesa-aux-bal__marquina":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__marquina.png","mesa-aux-bal__granito":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__granito.png","mesa-aux-bal__cuarcita":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__cuarcita.png","mesa-aux-bal__calacatta":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__calacatta.png","mesa-aux-bal__verde-alpi":"assets/catalogo/revisiones/20261014/mesa-aux-bal-8-seleccion/mesa-aux-bal__verde-alpi.png","balda__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__calacatta.png","balda__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__caliza.png","balda__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__carrara.png","balda__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__cuarcita.png","balda__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__granito.png","balda__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__macael.png","balda__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__marquina.png","balda__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/balda__verde-alpi.png","banco-rect__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__calacatta.png","banco-rect__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__caliza.png","banco-rect__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__carrara.png","banco-rect__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__cuarcita.png","banco-rect__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__granito.png","banco-rect__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__macael.png","banco-rect__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__marquina.png","banco-rect__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/banco-rect__verde-alpi.png","consola-rect__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__calacatta.png","consola-rect__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__caliza.png","consola-rect__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__carrara.png","consola-rect__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__cuarcita.png","consola-rect__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__granito.png","consola-rect__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__macael.png","consola-rect__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__marquina.png","consola-rect__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/consola-rect__verde-alpi.png","cuenco__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__calacatta.png","cuenco__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__caliza.png","cuenco__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__carrara.png","cuenco__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__cuarcita.png","cuenco__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__granito.png","cuenco__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__macael.png","cuenco__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__marquina.png","cuenco__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/cuenco__verde-alpi.png","encimera-bano__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__calacatta.png","encimera-bano__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__caliza.png","encimera-bano__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__carrara.png","encimera-bano__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__cuarcita.png","encimera-bano__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__granito.png","encimera-bano__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__macael.png","encimera-bano__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__marquina.png","encimera-bano__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-bano__verde-alpi.png","encimera-cocina__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__calacatta.png","encimera-cocina__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__caliza.png","encimera-cocina__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__carrara.png","encimera-cocina__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__cuarcita.png","encimera-cocina__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__granito.png","encimera-cocina__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__macael.png","encimera-cocina__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__marquina.png","encimera-cocina__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/encimera-cocina__verde-alpi.png","lavabo-ped__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__calacatta.png","lavabo-ped__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__caliza.png","lavabo-ped__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__carrara.png","lavabo-ped__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__cuarcita.png","lavabo-ped__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__granito.png","lavabo-ped__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__macael.png","lavabo-ped__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__marquina.png","lavabo-ped__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-ped__verde-alpi.png","lavabo-sobre__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__calacatta.png","lavabo-sobre__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__caliza.png","lavabo-sobre__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__carrara.png","lavabo-sobre__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__cuarcita.png","lavabo-sobre__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__granito.png","lavabo-sobre__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__macael.png","lavabo-sobre__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__marquina.png","lavabo-sobre__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/lavabo-sobre__verde-alpi.png","panel__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__calacatta.png","panel__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__caliza.png","panel__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__carrara.png","panel__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__cuarcita.png","panel__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__granito.png","panel__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__macael.png","panel__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__marquina.png","panel__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/panel__verde-alpi.png","peana__calacatta":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__calacatta.png","peana__caliza":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__caliza.png","peana__carrara":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__carrara.png","peana__cuarcita":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__cuarcita.png","peana__granito":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__granito.png","peana__macael":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__macael.png","peana__marquina":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__marquina.png","peana__verde-alpi":"assets/catalogo/revisiones/20261015/lote-80-originales/peana__verde-alpi.png","bandeja__caliza":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__caliza.png","bandeja__macael":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__macael.png","bandeja__carrara":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__carrara.png","bandeja__marquina":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__marquina.png","bandeja__granito":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__granito.png","bandeja__cuarcita":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__cuarcita.png","bandeja__calacatta":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__calacatta.png","bandeja__verde-alpi":"assets/catalogo/revisiones/20261015/bandeja-8-candidatas/bandeja__verde-alpi.png","macetero__caliza":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__caliza.png","macetero__macael":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__macael.png","macetero__carrara":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__carrara.png","macetero__marquina":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__marquina.png","macetero__granito":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__granito.png","macetero__cuarcita":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__cuarcita.png","macetero__calacatta":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__calacatta.png","macetero__verde-alpi":"assets/catalogo/revisiones/20261015/macetero-8-candidatas/macetero__verde-alpi.png"});
// Only these nine newly generated stone-and-metal concepts may be selected.
const stoneMetalVariants=Object.freeze({
 "travertino":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__travertino.webp",
 "caliza":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__caliza.webp",
 "macael":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__macael.webp",
 "carrara":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__carrara.webp",
 "marquina":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__marquina.webp",
 "granito":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__granito.webp",
 "cuarcita":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__cuarcita.webp",
 "calacatta":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__calacatta.webp",
 "verde-alpi":"assets/catalogo/conceptos/20261208/mesa-auxiliar-piedra-metal__verde-alpi.webp"
});
// Published technical drawings are registered only after checking dimensions and approval.
 // A missing drawing is deliberately not fetched or replaced with invented measurements.
const approvedTechnicalDrawings=Object.freeze({"mesa-comedor-oval":"assets/catalogo/revisiones/20261013/planos/mesa-comedor-oval.png","mesa-comedor-red":"assets/catalogo/planos/mesa-comedor-red.png","mesa-comedor-rect":"assets/catalogo/planos/mesa-comedor-rect.png","mesa-centro-mon":"assets/catalogo/planos/mesa-centro-mon.png","mesa-centro-red":"assets/catalogo/planos/mesa-centro-red.png","consola-esc":"assets/catalogo/revisiones/20261013/planos/consola-esc.png","banco-esc":"assets/catalogo/planos/banco-esc.png","mesa-aux-ped":"assets/catalogo/planos/mesa-aux-ped.png","lavabo-ped":"assets/catalogo/planos/lavabo-ped.png","mesa-aux-bal":"assets/catalogo/revisiones/20261013/planos-12-seleccion/mesa-aux-bal.png","consola-rect":"assets/catalogo/revisiones/20261013/planos-12-seleccion/consola-rect.png","banco-rect":"assets/catalogo/revisiones/20261013/planos-12-seleccion/banco-rect.png","lavabo-sobre":"assets/catalogo/revisiones/20261013/planos-12-seleccion/lavabo-sobre.png","encimera-bano":"assets/catalogo/revisiones/20261013/planos-12-seleccion/encimera-bano.png","encimera-cocina":"assets/catalogo/revisiones/20261013/planos-12-seleccion/encimera-cocina.png","balda":"assets/catalogo/revisiones/20261013/planos-12-seleccion/balda.png","panel":"assets/catalogo/revisiones/20261013/planos-12-seleccion/panel.png","bandeja":"assets/catalogo/revisiones/20261013/planos-12-seleccion/bandeja.png","peana":"assets/catalogo/revisiones/20261013/planos-12-seleccion/peana.png","cuenco":"assets/catalogo/revisiones/20261013/planos-12-seleccion/cuenco.png","macetero":"assets/catalogo/revisiones/20261013/planos-12-seleccion/macetero.png"});
const TECHNICAL_VIEW='plano-tecnico';
const referenceImage=(p)=>{
 const slug=p[4];
 if(slug&&imageSources[slug])return imageSources[slug];
 if(!slug)return '';
 return '<div class="piece-photos">'+[1,2].map(n=>'<figure class="piece-figure"><img src="assets/catalogo/litos-'+slug+'-0'+n+'.webp" loading="lazy" decoding="async" width="720" height="900" alt="Imagen conceptual original '+safe(p[1])+' variante '+n+'"><figcaption>Referencia visual original · piedra sin identificar</figcaption></figure>').join('')+'</div>';
};
// Keep original concepts visible without asserting that their stone is the selected one.
const referenceByProduct=Object.fromEntries(products.map(p=>[p[0],referenceImage(p)]));
const showTechnical=(card)=>{
 const host=card.querySelector('.material-preview');
 const id=card.dataset.product;
 const file=approvedTechnicalDrawings[id];
 const key='technical__'+id;
 if(file){
  if(file!=='assets/catalogo/planos/'+id+'.png' && !(id==='consola-esc'||id==='mesa-comedor-oval' ? file==='assets/catalogo/revisiones/20261013/planos/'+id+'.png' : false) && file!=='assets/catalogo/revisiones/20261013/planos-12-seleccion/'+id+'.png')throw Error('Unapproved technical drawing path: '+file);
  if(host.dataset.view!==key){
   host.replaceChildren();
   const figure=document.createElement('figure');figure.className='technical-drawing-figure';
   const img=document.createElement('img');img.src=file;img.loading='eager';img.decoding='async';
   img.width=file.includes('/revisiones/20261013/')?1448:1600;img.height=file.includes('/revisiones/20261013/')?1086:1200;
   img.alt='Boceto técnico conceptual de '+card.querySelector('h3').textContent+': alzado, planta y perfil, con cotas en cm';
   const cap=document.createElement('figcaption');cap.textContent='Alzado · Planta · Perfil · Cotas orientativas en cm · No es plano de fabricación';
   const full=document.createElement('a');full.href=file;full.target='_blank';full.rel='noopener noreferrer';
   full.textContent='Abrir lámina a tamaño completo ↗';cap.append(' · ',full);
   figure.append(img,cap);host.append(figure);
   host.dataset.view=key;
  }
  return;
 }
 if(host.dataset.view!==key){
  host.innerHTML='<div class="material-placeholder technical-placeholder" role="status"><div class="material-placeholder-symbol" aria-hidden="true"></div><strong>Plano técnico pendiente</strong><span class="material-placeholder-text">Alzado · Planta · Perfil · Medidas en cm pendientes de validación. Sin plano de fabricación.</span></div>';
  host.dataset.view=key;
 }
};
// Nueve renders fotorrealistas conceptuales coherentes para todas las piedras.
// Los SVG anteriores y el travertino histórico permanecen archivados, pero no se publican en la ficha.
const crossBaseVariants=Object.freeze({"travertino":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__travertino.webp","caliza":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__caliza.webp","macael":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__macael.webp","carrara":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__carrara.webp","marquina":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__marquina.webp","granito":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__granito.webp","cuarcita":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__cuarcita.webp","calacatta":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__calacatta.webp","verde-alpi":"assets/catalogo/conceptos/20261208/mesa-auxiliar-base-cruzada__verde-alpi.webp"});
const specialConcepts=Object.freeze({
 "mesa-parchis-taracea-piedra":{src:"assets/catalogo/conceptos/20261108/mesa-parchis-taracea-piedra.png",material:"composición multicolor",width:1122,height:1402}
});
const chessVariants=Object.freeze([
 {id:'blanco-negro',name:'Blanco y negro',src:'assets/catalogo/conceptos/20261108/ajedrez-blanco-negro.webp'},
 {id:'blanco-verde',name:'Blanco y verde',src:'assets/catalogo/conceptos/20261108/ajedrez-blanco-verde.webp'},
 {id:'blanco-rojo',name:'Blanco y rojo',src:'assets/catalogo/conceptos/20261108/ajedrez-blanco-rojo.webp'}
]);
const CHESS_ID = 'ajedrez-marmol';
const showMaterial=(card,material)=>{
 if(card.dataset.product===STONE_METAL_ID){
  const host=card.querySelector('.material-preview');
  const file=stoneMetalVariants[material[0]];
  if(!file)throw Error('Missing stone-and-metal concept: '+material[0]);
  const key=STONE_METAL_ID+'__'+material[0];
  if(host.dataset.view!==key){
   host.replaceChildren();
   const figure=document.createElement('figure');figure.className='special-concept-figure stone-metal-figure';
   const img=document.createElement('img');img.src=file;img.width=1254;img.height=1254;img.loading='lazy';img.decoding='async';
   img.alt='Imagen conceptual de mesa auxiliar de dos niveles en '+material[1]+' y metal de acabado bronce envejecido';
   const caption=document.createElement('figcaption');
   caption.textContent='Imagen conceptual · '+material[1]+' · No es una obra ejecutada';
   figure.append(img,caption);host.append(figure);host.dataset.view=key;
  }
  return;
 }
 if(card.dataset.product===CROSS_BASE_ID){
  const host=card.querySelector('.material-preview');
  const file=crossBaseVariants[material[0]];
  if(!file)throw Error('Missing cross-base concept for '+material[0]);
  const key='crossbase__'+material[0];
  if(host.dataset.view!==key){
   host.replaceChildren();
   const figure=document.createElement('figure');figure.className='special-concept-figure cross-base-figure';
   const img=document.createElement('img');img.src=file;img.width=1254;img.height=1254;
   img.loading='lazy';img.decoding='async';
   img.alt='Mesa auxiliar con tablero rectangular y base de piedra cruzada en '+material[1]+'. Imagen conceptual';
   const caption=document.createElement('figcaption');caption.textContent='Render conceptual · '+material[1]+' · No es una obra ejecutada';
   figure.append(img,caption);host.append(figure);host.dataset.view=key;
  }
  return;
 }
 if(card.dataset.product==='ajedrez-marmol'){
  const host=card.querySelector('.material-preview');
  const option=chessVariants.find(v=>v.id===selections.get(CHESS_ID));
  const key='chess__'+option.id;
  if(host.dataset.view!==key){
   host.replaceChildren();
   const fig=document.createElement('figure');fig.className='special-concept-figure chess-figure';
   const img=document.createElement('img');
   img.src=option.src;img.width=1536;img.height=1024;img.loading='lazy';img.decoding='async';
   img.alt='Juego de ajedrez de mármol '+option.name.toLowerCase()+', tablero y piezas modernas';
   const caption=document.createElement('figcaption');
   caption.textContent='Imagen conceptual · Mármol '+option.name.toLowerCase()+' · No es una obra ejecutada';
   fig.append(img,caption);
   const choices=document.createElement('div');choices.className='chess-variants';choices.setAttribute('role','group');
   choices.setAttribute('aria-label','Elegir combinación de mármol del ajedrez');
   for(const variant of chessVariants){
    const button=document.createElement('button');button.type='button';button.className='chess-variant';
    button.dataset.chessVariant=variant.id;button.textContent=variant.name;
    button.setAttribute('aria-pressed',String(variant.id===option.id));
    choices.append(button);
   }
   host.append(fig,choices);host.dataset.view=key;
  }
  return;
 }

 const concept=specialConcepts[card.dataset.product];
 if(concept){
  const host=card.querySelector('.material-preview'),key='concept__'+card.dataset.product;
  if(host.dataset.view!==key){
   host.replaceChildren();
   const fig=document.createElement('figure');fig.className='special-concept-figure';
   const img=document.createElement('img');img.src=concept.src;img.width=concept.width;img.height=concept.height;
   img.loading='lazy';img.decoding='async';img.alt='Representación conceptual generada de '+card.querySelector('h3').textContent;
   const cap=document.createElement('figcaption');fig.append(img,cap);host.append(fig);host.dataset.view=key;
  }
  host.querySelector('figcaption').textContent=card.dataset.product===PARCHIS_ID
   ?'Imagen conceptual · Taracea de piedra y estructura de madera'
   :'Imagen conceptual · Travertino beige · No es una obra ejecutada';
  return;
 }

 const host=card.querySelector('.material-preview');
 const key=card.dataset.product+'__'+material[0];
 const file=approvedVariants[key];
 if(file){
  if(!/^assets\/catalogo\/(?:variantes|revisiones\/(?:20261013\/(?:variantes|travertino-seleccion|travertino-extra-seleccion|mesa-aux-ped-8-seleccion)|20261014\/mesa-aux-bal-8-seleccion|20261015\/lote-80-originales|20261015\/bandeja-8-candidatas|20261015\/macetero-8-candidatas))\/[a-z0-9-]+__[a-z0-9-]+\.png$/.test(file)) throw Error('Unapproved asset path: '+file);
  if(host.dataset.view!==key){
   host.replaceChildren();
   const figure=document.createElement('figure');figure.className='material-variant-figure';
   const img=document.createElement('img');img.src=file;img.loading='lazy';img.decoding='async';img.width=1122;img.height=1402;if(file.includes('/travertino-extra-seleccion/')||(file.includes('/20261015/lote-80-originales/')&&['consola-rect','banco-rect','encimera-bano','encimera-cocina','panel','peana'].includes(card.dataset.product))||file.endsWith('/bandeja-8-candidatas/bandeja__granito.png')){img.width=1086;img.height=1448;}if(file.includes('/20261015/macetero-8-candidatas/')){img.width=1024;img.height=1536;}
   img.alt='Imagen conceptual de '+card.querySelector('h3').textContent+' en '+material[1];
   const cap=document.createElement('figcaption');cap.textContent='Imagen conceptual de '+material[1]+' · No es una obra ejecutada';
   figure.append(img,cap);host.append(figure);
   host.dataset.view=key;
  }
  return;
 }
 const original=referenceByProduct[card.dataset.product];
 if(original){
  if(host.dataset.view!=='reference'){
   host.innerHTML='<div class="concept-images">'+original+'</div><div class="concept-availability" role="status"><strong>Referencias visuales originales</strong><span class="concept-material-note"></span></div>';
   host.dataset.view='reference';
  }
  host.querySelector('.concept-material-note').textContent='No son una vista en '+material[1]+'; la imagen específica de esta piedra está pendiente.';
 }else{
  if(host.dataset.view!=='unavailable'){
   host.innerHTML='<div class="material-placeholder" role="status"><div class="material-placeholder-symbol" aria-hidden="true"></div><strong>Propuesta conceptual sin imagen propia</strong><span class="material-placeholder-text"></span></div>';
   host.dataset.view='unavailable';
  }
  host.querySelector('.material-placeholder-text').textContent='Vista en '+material[1]+' pendiente · sin fotografía de este modelo';
 }
};
// El material acompaña a su modelo al filtrar, abrir la ficha y consultar el plano.
const initial = new Map([
  ['mesa-comedor-red','verde-alpi'], ['mesa-comedor-rect','calacatta'],
  ['mesa-centro-mon','marquina'], ['mesa-centro-red','carrara'],
  [CHESS_ID,chessVariants[0].id]
]);
const selections = new Map(products.map(([id]) => [id,initial.get(id) || materials[0][0]]));
const materialById = new Map(materials.map(m => [m[0],m]));
// Para estimar el conjunto se ponderan ambos mármoles a partes iguales.
// El rojo se aproxima con Rojo Alicante (116 €/m²), solo para el ajedrez.
const whiteIndex = materialById.get('macael')[2];
const chessIndices = Object.freeze({
  'blanco-negro': (whiteIndex + materialById.get('marquina')[2]) / 2,
  'blanco-verde': (whiteIndex + materialById.get('verde-alpi')[2]) / 2,
  'blanco-rojo': (whiteIndex + 116) / 2
});
const productById = new Map(products.map(p => [p[0],p]));
const cards = new Map();
const hasStones = id => id !== CHESS_ID && !specialConcepts[id];
const dialog = document.createElement('dialog');
dialog.className = 'product-dialog';
dialog.id = 'product-dialog';
dialog.setAttribute('aria-labelledby','detail-product-title');
dialog.innerHTML = `
  <div class="detail-panel">
    <div class="detail-topline">
      <span>LITOS <span class="detail-collection">/ Colección conceptual</span> · Ficha de producto</span>
      <button class="detail-close" type="button" aria-label="Cerrar ficha del producto" autofocus>Cerrar <span aria-hidden="true">×</span></button>
    </div>
    <div class="detail-layout">
      <div class="detail-stage">
        <h3 class="detail-image-alt-title"></h3>
        <div class="material-preview"></div>
        <div class="piece-views" role="group" aria-label="Vista de la pieza">
          <button type="button" data-piece-view="material" aria-pressed="true">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="3" y="4" width="18" height="16"/><circle cx="9" cy="9" r="1.4"/><path d="M3 18l5-5 4 3 4-6 5 7"/></svg>
            Pieza
          </button>
          <button type="button" data-piece-view="plano-tecnico" aria-pressed="false">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 21V3l18 18H3Zm5-5v-3l3 3H8Zm-5-5h2m-2 4h2M16 3h5v5M3 1v4m9-2h10"/></svg>
            Plano técnico
          </button>
        </div>
      </div>
      <div class="detail-copy">
        <p class="piece-index" id="detail-index"></p>
        <h2 id="detail-product-title"></h2>
        <p id="detail-summary"></p>
        <div class="detail-material-row">
          <p>Piedra <strong id="detail-stone" aria-live="polite"></strong></p>
        </div>
        <div class="detail-benchmark">
          <span id="detail-benchmark-label"></span>
          <strong id="detail-price" aria-live="polite"></strong>
        </div>
        <p id="detail-comparable"></p>
        <div class="detail-sources">
          <a id="detail-source" target="_blank" rel="noopener noreferrer">Referencia de mercado ↗</a>
          <a id="material-source" target="_blank" rel="noopener noreferrer"></a>
        </div>
      </div>
    </div>
  </div>`;
root.append(dialog);
const detail = id => dialog.querySelector('#'+id);
const stage = dialog.querySelector('.detail-stage');
const controls = dialog.querySelector('.detail-material-row');
const close = dialog.querySelector('.detail-close');
let activeId = null;
let opener = null;
controls.append(selector('Piedra de la ficha', stone => selectStone(activeId,stone)));

function makeCard(p) {
  const [id,name,family,base] = p;
  const card = document.createElement('article');
  card.className = 'piece-card product-model';
  card.id = id;
  card.dataset.product = id;
  card.dataset.category = family;
  const estimated = base !== null && id !== STONE_METAL_ID && id !== PARCHIS_ID;
  card.innerHTML = `
    <div class="material-preview"></div>
    <div class="model-text">
      <h3>${safe(name)}</h3>
      <p class="card-material" aria-live="polite"></p>
    </div>
    <div class="model-base">
      <div><strong aria-live="polite" class="piece-amount${base===null?' no-price':''}"></strong>${estimated?' <span>aprox.</span>':''}</div>
      <button type="button" class="product-open" aria-haspopup="dialog" aria-label="Ver ficha de ${safe(name)}">Ver ficha
        <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M5 19 19 5M6 5h13v13"/></svg>
      </button>
    </div>`;
  if(hasStones(id)){
    const row = selector('Piedra de '+name, stone => selectStone(id,stone));
    card.querySelector('.material-preview').after(row);
  }
  cards.set(id,card);
  drawCard(id);
  return card;
}

function catalogPrice(p,m) {
  const [id,,,base] = p;
  const key = id===STONE_METAL_ID || id===PARCHIS_ID ? id : id+'__'+selections.get(id);
  const published = publishedPrice(key);
  if(published) return (id===STONE_METAL_ID?'Desde ':'')+published+(id==='panel'?' / m²':'');
  if(id===STONE_METAL_ID) return stoneMetalPrice;
  if(id===PARCHIS_ID) return formatter.format(base);
  if(base===null) return 'Sin precio publicado';
  if(id===CHESS_ID) {
    const index = chessIndices[selections.get(id)];
    return formatter.format(priceByIndex(base, index, {reference:chessIndices['blanco-negro']}));
  }
  return formatter.format(priceByIndex(base,m[2])) + (id==='panel'?' / m²':'');
}

function drawCard(id) {
  const p = productById.get(id);
  const card = cards.get(id);
  const value = selections.get(id);
  const m = materialById.get(value);
  showMaterial(card,m);
  card.querySelector('.piece-amount').textContent = catalogPrice(p,m);
  card.querySelector('.card-material').textContent = id===CHESS_ID
    ? chessVariants.find(v=>v.id===value).name : specialConcepts[id] ? 'Taracea multicolor' : m[1];
  mark(card,value);
}

function selectStone(id,stone) {
  if(!id || !hasStones(id) || !materialById.has(stone)) return;
  selections.set(id,stone);
  drawCard(id);
  if(dialog.open && activeId===id) drawDetail();
}

function drawDetail(view='material') {
  const id = activeId;
  const p = productById.get(id);
  const m = materialById.get(selections.get(id));
  const technical = view===TECHNICAL_VIEW;
  if(technical) showTechnical(stage);
  else showMaterial(stage,m);
  stage.querySelectorAll('img').forEach(image=>image.loading='eager');
  for(const button of dialog.querySelectorAll('[data-piece-view]')){
    button.setAttribute('aria-pressed',String(button.dataset.pieceView===view));
  }
  controls.hidden = !hasStones(id);
  detail('material-source').hidden = technical || !hasStones(id);
  if(hasStones(id)){
    mark(controls,m[0]);
    detail('detail-stone').textContent = m[1];
    detail('material-source').href = m[4];
    detail('material-source').textContent = 'Índice de piedra · '+m[2]+' €/m² ↗';
  } else {
    detail('material-source').removeAttribute('href');
    detail('detail-stone').textContent = '';
  }
  if(id===CHESS_ID){
    const variant = chessVariants.find(v=>v.id===selections.get(id));
    detail('detail-benchmark-label').textContent = 'Precio orientativo · '+variant.name;
  }
  detail('detail-price').textContent = catalogPrice(p,m);
}

function openDetail(card) {
  activeId = card.dataset.product;
  const p = productById.get(activeId);
  opener = card.querySelector('.product-open');
  stage.dataset.product = activeId;
  stage.querySelector('.detail-image-alt-title').textContent = p[1];
  const baseOnly = activeId===STONE_METAL_ID;
  const fixed = activeId===PARCHIS_ID;
  const concept = p[3]===null;
  detail('detail-index').textContent = p[2]+' · '+(baseOnly||fixed||concept?'Concepto':p[7]?'Referencia comparable':'Estimación de categoría');
  detail('detail-product-title').textContent = p[1];
  detail('detail-summary').textContent = p[6]+'.';
  detail('detail-benchmark-label').textContent = fixed ? 'Precio de catálogo'
    : baseOnly ? 'Orientación para la versión base'
    : activeId===CROSS_BASE_ID ? 'Precio orientativo'
    : concept ? 'Diseño conceptual' : 'Referencia estimada';
  detail('detail-price').classList.toggle('no-price',concept);
  detail('detail-comparable').textContent = baseOnly ? STONE_METAL_PRICE_NOTE
    : fixed ? 'Precio de la mesa completa. El trazado del tablero está pendiente de validación para el juego.'
    : activeId===CROSS_BASE_ID ? 'Estimación basada en las mesas auxiliares de la colección. El precio final dependerá de las medidas y el acabado.'
    : activeId===CHESS_ID ? 'Estimación para el tablero y las piezas según la combinación de mármoles. Medidas y acabado por definir.'
    : concept ? 'Diseño conceptual sin precio ni dimensiones confirmadas.'
    : (p[7]?'Estimación basada en un artículo o una familia comparable.':'Estimación a partir de otras piezas de la misma categoría.')+' El precio real está sin confirmar.';
  const source = detail('detail-source');
  source.hidden = concept || !links[p[5]];
  if(source.hidden) source.removeAttribute('href');
  else source.href = links[p[5]];
  drawDetail();
  if(!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  close.focus({preventScroll:true});
}

function selectChess(button) {
  const id = button.dataset.chessVariant;
  selections.set(CHESS_ID,id);
  drawCard(CHESS_ID);
  if(dialog.open) drawDetail();
  const host = dialog.open?stage:cards.get(CHESS_ID);
  host.querySelector('[data-chess-variant="'+id+'"]').focus({preventScroll:true});
}

grid.addEventListener('click',event=>{
  const chess = event.target.closest('[data-chess-variant]');
  if(chess) return selectChess(chess);
  if(event.target.closest('a,.stone-samples,.chess-variants')) return;
  const card = event.target.closest('.product-model');
  if(card) openDetail(card);
});
dialog.addEventListener('click',event=>{
  if(event.target===dialog || event.target.closest('.detail-close')) return dialog.close();
  const chess = event.target.closest('[data-chess-variant]');
  if(chess) return selectChess(chess);
  const view = event.target.closest('[data-piece-view]');
  if(view) drawDetail(view.dataset.pieceView);
});
dialog.addEventListener('close',()=>{
  if(dialog.open) return;
  stage.removeAttribute('data-product');
  activeId = null;
  if(opener?.isConnected) opener.focus({preventScroll:true});
});

function filterCategory(family) {
  let count = 0;
  for(const card of cards.values()){
    card.hidden = family!=='Todos' && card.dataset.category!==family;
    if(!card.hidden) count++;
  }
  filters.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.categoryFilter===family)));
  root.querySelector('#catalog-count').textContent = count+' propuestas';
}
filters.forEach(btn=>{
  const family = btn.dataset.categoryFilter;
  const amount = family==='Todos'?products.length:products.filter(p=>p[2]===family).length;
  const counter = document.createElement('span');
  counter.textContent = ' '+amount;
  btn.replaceChildren(family,counter);
  btn.addEventListener('click',()=>filterCategory(family));
});
grid.replaceChildren(...products.map(makeCard));
filterCategory('Todos');
function openLinkedProduct() {
  const id = location.hash.slice(1);
  if(!cards.has(id)) return;
  if(cards.get(id).hidden) filterCategory('Todos');
  openDetail(cards.get(id));
}
// Solo la primera apertura directa utiliza la fotografía de Macael del producto 25.
if(location.hash==='#'+STONE_METAL_ID) selectStone(STONE_METAL_ID,'macael');
window.addEventListener('hashchange',openLinkedProduct);
openLinkedProduct();
window.LITOS_CATALOG_INFO=Object.freeze({materials:materials.length,products:products.length,modelSensitivity:0.3,tonalMockup:false,approvedVariantImages:Object.keys(approvedVariants).length+Object.keys(stoneMetalVariants).length,technicalDrawings:Object.keys(approvedTechnicalDrawings).length,technicalView:TECHNICAL_VIEW});
})();
