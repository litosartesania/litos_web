const menuButton = document.querySelector('.menu-button');
const mobileMenu = document.querySelector('.mobile-menu');
const menuLinks = mobileMenu ? [...mobileMenu.querySelectorAll('a')] : [];
const content = document.querySelector('main');
const footer = document.querySelector('.site-footer');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function setMenu(open, returnFocus = true) {
  if (!menuButton || !mobileMenu) return;
  menuButton.setAttribute('aria-expanded', String(open));
  mobileMenu.hidden = !open;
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

const hero = document.querySelector('.hero');
if (hero && !reduceMotion && window.matchMedia('(pointer: fine)').matches) {
  hero.addEventListener('pointermove', (event) => {
    const position = Math.max(12, Math.min(82, (event.clientX / window.innerWidth) * 100));
    hero.style.setProperty('--light-x', `${position}%`);
  }, { passive: true });
}

// Contacto: POST asíncrono con confirmación; nunca sacamos al cliente de LITOS a una página 521.
// Si el proveedor no responde, se conserva el texto y se ofrecen métodos de envío alternativos.
// Los enlaces de correo solo se abren cuando el visitante los pulsa (ningún envío se simula).
const litosContactRecipient = 'litos.artesania@gmail.com';
for (const form of document.querySelectorAll('form[data-litos-contact]')) {
  const button = form.querySelector('button[type="submit"]');
  const feedback = form.querySelector('.contact-feedback');
  if (!button || !feedback) continue;

  const fallback = document.createElement('div');
  fallback.className = 'contact-fallback';
  fallback.hidden = true;
  const explanation = document.createElement('p');
  explanation.textContent = 'El envío automático no está disponible. Conservamos tu consulta para que puedas enviarla desde tu correo.';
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

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!form.reportValidity() || button.disabled) return;

    const fields = Object.fromEntries(new FormData(form).entries());
    if (fields._honey) return;
    const topic = String(fields.asunto || 'Consulta general');
    const subject = 'Consulta LITOS · ' + topic;
    const body = [
      'Nombre: ' + String(fields.nombre || ''),
      'Correo de respuesta: ' + String(fields.email || ''),
      'Asunto: ' + topic,
      '',
      String(fields.mensaje || '')
    ].join('\n');
    const message = { ...fields, _subject: subject };
    const composer = new URL('https://mail.google.com/mail/');
    composer.search = new URLSearchParams({
      view: 'cm', fs: '1', to: litosContactRecipient,
      su: subject, body
    }).toString();
    gmail.href = composer.href;
    emailApp.href = 'mailto:' + litosContactRecipient +
      '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body);

    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    fallback.hidden = true;
    feedback.textContent = 'Enviando la consulta…';
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch('https://formsubmit.co/ajax/' + encodeURIComponent(litosContactRecipient), {
        method: 'POST',
        mode: 'cors',
        credentials: 'omit',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(message),
        signal: controller.signal
      });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const result = await response.json();
      if (String(result?.success).toLowerCase() !== 'true') {
        throw new Error('Proveedor sin confirmación');
      }
      feedback.textContent = 'El servicio de recepción ha aceptado tu consulta. Gracias por contactar.';
      form.reset();
    } catch (_error) {
      // Ni descartamos el contenido ni afirmamos que se haya enviado.
      feedback.textContent = 'No hemos podido confirmar el envío automático de tu consulta.';
      fallback.hidden = false;
    } finally {
      clearTimeout(timeout);
      button.disabled = false;
      button.removeAttribute('aria-busy');
    }
  });
}
