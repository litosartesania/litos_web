/* Muestrario de la colección. Cada radiogrupo pertenece a una única pieza. */
window.LitosPiedras = (() => {
  'use strict';
  // Pages inserts only validated integer cents here. Offline previews use the original estimates.
  const priceCents = Object.freeze({});
  const whole = new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR',maximumFractionDigits:0});
  const decimal = new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR'});
  function publishedPrice(key) {
    const cents = priceCents[key];
    if (!Number.isSafeInteger(cents) || cents < 1) return '';
    return (cents % 100 ? decimal : whole).format(cents / 100);
  }

  // Identificador, nombre, índice de referencia por m², color de respaldo y fuente.
  const materials = [
    ["travertino","Travertino beige",70,"#cdb69a","https://preciom2.com/guias/revestimientos/piedra-natural/"],
    ["caliza","Caliza Campaspero",50,"#dfccb1","https://canustone.com/"],
    ["macael","Mármol Blanco Macael",97,"#eeebe6","https://interpiedrahispanica.es/wp-content/uploads/2025/05/TARIFA-BLANCO-MACAEL-MADRID-FEBRERO-2025.pdf"],
    ["carrara","Mármol Carrara",120,"#dddde0","https://preciom2.com/guias/revestimientos/marmol-blanco-carrara/"],
    ["marquina","Mármol Negro Marquina",125,"#343231","https://preciom2.com/guias/revestimientos/marmol-blanco-carrara/"],
    ["granito","Granito gris",65,"#99958f","https://preciom2.com/guias/revestimientos/piedra-natural/"],
    ["cuarcita","Cuarcita común",55,"#aeaaa0","https://preciom2.com/guias/revestimientos/piedra-natural/"],
    ["calacatta","Mármol Calacatta Gold",221,"#f3ebdc","https://www.tiendadelmarmol.com/es/piedranatural/marmol-lujo-calacatta-gold-precio-m2"],
    ["verde-alpi","Mármol Verde Alpi",262,"#174735","https://colourofstone.com/es/shop/piedra-natural/azulejos/verde-alpi/"]
  ];
  const texture = id => 'assets/catalogo/muestras/' + id + '.webp';

  // El índice de la piedra pondera un 30 % de la estimación de catálogo.
  // El redondeo se aplica una sola vez, después de calcular el importe.
  function priceByIndex(base, index, {reference=70, increment=10}={}) {
    const amount = base * (.7 + .3 * index / reference);
    return Math.round(amount / increment) * increment;
  }

  function selector(label, onSelect) {
    const group = document.createElement('div');
    group.className = 'stone-samples';
    group.setAttribute('role', 'radiogroup');
    group.setAttribute('aria-label', label);
    const buttons = materials.map(([id, name, , color]) => {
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

  return Object.freeze({materials, texture, selector, mark, priceByIndex, publishedPrice});
})();
