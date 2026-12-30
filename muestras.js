/* Muestrario de la colección. Cada radiogrupo pertenece a una única pieza. */
window.LitosPiedras = (() => {
  'use strict';
  // Los importes de vista previa se sustituyen al publicar.
  const priceCents = Object.freeze(/* preview */{"ajedrez-marmol__blanco-negro":99000,"ajedrez-marmol__blanco-rojo":98000,"ajedrez-marmol__blanco-verde":105000,"balda__calacatta":41000,"balda__caliza":23000,"balda__carrara":30000,"balda__cuarcita":23000,"balda__granito":24000,"balda__macael":28000,"balda__marquina":31000,"balda__travertino":25000,"balda__verde-alpi":46000,"banco-esc__calacatta":313000,"banco-esc__caliza":174000,"banco-esc__carrara":231000,"banco-esc__cuarcita":178000,"banco-esc__granito":186000,"banco-esc__macael":212000,"banco-esc__marquina":235000,"banco-esc__travertino":190000,"banco-esc__verde-alpi":346000,"banco-rect__calacatta":313000,"banco-rect__caliza":174000,"banco-rect__carrara":231000,"banco-rect__cuarcita":178000,"banco-rect__granito":186000,"banco-rect__macael":212000,"banco-rect__marquina":235000,"banco-rect__travertino":190000,"banco-rect__verde-alpi":346000,"bandeja__calacatta":30000,"bandeja__caliza":16000,"bandeja__carrara":22000,"bandeja__cuarcita":17000,"bandeja__granito":18000,"bandeja__macael":20000,"bandeja__marquina":22000,"bandeja__travertino":18000,"bandeja__verde-alpi":33000,"consola-esc__calacatta":577000,"consola-esc__caliza":320000,"consola-esc__carrara":425000,"consola-esc__cuarcita":328000,"consola-esc__granito":343000,"consola-esc__macael":391000,"consola-esc__marquina":433000,"consola-esc__travertino":350000,"consola-esc__verde-alpi":638000,"consola-rect__calacatta":402000,"consola-rect__caliza":223000,"consola-rect__carrara":296000,"consola-rect__cuarcita":228000,"consola-rect__granito":239000,"consola-rect__macael":272000,"consola-rect__marquina":302000,"consola-rect__travertino":244000,"consola-rect__verde-alpi":445000,"cuenco__calacatta":16000,"cuenco__caliza":9000,"cuenco__carrara":12000,"cuenco__cuarcita":9000,"cuenco__granito":9000,"cuenco__macael":11000,"cuenco__marquina":12000,"cuenco__travertino":10000,"cuenco__verde-alpi":17000,"encimera-bano__calacatta":107000,"encimera-bano__caliza":59000,"encimera-bano__carrara":79000,"encimera-bano__cuarcita":61000,"encimera-bano__granito":64000,"encimera-bano__macael":73000,"encimera-bano__marquina":80000,"encimera-bano__travertino":65000,"encimera-bano__verde-alpi":118000,"encimera-cocina__calacatta":264000,"encimera-cocina__caliza":146000,"encimera-cocina__carrara":194000,"encimera-cocina__cuarcita":150000,"encimera-cocina__granito":157000,"encimera-cocina__macael":179000,"encimera-cocina__marquina":198000,"encimera-cocina__travertino":160000,"encimera-cocina__verde-alpi":292000,"lavabo-ped__calacatta":412000,"lavabo-ped__caliza":229000,"lavabo-ped__carrara":304000,"lavabo-ped__cuarcita":234000,"lavabo-ped__granito":245000,"lavabo-ped__macael":279000,"lavabo-ped__marquina":309000,"lavabo-ped__travertino":250000,"lavabo-ped__verde-alpi":456000,"lavabo-sobre__calacatta":51000,"lavabo-sobre__caliza":28000,"lavabo-sobre__carrara":38000,"lavabo-sobre__cuarcita":29000,"lavabo-sobre__granito":30000,"lavabo-sobre__macael":35000,"lavabo-sobre__marquina":38000,"lavabo-sobre__travertino":31000,"lavabo-sobre__verde-alpi":57000,"macetero__calacatta":59000,"macetero__caliza":33000,"macetero__carrara":44000,"macetero__cuarcita":34000,"macetero__granito":35000,"macetero__macael":40000,"macetero__marquina":44000,"macetero__travertino":36000,"macetero__verde-alpi":66000,"mesa-aux-bal__calacatta":173000,"mesa-aux-bal__caliza":96000,"mesa-aux-bal__carrara":128000,"mesa-aux-bal__cuarcita":98000,"mesa-aux-bal__granito":103000,"mesa-aux-bal__macael":117000,"mesa-aux-bal__marquina":130000,"mesa-aux-bal__travertino":105000,"mesa-aux-bal__verde-alpi":191000,"mesa-aux-ped__calacatta":198000,"mesa-aux-ped__caliza":110000,"mesa-aux-ped__carrara":146000,"mesa-aux-ped__cuarcita":112000,"mesa-aux-ped__granito":117000,"mesa-aux-ped__macael":134000,"mesa-aux-ped__marquina":148000,"mesa-aux-ped__travertino":120000,"mesa-aux-ped__verde-alpi":219000,"mesa-auxiliar-base-cruzada__calacatta":99000,"mesa-auxiliar-base-cruzada__caliza":55000,"mesa-auxiliar-base-cruzada__carrara":73000,"mesa-auxiliar-base-cruzada__cuarcita":56000,"mesa-auxiliar-base-cruzada__granito":59000,"mesa-auxiliar-base-cruzada__macael":67000,"mesa-auxiliar-base-cruzada__marquina":74000,"mesa-auxiliar-base-cruzada__travertino":60000,"mesa-auxiliar-base-cruzada__verde-alpi":109000,"mesa-auxiliar-piedra-metal":39500,"mesa-centro-mon__calacatta":362000,"mesa-centro-mon__caliza":201000,"mesa-centro-mon__carrara":267000,"mesa-centro-mon__cuarcita":206000,"mesa-centro-mon__granito":215000,"mesa-centro-mon__macael":245000,"mesa-centro-mon__marquina":272000,"mesa-centro-mon__travertino":220000,"mesa-centro-mon__verde-alpi":401000,"mesa-centro-red__calacatta":329000,"mesa-centro-red__caliza":183000,"mesa-centro-red__carrara":243000,"mesa-centro-red__cuarcita":187000,"mesa-centro-red__granito":196000,"mesa-centro-red__macael":223000,"mesa-centro-red__marquina":247000,"mesa-centro-red__travertino":200000,"mesa-centro-red__verde-alpi":365000,"mesa-comedor-oval__calacatta":758000,"mesa-comedor-oval__caliza":421000,"mesa-comedor-oval__carrara":559000,"mesa-comedor-oval__cuarcita":430000,"mesa-comedor-oval__granito":450000,"mesa-comedor-oval__macael":513000,"mesa-comedor-oval__marquina":568000,"mesa-comedor-oval__travertino":460000,"mesa-comedor-oval__verde-alpi":839000,"mesa-comedor-rect__calacatta":445000,"mesa-comedor-rect__caliza":247000,"mesa-comedor-rect__carrara":328000,"mesa-comedor-rect__cuarcita":253000,"mesa-comedor-rect__granito":264000,"mesa-comedor-rect__macael":301000,"mesa-comedor-rect__marquina":334000,"mesa-comedor-rect__travertino":270000,"mesa-comedor-rect__verde-alpi":492000,"mesa-comedor-red__calacatta":264000,"mesa-comedor-red__caliza":146000,"mesa-comedor-red__carrara":194000,"mesa-comedor-red__cuarcita":150000,"mesa-comedor-red__granito":157000,"mesa-comedor-red__macael":179000,"mesa-comedor-red__marquina":198000,"mesa-comedor-red__travertino":160000,"mesa-comedor-red__verde-alpi":292000,"mesa-parchis-taracea-piedra":450000,"panel__calacatta":23000,"panel__caliza":13000,"panel__carrara":17000,"panel__cuarcita":13000,"panel__granito":14000,"panel__macael":16000,"panel__marquina":17000,"panel__travertino":14000,"panel__verde-alpi":26000,"peana__calacatta":124000,"peana__caliza":69000,"peana__carrara":91000,"peana__cuarcita":70000,"peana__granito":73000,"peana__macael":84000,"peana__marquina":93000,"peana__travertino":75000,"peana__verde-alpi":137000,"pisapapeles__calacatta":7400,"pisapapeles__caliza":4100,"pisapapeles__carrara":5500,"pisapapeles__cuarcita":4200,"pisapapeles__granito":4400,"pisapapeles__macael":5000,"pisapapeles__marquina":5600,"pisapapeles__travertino":4500,"pisapapeles__verde-alpi":8200});
  const whole = new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR',maximumFractionDigits:0});
  const decimal = new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR'});
  function publishedPrice(key) {
    const cents = priceCents[key];
    if (!Number.isSafeInteger(cents) || cents < 1) return '';
    return (cents % 100 ? decimal : whole).format(cents / 100);
  }

  // Identificador, nombre y color de respaldo.
  const materials = [
    ["travertino","Travertino beige","#cdb69a"],
    ["caliza","Caliza Campaspero","#dfccb1"],
    ["macael","Mármol Blanco Macael","#eeebe6"],
    ["carrara","Mármol Carrara","#dddde0"],
    ["marquina","Mármol Negro Marquina","#343231"],
    ["granito","Granito gris","#99958f"],
    ["cuarcita","Cuarcita común","#aeaaa0"],
    ["calacatta","Mármol Calacatta Gold","#f3ebdc"],
    ["verde-alpi","Mármol Verde Alpi","#174735"]
  ];
  const texture = id => 'assets/catalogo/muestras/' + id + '.webp';

  function selector(label, onSelect) {
    const group = document.createElement('div');
    group.className = 'stone-samples';
    group.setAttribute('role', 'radiogroup');
    group.setAttribute('aria-label', label);
    const buttons = materials.map(([id, name, color]) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'stone-sample';
      button.dataset.stone = id;
      button.setAttribute('role', 'radio');
      button.setAttribute('aria-label', name);
      const tile = document.createElement('span');
      tile.className = 'stone-tile';
      tile.style.backgroundColor = color;
      tile.style.backgroundImage = 'url("' + texture(id) + '")';
      const tip = document.createElement('span');
      tip.className = 'stone-tip';
      tip.setAttribute('aria-hidden', 'true');
      tip.textContent = name;
      button.append(tile, tip);
      button.addEventListener('click', () => onSelect(id));
      group.append(button);
      return button;
    });
    group.addEventListener('keydown', event => {
      if (event.altKey || event.metaKey || event.ctrlKey) return;
      const i = buttons.indexOf(event.target);
      const n = buttons.length;
      const next = {ArrowLeft:i-1, ArrowUp:i-1, ArrowRight:i+1, ArrowDown:i+1,
                    Home:0, End:n-1}[event.key];
      if (!Number.isInteger(next) || i < 0) return;
      event.preventDefault();
      const button = buttons[(next+n) % n];
      button.focus({preventScroll:true});
      button.click();
    });
    return group;
  }

  function mark(host, id) {
    for (const button of host.querySelectorAll('.stone-sample')) {
      const selected = button.dataset.stone === id;
      button.setAttribute('aria-checked', String(selected));
      button.tabIndex = selected ? 0 : -1;
    }
  }

  return Object.freeze({materials, texture, selector, mark, publishedPrice});
})();
