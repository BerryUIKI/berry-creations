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

const wechat = document.querySelector('[data-qr]');
if (wechat && typeof HTMLDialogElement !== 'undefined') {
  const modal = document.querySelector('.wx');
  wechat.setAttribute('aria-haspopup', 'dialog');
  wechat.removeAttribute('aria-description');
  wechat.removeAttribute('title');
  wechat.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    modal.showModal();
  };
  modal.onclick = event => { if (event.target === modal) modal.close(); };
}
const share = document.querySelector('[data-native-share]');
if (share && navigator.share) {
  share.hidden = false;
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
