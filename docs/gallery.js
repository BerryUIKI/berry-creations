;(function () {
  const dialog = document.querySelector('.poster-dialog');
  if (dialog && typeof dialog.showModal === 'function') {
    const poster = document.querySelector('.studio-poster');
    const zoom = document.querySelector('[data-zoom]');
    const viewport = dialog.querySelector('.poster-scroll');
    zoom.hidden = false;
    function enlarge() {
      if (!viewport.firstChild) {
        const image = poster.cloneNode();
        image.removeAttribute('class');
        viewport.appendChild(image);
      }
      dialog.showModal();
      viewport.scrollTo(0, 0);
    }
    zoom.onclick = enlarge;
    poster.onclick = enlarge;
    dialog.onclick = function (event) {
      if (event.target === dialog) dialog.close();
    };
    dialog.onkeydown = function (event) { event.stopPropagation(); };
  }
  const copy = document.querySelector('[data-share-album], [data-copy-prompt]');
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.onclick = async function () {
      const promptText = document.querySelector('#pet-prompt');
      const value = promptText ? promptText.textContent : location.origin + location.pathname;
      const label = copy.textContent;
      try {
        await navigator.clipboard.writeText(value);
        copy.textContent = '✓';
        setTimeout(() => { copy.textContent = label; }, 1600);
      } catch {
        window.prompt(label, value);
      }
    };
  }
  const moves = document.querySelector('#pet-moves');
  if (!moves) return;
  const pet = document.querySelector('.pet-frame');
  let timer;
  moves.hidden = false;
  moves.onclick = function (event) {
    const button = event.target.closest('[data-move]');
    if (!button) return;
    clearInterval(timer);
    const row = Number(button.dataset.move);
    const frames = [6, 8, 8, 4, 5, 8, 6, 6][row];
    let tick = 0;
    function draw() {
      pet.style.backgroundPosition = (-192 * (tick % frames)) + 'px ' + (-208 * row) + 'px';
      if (++tick >= frames * 3) clearInterval(timer);
    }
    draw();
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) timer = setInterval(draw, 145);
  };
})();
document.querySelector('#theme').onclick = () => {
  const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('theme', theme); } catch {}
};
const menu = document.querySelector('.langs');
menu.querySelectorAll('a').forEach(a => a.onclick = () => {
  try { localStorage.setItem('lang', a.pathname.split('/')[1]); } catch {}
});
document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
document.addEventListener('keydown', e => {
  if (menu.open && e.key === 'Escape') {
    menu.open = false;
    menu.querySelector('summary').focus();
  }
});

const share = document.querySelector('[data-native-share]');
if (share && navigator.share) {
  share.hidden = false;
  const copyLink = document.querySelector('[data-share-album]');
  if (copyLink) copyLink.hidden = true;
  share.onclick = async () => {
    const url = location.origin + location.pathname;
    try { await navigator.share({ title: document.title, url }); }
    catch (err) { if (err.name !== 'AbortError') window.prompt(share.textContent, url); }
  };
}
for (const tag of document.querySelectorAll('[data-launched]')) {
  const age = Date.now() - Date.parse(tag.dataset.launched);
  tag.hidden = !(age >= 0 && age < 14 * 86400000);
}

// Preserve the native link and details controls on touch screens and without JS.
let activeQR;
for (const install of document.querySelectorAll('.install')) {
  const qr = install.querySelector('.qr');
  const trigger = qr.querySelector('summary');
  let timer;
  let pinned = false;
  function closeQR() {
    clearTimeout(timer);
    pinned = false;
    qr.open = false;
  }
  function positionQR() {
    if (activeQR && activeQR !== closeQR) activeQR();
    activeQR = closeQR;
    const rect = install.getBoundingClientRect();
    const below = innerHeight - rect.bottom;
    const above = rect.top > below;
    qr.classList.toggle('above', above);
    qr.querySelector('.qr-card').style.maxHeight = Math.max(140, (above ? rect.top : below) - 24) + 'px';
  }
  install.addEventListener('pointerenter', e => {
    clearTimeout(timer);
    if (e.pointerType === 'mouse' && !qr.open) {
      timer = setTimeout(() => { positionQR(); qr.open = true; }, 140);
    }
  });
  install.addEventListener('pointerleave', () => {
    clearTimeout(timer);
    if (!pinned) timer = setTimeout(closeQR, 240);
  });
  trigger.onclick = e => {
    e.preventDefault();
    clearTimeout(timer);
    if (pinned) return closeQR();
    pinned = true;
    positionQR();
    qr.open = true;
  };
  install.querySelector('a').addEventListener('click', closeQR);
  document.addEventListener('pointerdown', e => { if (!install.contains(e.target)) closeQR(); });
  document.addEventListener('focusin', e => { if (!install.contains(e.target)) closeQR(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeQR(); });
  window.addEventListener('resize', () => { if (qr.open) positionQR(); });
}
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  let nextMessage = 0;
  const messages = new IntersectionObserver(entries => {
    const now = performance.now();
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      nextMessage = Math.max(now, nextMessage);
      entry.target.style.setProperty('--delay', (nextMessage - now) + 'ms');
      nextMessage += 260;
      entry.target.classList.add('sent');
      messages.unobserve(entry.target);
    }
  }, {rootMargin: '0px 0px 0px 0px'});
  document.querySelectorAll('.chats .message').forEach(row => messages.observe(row));
}

const wallView = document.querySelector('.wall-view');
if (wallView) {
  const thumbs = Array.from(document.querySelectorAll('.walls button'));
  const full = wallView.querySelector('img');
  let current = 0;
  function show(index) {
    current = (index + thumbs.length) % thumbs.length;
    const image = thumbs[current].querySelector('img');
    full.src = image.src;
    full.alt = image.alt;
    wallView.querySelector('strong').textContent = image.alt;
  }
  thumbs.forEach((button, i) => button.onclick = () => {
    show(i);
    wallView.showModal();
  });
  wallView.querySelectorAll('[data-step]').forEach(button => {
    button.onclick = () => show(current + Number(button.dataset.step));
  });
  wallView.onkeydown = e => {
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  };
  wallView.onclick = e => { if (e.target === wallView) wallView.close(); };
  let start;
  full.ontouchstart = e => { start = e.touches[0]; };
  full.ontouchend = e => {
    if (!start) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    if (Math.abs(dx) > Math.max(48, Math.abs(dy))) show(current + (dx < 0 ? 1 : -1));
    start = null;
  };
}
