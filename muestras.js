/* Muestrario de la colección. Cada radiogrupo pertenece a una única pieza. */
window.LitosPiedras = (() => {
  'use strict';
  // Los importes de vista previa se sustituyen al publicar.
  const priceCents = Object.freeze(/* preview */{"ajedrez-marmol__blanco-negro":99000,"ajedrez-marmol__blanco-rojo":98000,"ajedrez-marmol__blanco-verde":105000,"balda__calacatta":41000,"balda__caliza":23000,"balda__carrara":30000,"balda__cuarcita":23000,"balda__granito":24000,"balda__macael":28000,"balda__marquina":31000,"balda__travertino":25000,"balda__verde-alpi":46000,"banco-esc__calacatta":313000,"banco-esc__caliza":174000,"banco-esc__carrara":231000,"banco-esc__cuarcita":178000,"banco-esc__granito":186000,"banco-esc__macael":212000,"banco-esc__marquina":235000,"banco-esc__travertino":190000,"banco-esc__verde-alpi":346000,"banco-rect__calacatta":313000,"banco-rect__caliza":174000,"banco-rect__carrara":231000,"banco-rect__cuarcita":178000,"banco-rect__granito":186000,"banco-rect__macael":212000,"banco-rect__marquina":235000,"banco-rect__travertino":190000,"banco-rect__verde-alpi":346000,"bandeja__calacatta":30000,"bandeja__caliza":16000,"bandeja__carrara":22000,"bandeja__cuarcita":17000,"bandeja__granito":18000,"bandeja__macael":20000,"bandeja__marquina":22000,"bandeja__travertino":18000,"bandeja__verde-alpi":33000,"consola-esc__calacatta":577000,"consola-esc__caliza":320000,"consola-esc__carrara":425000,"consola-esc__cuarcita":328000,"consola-esc__granito":343000,"consola-esc__macael":391000,"consola-esc__marquina":433000,"consola-esc__travertino":350000,"consola-esc__verde-alpi":638000,"consola-rect__calacatta":402000,"consola-rect__caliza":223000,"consola-rect__carrara":296000,"consola-rect__cuarcita":228000,"consola-rect__granito":239000,"consola-rect__macael":272000,"consola-rect__marquina":302000,"consola-rect__travertino":244000,"consola-rect__verde-alpi":445000,"cuenco__calacatta":16000,"cuenco__caliza":9000,"cuenco__carrara":12000,"cuenco__cuarcita":9000,"cuenco__granito":9000,"cuenco__macael":11000,"cuenco__marquina":12000,"cuenco__travertino":10000,"cuenco__verde-alpi":17000,"encimera-bano__calacatta":107000,"encimera-bano__caliza":59000,"encimera-bano__carrara":79000,"encimera-bano__cuarcita":61000,"encimera-bano__granito":64000,"encimera-bano__macael":73000,"encimera-bano__marquina":80000,"encimera-bano__travertino":65000,"encimera-bano__verde-alpi":118000,"encimera-cocina__calacatta":264000,"encimera-cocina__caliza":146000,"encimera-cocina__carrara":194000,"encimera-cocina__cuarcita":150000,"encimera-cocina__granito":157000,"encimera-cocina__macael":179000,"encimera-cocina__marquina":198000,"encimera-cocina__travertino":160000,"encimera-cocina__verde-alpi":292000,"lavabo-ped__calacatta":412000,"lavabo-ped__caliza":229000,"lavabo-ped__carrara":304000,"lavabo-ped__cuarcita":234000,"lavabo-ped__granito":245000,"lavabo-ped__macael":279000,"lavabo-ped__marquina":309000,"lavabo-ped__travertino":250000,"lavabo-ped__verde-alpi":456000,"lavabo-sobre__calacatta":51000,"lavabo-sobre__caliza":28000,"lavabo-sobre__carrara":38000,"lavabo-sobre__cuarcita":29000,"lavabo-sobre__granito":30000,"lavabo-sobre__macael":35000,"lavabo-sobre__marquina":38000,"lavabo-sobre__travertino":31000,"lavabo-sobre__verde-alpi":57000,"macetero__calacatta":59000,"macetero__caliza":33000,"macetero__carrara":44000,"macetero__cuarcita":34000,"macetero__granito":35000,"macetero__macael":40000,"macetero__marquina":44000,"macetero__travertino":36000,"macetero__verde-alpi":66000,"mesa-aux-bal__calacatta":173000,"mesa-aux-bal__caliza":96000,"mesa-aux-bal__carrara":128000,"mesa-aux-bal__cuarcita":98000,"mesa-aux-bal__granito":103000,"mesa-aux-bal__macael":117000,"mesa-aux-bal__marquina":130000,"mesa-aux-bal__travertino":105000,"mesa-aux-bal__verde-alpi":191000,"mesa-aux-ped__calacatta":198000,"mesa-aux-ped__caliza":110000,"mesa-aux-ped__carrara":146000,"mesa-aux-ped__cuarcita":112000,"mesa-aux-ped__granito":117000,"mesa-aux-ped__macael":134000,"mesa-aux-ped__marquina":148000,"mesa-aux-ped__travertino":120000,"mesa-aux-ped__verde-alpi":219000,"mesa-auxiliar-base-cruzada__calacatta":99000,"mesa-auxiliar-base-cruzada__caliza":55000,"mesa-auxiliar-base-cruzada__carrara":73000,"mesa-auxiliar-base-cruzada__cuarcita":56000,"mesa-auxiliar-base-cruzada__granito":59000,"mesa-auxiliar-base-cruzada__macael":67000,"mesa-auxiliar-base-cruzada__marquina":74000,"mesa-auxiliar-base-cruzada__travertino":60000,"mesa-auxiliar-base-cruzada__verde-alpi":109000,"mesa-auxiliar-piedra-metal":39500,"mesa-centro-mon__calacatta":362000,"mesa-centro-mon__caliza":201000,"mesa-centro-mon__carrara":267000,"mesa-centro-mon__cuarcita":206000,"mesa-centro-mon__granito":215000,"mesa-centro-mon__macael":245000,"mesa-centro-mon__marquina":272000,"mesa-centro-mon__travertino":220000,"mesa-centro-mon__verde-alpi":401000,"mesa-centro-red__calacatta":329000,"mesa-centro-red__caliza":183000,"mesa-centro-red__carrara":243000,"mesa-centro-red__cuarcita":187000,"mesa-centro-red__granito":196000,"mesa-centro-red__macael":223000,"mesa-centro-red__marquina":247000,"mesa-centro-red__travertino":200000,"mesa-centro-red__verde-alpi":365000,"mesa-comedor-oval__calacatta":758000,"mesa-comedor-oval__caliza":421000,"mesa-comedor-oval__carrara":559000,"mesa-comedor-oval__cuarcita":430000,"mesa-comedor-oval__granito":450000,"mesa-comedor-oval__macael":513000,"mesa-comedor-oval__marquina":568000,"mesa-comedor-oval__travertino":460000,"mesa-comedor-oval__verde-alpi":839000,"mesa-comedor-rect__calacatta":445000,"mesa-comedor-rect__caliza":247000,"mesa-comedor-rect__carrara":328000,"mesa-comedor-rect__cuarcita":253000,"mesa-comedor-rect__granito":264000,"mesa-comedor-rect__macael":301000,"mesa-comedor-rect__marquina":334000,"mesa-comedor-rect__travertino":270000,"mesa-comedor-rect__verde-alpi":492000,"mesa-comedor-red__calacatta":264000,"mesa-comedor-red__caliza":146000,"mesa-comedor-red__carrara":194000,"mesa-comedor-red__cuarcita":150000,"mesa-comedor-red__granito":157000,"mesa-comedor-red__macael":179000,"mesa-comedor-red__marquina":198000,"mesa-comedor-red__travertino":160000,"mesa-comedor-red__verde-alpi":292000,"mesa-parchis-taracea-piedra":450000,"panel__calacatta":23000,"panel__caliza":13000,"panel__carrara":17000,"panel__cuarcita":13000,"panel__granito":14000,"panel__macael":16000,"panel__marquina":17000,"panel__travertino":14000,"panel__verde-alpi":26000,"peana__calacatta":124000,"peana__caliza":69000,"peana__carrara":91000,"peana__cuarcita":70000,"peana__granito":73000,"peana__macael":84000,"peana__marquina":93000,"peana__travertino":75000,"peana__verde-alpi":137000,"pisapapeles__calacatta":7400,"pisapapeles__caliza":4100,"pisapapeles__carrara":5500,"pisapapeles__cuarcita":4200,"pisapapeles__granito":4400,"pisapapeles__macael":5000,"pisapapeles__marquina":5600,"pisapapeles__travertino":4500,"pisapapeles__verde-alpi":8200,"a01e__travertino":399000,"a01e__caliza":365000,"a01e__macael":445000,"a01e__carrara":485000,"a01e__marquina":493000,"a01e__granito":390000,"a01e__cuarcita":373000,"a01e__calacatta":657000,"a01e__verde-alpi":727000,"a01h__travertino":425000,"a01h__caliza":389000,"a01h__macael":474000,"a01h__carrara":516000,"a01h__marquina":525000,"a01h__granito":416000,"a01h__cuarcita":398000,"a01h__calacatta":700000,"a01h__verde-alpi":775000,"a01a__travertino":439000,"a01a__caliza":401000,"a01a__macael":490000,"a01a__carrara":533000,"a01a__marquina":542000,"a01a__granito":430000,"a01a__cuarcita":411000,"a01a__calacatta":723000,"a01a__verde-alpi":800000,"a01d__travertino":389000,"a01d__caliza":356000,"a01d__macael":434000,"a01d__carrara":472000,"a01d__marquina":481000,"a01d__granito":381000,"a01d__cuarcita":364000,"a01d__calacatta":641000,"a01d__verde-alpi":709000,"a02a__travertino":159000,"a02a__caliza":145000,"a02a__macael":177000,"a02a__carrara":193000,"a02a__marquina":196000,"a02a__granito":156000,"a02a__cuarcita":149000,"a02a__calacatta":262000,"a02a__verde-alpi":290000,"a02c__travertino":189000,"a02c__caliza":173000,"a02c__macael":211000,"a02c__carrara":230000,"a02c__marquina":234000,"a02c__granito":185000,"a02c__cuarcita":177000,"a02c__calacatta":311000,"a02c__verde-alpi":345000,"a02b__travertino":179000,"a02b__caliza":164000,"a02b__macael":200000,"a02b__carrara":217000,"a02b__marquina":221000,"a02b__granito":175000,"a02b__cuarcita":167000,"a02b__calacatta":295000,"a02b__verde-alpi":326000,"a03a__travertino":249000,"a03a__caliza":228000,"a03a__macael":278000,"a03a__carrara":302000,"a03a__marquina":308000,"a03a__granito":244000,"a03a__cuarcita":233000,"a03a__calacatta":410000,"a03a__verde-alpi":454000,"a03b__travertino":269000,"a03b__caliza":246000,"a03b__macael":300000,"a03b__carrara":327000,"a03b__marquina":332000,"a03b__granito":263000,"a03b__cuarcita":252000,"a03b__calacatta":443000,"a03b__verde-alpi":490000,"a03c__travertino":299000,"a03c__caliza":273000,"a03c__macael":334000,"a03c__carrara":363000,"a03c__marquina":369000,"a03c__granito":293000,"a03c__cuarcita":280000,"a03c__calacatta":492000,"a03c__verde-alpi":545000,"a05a__travertino":169000,"a05a__caliza":155000,"a05a__macael":189000,"a05a__carrara":205000,"a05a__marquina":209000,"a05a__granito":165000,"a05a__cuarcita":158000,"a05a__calacatta":278000,"a05a__verde-alpi":308000,"a05b__travertino":159000,"a05b__caliza":145000,"a05b__macael":177000,"a05b__carrara":193000,"a05b__marquina":196000,"a05b__granito":156000,"a05b__cuarcita":149000,"a05b__calacatta":262000,"a05b__verde-alpi":290000,"a05c__travertino":185000,"a05c__caliza":169000,"a05c__macael":206000,"a05c__carrara":225000,"a05c__marquina":229000,"a05c__granito":181000,"a05c__cuarcita":173000,"a05c__calacatta":305000,"a05c__verde-alpi":337000,"a06d__travertino":89000,"a06d__caliza":81000,"a06d__macael":99000,"a06d__carrara":108000,"a06d__marquina":110000,"a06d__granito":87000,"a06d__cuarcita":83000,"a06d__calacatta":147000,"a06d__verde-alpi":162000,"a06e__travertino":95000,"a06e__caliza":87000,"a06e__macael":106000,"a06e__carrara":115000,"a06e__marquina":117000,"a06e__granito":93000,"a06e__cuarcita":89000,"a06e__calacatta":156000,"a06e__verde-alpi":173000,"a06f__travertino":84000,"a06f__caliza":77000,"a06f__macael":94000,"a06f__carrara":102000,"a06f__marquina":104000,"a06f__granito":82000,"a06f__cuarcita":79000,"a06f__calacatta":138000,"a06f__verde-alpi":153000,"a10a__travertino":169000,"a10a__caliza":155000,"a10a__macael":189000,"a10a__carrara":205000,"a10a__marquina":209000,"a10a__granito":165000,"a10a__cuarcita":158000,"a10a__calacatta":278000,"a10a__verde-alpi":308000,"a12a__travertino":218000,"a12a__caliza":199000,"a12a__macael":243000,"a12a__carrara":265000,"a12a__marquina":269000,"a12a__granito":213000,"a12a__cuarcita":204000,"a12a__calacatta":359000,"a12a__verde-alpi":397000,"a12b__travertino":249000,"a12b__caliza":228000,"a12b__macael":278000,"a12b__carrara":302000,"a12b__marquina":308000,"a12b__granito":244000,"a12b__cuarcita":233000,"a12b__calacatta":410000,"a12b__verde-alpi":454000,"a12c__travertino":239000,"a12c__caliza":219000,"a12c__macael":267000,"a12c__carrara":290000,"a12c__marquina":295000,"a12c__granito":234000,"a12c__cuarcita":224000,"a12c__calacatta":394000,"a12c__verde-alpi":436000,"a21a__travertino":59000,"a21a__caliza":54000,"a21a__macael":66000,"a21a__carrara":72000,"a21a__marquina":73000,"a21a__granito":58000,"a21a__cuarcita":55000,"a21a__calacatta":97000,"a21a__verde-alpi":108000,"a21b__travertino":75000,"a21b__caliza":69000,"a21b__macael":84000,"a21b__carrara":91000,"a21b__marquina":93000,"a21b__granito":73000,"a21b__cuarcita":70000,"a21b__calacatta":124000,"a21b__verde-alpi":137000,"a21c__travertino":94000,"a21c__caliza":86000,"a21c__macael":105000,"a21c__carrara":114000,"a21c__marquina":116000,"a21c__granito":92000,"a21c__cuarcita":88000,"a21c__calacatta":155000,"a21c__verde-alpi":171000});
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
