/* Counts visits, on the published page only. It sets no cookie and sends no name, no search words and no answers from the checking page.
   Which gene change was opened goes in a note of its own, and is kept only as a total for the day. The counter is on the maker's own website.
   ?count=off leaves this browser out, ?count=on puts it back. That choice stays in the browser. */
(() => {
  const asked = new URLSearchParams(location.search), choice = asked.get('count');
  let out = false;
  try {
    if (choice === 'off') localStorage.setItem('cmt2e-count', 'off');
    if (choice === 'on') localStorage.removeItem('cmt2e-count');
    out = localStorage.getItem('cmt2e-count') === 'off';
  } catch { /* the browser keeps nothing */ }
  if (choice === 'off' || choice === 'on') {
    const note = document.createElement('p'); note.setAttribute('role', 'status'); note.className = 'count-note';
    note.textContent = out ? 'Visits from this browser are no longer counted.' : choice === 'on' ? 'Visits from this browser are counted again.' : 'This browser could not save that choice. Try it outside private browsing.';
    document.body.append(note); setTimeout(() => note.remove(), 8000);
  }
  if (out || location.hostname !== 'jberon.github.io' || navigator.globalPrivacyControl || navigator.doNotTrack === '1' || navigator.webdriver) return;

  const post = what => fetch('https://www.joshuaberon.com/e/', { method: 'POST', mode: 'no-cors', credentials: 'omit', referrerPolicy: 'no-referrer', keepalive: true, body: JSON.stringify(what) }).catch(() => {});
  const plain = location.pathname.includes('/change/');
  let from = '', zone = '', here = '', last = null;
  try { from = new URL(document.referrer).hostname.replace(/^www\./, ''); if (from === location.hostname) from = ''; } catch { /* opened directly */ }
  try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch { /* not told */ }
  const send = (event, detail = '') => post({ e: event, p: '/cmt2e-evidence/' + here, d: detail, r: from, s: asked.get('utm_source'), m: asked.get('utm_medium'), c: asked.get('utm_campaign'),
    w: innerWidth < 640 ? 'phone' : innerWidth < 1024 ? 'tablet' : 'desktop', z: zone });

  function opened() {
    let name = '', about = [];
    if (plain) { const file = location.pathname.split('/').pop().replace(/\.html$/, ''); name = file && file !== 'index' ? 'plain-page' : 'plain-list'; if (name === 'plain-page') about = [file]; }
    else {
      const [path, query = ''] = location.hash.replace(/^#/, '').split('?'), [, page = '', id = ''] = path.split('/'), words = new URLSearchParams(query);
      name = /^[a-z-]*$/.test(page) ? page : 'missing';
      try { about = page === 'change' ? [decodeURIComponent(id)] : page === 'compare' ? ['a', 'b', 'c', 'd'].map(k => words.get(k)) : []; } catch { /* a stray % in the address */ }
      about.key = page === 'person' ? id : '';
    }
    about.key = [name, ...about, about.key].join('|');
    if (about.key === last) return; // another part of the same page
    last = about.key; here = name; send('view');
    for (const change of about) if (change) post({ e: 'change', d: change });
  }
  opened(); if (!plain) addEventListener('hashchange', opened);

  document.addEventListener('click', e => {
    const a = e.target.closest?.('a[href]'); if (!a) return;
    const to = a.href, host = a.hostname.replace(/^www\./, '');
    if (a.protocol === 'mailto:') send('email');
    else if (/\.xlsx$/.test(a.pathname)) send('excel', a.pathname.split('/').pop());
    else if (a.hasAttribute('download') || /\/raw\/|\.(zip|ris|svg|csv)$/.test(a.pathname)) send('download', (a.getAttribute('download') || a.pathname.split('/').pop()).replace(/^(NEFL|list)-.*/, 'one-change.csv')); // never the gene change in the name of a file
    else if (a.protocol !== 'https:' || host === location.hostname) return;
    else if (/github\.com\/.*\/issues\/new/.test(to)) send('contribute');
    else if (host === 'github.com') send('github');
    else if (host.startsWith('give.')) send('fundraiser');
    else send(/pubmed|\/pmc\/|pmc\.|doi\.org|europepmc/.test(to) ? 'paper' : 'link', host);
  });
  document.addEventListener('submit', e => { if (e.target.matches('.find')) send('search'); });
  document.addEventListener('play', e => { if (!e.target.dataset.counted) { e.target.dataset.counted = 'yes'; send('video'); } }, true);
  document.addEventListener('ended', () => send('video_end'), true);
  document.addEventListener('copy', () => send('copy'));
  let seconds = 0; const clock = setInterval(() => {
    if (document.hidden) return;
    seconds += 5; if (seconds === 60) send('stayed_1m'); if (seconds === 300) { send('stayed_5m'); clearInterval(clock); }
  }, 5000);
})();
