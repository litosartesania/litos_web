const menuButton = document.querySelector('.menu-button');
const mobileMenu = document.querySelector('.mobile-menu');
const sectionNav = document.querySelector('.section-nav');
const menuLinks = mobileMenu ? [...mobileMenu.querySelectorAll('a')] : [];
const content = document.querySelector('main');
const footer = document.querySelector('.site-footer');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function setMenu(open, returnFocus = true) {
  if (!menuButton || !mobileMenu) return;
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Cerrar menú de navegación' : 'Abrir menú de navegación');
  mobileMenu.hidden = !open;
  if (sectionNav) sectionNav.inert = open;
  document.body.classList.toggle('menu-open', open);
  if (content) content.inert = open;
  if (footer) footer.inert = open;
  if (open) menuLinks[0]?.focus();
  else if (returnFocus) menuButton.focus();
}

menuButton?.addEventListener('click', () => {
  setMenu(menuButton.getAttribute('aria-expanded') !== 'true');
});
menuLinks.forEach((link) => link.addEventListener('click', () => setMenu(false, false)));

document.addEventListener('keydown', (event) => {
  if (menuButton?.getAttribute('aria-expanded') !== 'true') return;
  if (event.key === 'Escape') {
    event.preventDefault();
    setMenu(false);
  }
  if (event.key === 'Tab') {
    const focusable = [menuButton, ...menuLinks];
    const index = focusable.indexOf(document.activeElement);
    if (event.shiftKey && index <= 0) {
      event.preventDefault();
      focusable[focusable.length - 1].focus();
    } else if (!event.shiftKey && index === focusable.length - 1) {
      event.preventDefault();
      focusable[0].focus();
    }
  }
});

const mobileBreakpoint = window.matchMedia('(max-width: 1080px)');
mobileBreakpoint.addEventListener('change', () => {
  if (!mobileBreakpoint.matches && menuButton?.getAttribute('aria-expanded') === 'true') setMenu(false, false);
});

// Keep the second row in reach even on small touch screens and at browser zoom.
if (sectionNav) {
  const rail = sectionNav.querySelector('.section-links');
  const items = [...rail.children];
  const current = () => rail.querySelector('[aria-current="location"],[aria-pressed="true"]');
  function arrow(direction, label) {
    const button = document.createElement('button');
    button.className = 'section-arrow';
    button.type = 'button';
    button.setAttribute('aria-label', label);
    button.addEventListener('click', () => {
      rail.scrollBy({left: direction * rail.clientWidth, behavior: reduceMotion ? 'instant' : 'smooth'});
    });
    return button;
  }
  const back = arrow(-1, 'Ver opciones anteriores');
  const next = arrow(1, 'Ver más opciones');
  sectionNav.prepend(back);
  sectionNav.append(next);
  function updateArrows() {
    back.disabled = rail.scrollLeft <= 1;
    next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 1;
  }
  function reveal(item) {
    if (!item || rail.scrollWidth <= rail.clientWidth) return;
    const bounds = rail.getBoundingClientRect();
    const rect = item.getBoundingClientRect();
    if (rect.left < bounds.left || rect.right > bounds.right) {
      rail.scrollLeft += (rect.left + rect.right - bounds.left - bounds.right) / 2;
    }
  }
  // Snap to groups of complete labels, including their counters, instead of cutting words.
  let layout = '';
  function fit() {
    if (sectionNav.hidden) return;
    const gap = parseFloat(getComputedStyle(rail).columnGap);
    const widths = items.map(el => el.getBoundingClientRect().width);
    const length = widths.reduce((a,b) => a+b) + gap * (items.length - 1);
    const room = sectionNav.clientWidth - 2 * parseFloat(getComputedStyle(sectionNav).paddingLeft);
    const paged = length > room + .5;
    const focused = rail.contains(document.activeElement) ? document.activeElement : null;
    sectionNav.classList.toggle('has-overflow', paged);
    const groups = [[]];
    let used = 0;
    const width = rail.clientWidth;
    items.forEach((item, index) => {
      if (paged && used && used + gap + widths[index] > width) {
        groups.push([]);
        used = 0;
      }
      groups.at(-1).push(item);
      used += (used ? gap : 0) + widths[index];
    });
    const key = paged ? groups.map(g => g.length).join('-') : 'all';
    if (layout !== key) {
      if (paged) {
        rail.replaceChildren(...groups.map(group => {
          const page = document.createElement('div');
          page.className = 'section-page';
          page.append(...group);
          return page;
        }));
      } else if (layout) rail.replaceChildren(...items);
      layout = key;
      focused?.focus({preventScroll:true});
    }
    reveal(focused || current());
    updateArrows();
  }
  const sizeObserver = new ResizeObserver(fit);
  sizeObserver.observe(sectionNav);
  for (const item of items) sizeObserver.observe(item);
  rail.addEventListener('scroll', updateArrows, {passive:true});
  rail.addEventListener('focusin', e => reveal(e.target));
  new MutationObserver(() => reveal(current())).observe(rail, {
    subtree:true, attributes:true, attributeFilter:['aria-pressed']
  });

  // Several mosaics can share one row. Honour the chosen motif within that row.
  const links = items.filter(item => item.hash);
  if (links.length) {
    const targets = links.map(a => document.getElementById(a.hash.slice(1)));
    const contact = document.getElementById('contacto');
    function markSection() {
      const top = sectionNav.getBoundingClientRect().bottom;
      const line = top + Math.max(0, innerHeight - top) * .28;
      if (contact && contact.getBoundingClientRect().top <= line) {
        current()?.removeAttribute('aria-current');
        return;
      }
      const positions = targets.map(el => el.getBoundingClientRect().top);
      const last = document.documentElement.scrollHeight - scrollY - innerHeight < 2;
      const row = last ? positions.at(-1) : positions.filter(y => y <= line).at(-1);
      let active = links.find((a, i) => a.hash === location.hash && positions[i] === row);
      if (!active && row !== undefined) active = links[positions.indexOf(row)];
      if (current() === (active || null)) return;
      for (const a of links) a.removeAttribute('aria-current');
      if (active) active.setAttribute('aria-current','location');
      reveal(active);
    }
    for (const name of ['scroll','hashchange','resize','pageshow']) {
      window.addEventListener(name, markSection, {passive:true});
    }
    markSection();
  }
}

const hero = document.querySelector('.hero');
if (hero && !reduceMotion && window.matchMedia('(pointer: fine)').matches) {
  hero.addEventListener('pointermove', (event) => {
    const position = Math.max(12, Math.min(82, (event.clientX / window.innerWidth) * 100));
    hero.style.setProperty('--light-x', `${position}%`);
  }, { passive: true });
}

// El navegador envía el formulario directamente. Solo Google confirma el registro
// en la pestaña de destino. El original y el correo alternativo siguen en LITOS.
const litosContactRecipient = 'litos.artesania@gmail.com';
for (const form of document.querySelectorAll('form[data-litos-contact]')) {
  const button = form.querySelector('button[type="submit"]');
  const feedback = form.querySelector('.contact-feedback');
  if (!button || !feedback) continue;

  const initialNotice = feedback.textContent;
  const fallback = document.createElement('div');
  fallback.className = 'contact-fallback';
  fallback.hidden = true;
  const explanation = document.createElement('p');
  explanation.textContent = 'Si Google no confirma el envío, puedes enviarnos la consulta por correo.';
  const gmail = document.createElement('a');
  gmail.textContent = 'Continuar en Gmail';
  gmail.target = '_blank';
  gmail.rel = 'noopener noreferrer';
  const emailApp = document.createElement('a');
  emailApp.textContent = 'Usar mi aplicación de correo';
  const links = document.createElement('div');
  links.className = 'contact-fallback-links';
  links.append(gmail, emailApp);
  fallback.append(explanation, links);
  feedback.after(fallback);

  form.addEventListener('input', () => {
    fallback.hidden = true;
    feedback.textContent = initialNotice;
    gmail.removeAttribute('href');
    emailApp.removeAttribute('href');
  });

  form.addEventListener('submit', (event) => {
    if (button.disabled || form.querySelector('.contact-honey').value || !form.reportValidity()) {
      event.preventDefault();
      return;
    }
    const topic = form.querySelector('#contact-topic').value;
    const subject = 'Consulta LITOS · ' + topic;
    const body = [
      'Nombre: ' + form.querySelector('#contact-name').value,
      'Correo de respuesta: ' + form.querySelector('#contact-email').value,
      'Asunto: ' + topic,
      '',
      form.querySelector('#contact-message').value
    ].join('\n');
    const composer = new URL('https://mail.google.com/mail/');
    composer.search = new URLSearchParams({
      view: 'cm', fs: '1', to: litosContactRecipient,
      su: subject, body
    }).toString();
    gmail.href = composer.href;
    emailApp.href = 'mailto:' + litosContactRecipient +
      '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body);

    feedback.textContent = 'Comprueba en la pestaña de Google si se ha registrado tu consulta.';
    fallback.hidden = false;
  });
}
