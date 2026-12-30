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
