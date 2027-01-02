/* The small tools that both pages use: the page of the dataset (app.js), and the page that shows one person at a time to be checked (review.js). */
function make(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'on') Object.entries(v).forEach(([name, f]) => el.addEventListener(name, f));
    else el.setAttribute(k === 'cls' ? 'class' : k, v === true ? '' : v);
  }
  el.append(...children.flat(9).filter(c => c !== null && c !== undefined && c !== false && c !== ''));
  return el;
}
const link = (to, ...words) => make('a', { href: to }, ...words);
const many = (n, one, more) => `${n.toLocaleString('en')} ${n === 1 ? one : more || one + 's'}`;
const sum = (list, f) => list.reduce((n, x) => n + f(x), 0);
const cap = s => s.charAt(0).toUpperCase() + s.slice(1), low = s => /^(Achilles|Babinski|Romberg|MRI|CMTNS)\b/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1);
const num = x => /^-?\d+(\.\d+)?$/.test(x ?? '') ? Number(x) : null;
const uniq = list => [...new Set(list)];
const say = words => { document.getElementById('said').textContent = words; };

function group(list, key) {
  const out = new Map();
  for (const x of list) { const k = key(x); out.has(k) ? out.get(k).push(x) : out.set(k, [x]); }
  return out;
}

function save(name, rows) {
  const cell = x => '"' + String(x ?? '').replace(/"/g, '""') + '"';
  const file = new Blob(['\ufeff' + rows.map(r => r.map(cell).join(',')).join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' });
  const a = make('a', { href: URL.createObjectURL(file), download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function copyButton(label, text) {
  const byHand = make('label', { cls: 'by-hand', hidden: true }, 'This browser does not let the button copy. Select these words and copy them:', make('textarea', { rows: 5, readonly: true, on: { focus: () => { box.value = text(); box.select(); } } })), box = byHand.lastChild;
  const b = make('button', { type: 'button', on: { click: async () => {
    try { await navigator.clipboard.writeText(text()); b.textContent = 'Copied'; say('Copied'); byHand.hidden = true; setTimeout(() => { b.textContent = label; }, 1800); }
    catch { (b.closest('.actions') || b).after(byHand); byHand.hidden = false; box.blur(); box.focus(); } // it takes the words when it is clicked, so they are never older than the answers
  } } }, label);
  return b;
}
const listHash = name => '#' + encodeURIComponent(name).replace(/\*/g, '%2A'), reviewAt = name => 'review.html' + (name ? listHash(name) : ''); // the page with one person per screen, and a list in it
