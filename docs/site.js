// JavaScript · site.js · PagesX / evergreen browsers
const root = document.documentElement;
const byId = id => document.getElementById(id);
const query = new URLSearchParams(location.search);
const labels = [...document.querySelectorAll('[data-ru]')];
const screens = [...document.querySelectorAll('[data-screen]')];
let screenName = 'editor';
let locale = query.get('lang') || (navigator.language.startsWith('ru') ? 'ru' : 'en');
const original = document.title;
for (const el of labels) el.dataset.en = el.innerText;
function show(screen) {
  screenName = screen;
  const image = byId('shot');
  image.src = 'screenshots/' + screen + '-' + locale + '.png';
  for (const button of screens) {
    const active = button.dataset.screen === screen;
    button.setAttribute('aria-pressed', String(active));
    if (active) image.alt = 'PagesX · ' + button.textContent;
  }
}
function translate(lang) {
  locale = lang === 'ru' ? 'ru' : 'en';
  root.lang = locale;
  document.title = locale === 'ru' ? 'PagesX · Документы Pages в Windows и Linux' : original;
  for (const el of labels) el.textContent = el.dataset[locale];
  document.querySelector('footer a[href^="privacy"]').href = locale === 'ru' ? 'privacy.html#ru' : 'privacy.html';
  show(screenName);
}
function theme(dark) {
  root.classList.toggle('dark', dark);
  byId('theme').setAttribute('aria-pressed', String(dark));
  byId('theme').querySelector('path').setAttribute('d', dark ?
    'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2' :
    'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z');
}
for (const b of screens) b.onclick = () => show(b.dataset.screen);
byId('lang').onclick = () => {
  translate(locale === 'ru' ? 'en' : 'ru');
  query.set('lang', locale);
  history.replaceState(null, '', '?' + query + location.hash);
};
byId('theme').onclick = () => theme(!root.classList.contains('dark'));
translate(locale);
theme(matchMedia('(prefers-color-scheme: dark)').matches);
