// Calc-Desk frontend — plain JS. Every calculation is done by the Python (FastAPI) backend.
const API_BASE = '';
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);

/* ---------- helpers ---------- */
let toastTimer;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 3000);
}
const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = (v, max = 2) => new Intl.NumberFormat(undefined, { maximumFractionDigits: max }).format(v);

async function api(path, options = {}) {
  const res = await fetch(API_BASE + path, { headers: { Accept: 'application/json', ...(options.headers || {}) }, ...options });
  let data = {};
  try { data = await res.json(); } catch { /* non-JSON error body */ }
  if (!res.ok) {
    const d = data.detail;
    throw new Error(typeof d === 'string' ? d : Array.isArray(d) ? d.map((x) => x.msg).join('; ') : 'Request failed.');
  }
  return data;
}
const post = (path, body) => api(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

/* ---------- tabs ---------- */
function showTab(name) {
  $$('.tab').forEach((t) => {
    const on = t.dataset.tab === name;
    t.classList.toggle('active', on);
    t.setAttribute('aria-selected', on);
  });
  $$('.panel').forEach((p) => {
    const on = p.id === 'panel-' + name;
    p.classList.toggle('active', on);
    p.hidden = !on;
  });
  window.scrollTo({ top: 0 });
  if (location.hash !== '#' + name) history.replaceState(null, '', '#' + name);
}
$$('.tab').forEach((t) => t.addEventListener('click', () => showTab(t.dataset.tab)));

/* ---------- backend status ---------- */
async function checkBackend() {
  const badge = $('#connection');
  try {
    const d = await api('/api/health');
    badge.classList.add('online');
    badge.querySelector('em').textContent = 'Python online';
    badge.title = `${d.message} · v${d.version}`;
  } catch {
    badge.classList.remove('online');
    badge.querySelector('em').textContent = 'Backend offline';
    badge.title = 'Start the FastAPI server and refresh.';
  }
}

/* ---------- scientific calculator ---------- */
const expr = $('#sciExpr');
let angleMode = 'DEG';
let lastAnswer = '';

// Pretty symbols -> plain Python expression syntax.
const toPython = (s) => s.replace(/×/g, '*').replace(/÷/g, '/').replace(/[−–]/g, '-').replace(/π/g, 'pi').replace(/\^/g, '**');

function insertAtCursor(text) {
  const start = expr.selectionStart ?? expr.value.length;
  const end = expr.selectionEnd ?? start;
  expr.value = expr.value.slice(0, start) + text + expr.value.slice(end);
  const pos = start + text.length;
  expr.setSelectionRange(pos, pos);
}

async function calcScientific() {
  const raw = expr.value.trim();
  const ans = $('#sciAnswer');
  if (!raw) { ans.textContent = '0'; ans.classList.remove('err'); return; }
  $('#sciStatus').textContent = 'Calculating…';
  try {
    const d = await post('/api/scientific/calculate', { expression: toPython(raw), angle_mode: angleMode });
    lastAnswer = String(d.result);
    ans.classList.remove('err');
    ans.textContent = Number(d.result).toLocaleString(undefined, { maximumFractionDigits: 10 });
    $('#sciStatus').textContent = 'Python ✓';
  } catch (e) {
    ans.classList.add('err');
    ans.textContent = e.message;
    $('#sciStatus').textContent = 'Error';
  }
}

$('#keys').addEventListener('click', (ev) => {
  const b = ev.target.closest('button[data-i]');
  if (!b) return;
  insertAtCursor(b.dataset.i);
  if (navigator.vibrate) navigator.vibrate(8);
});
$('#sciEq').addEventListener('click', calcScientific);
$('#sciClear').addEventListener('click', () => {
  expr.value = '';
  $('#sciAnswer').textContent = '0';
  $('#sciAnswer').classList.remove('err');
  $('#sciStatus').textContent = 'Cleared';
});
$('#sciBack').addEventListener('click', () => {
  const s = expr.selectionStart ?? expr.value.length;
  const e = expr.selectionEnd ?? s;
  if (s === e && s > 0) { expr.value = expr.value.slice(0, s - 1) + expr.value.slice(e); expr.setSelectionRange(s - 1, s - 1); }
  else { expr.value = expr.value.slice(0, s) + expr.value.slice(e); expr.setSelectionRange(s, s); }
});
$('#sciAns').addEventListener('click', () => { if (lastAnswer) insertAtCursor('(' + lastAnswer + ')'); else toast('No previous answer yet.'); });
$('#angleBtn').addEventListener('click', () => {
  angleMode = angleMode === 'DEG' ? 'RAD' : 'DEG';
  $('#angleBtn').textContent = angleMode;
  $('#angleLabel').textContent = angleMode;
});
expr.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); calcScientific(); } });

/* ---------- financial tools ---------- */
// fields: [id, label, default] — values are sent to the backend in this order.
const finConfig = {
  emi: { title: 'EMI calculator', desc: 'Estimate your monthly loan payment.', fields: [['principal', 'Loan amount (₹)', 250000], ['rate', 'Annual interest rate (%)', 8.5], ['years', 'Tenure (years)', 5]] },
  sip: { title: 'SIP calculator', desc: 'Estimate the value of monthly investments.', fields: [['monthly', 'Monthly investment (₹)', 3000], ['rate', 'Expected annual return (%)', 12], ['years', 'Period (years)', 10]] },
  lump: { title: 'Compound interest', desc: 'See how an investment may grow.', fields: [['principal', 'Principal (₹)', 50000], ['rate', 'Annual interest rate (%)', 8], ['years', 'Time (years)', 5], ['frequency', 'Compounding per year', 4]] },
  gst: { title: 'GST calculator', desc: 'Add GST, or remove it from an inclusive price.', fields: [['amount', 'Amount (₹)', 1000], ['rate', 'GST rate (%)', 18], ['mode', 'Mode', 1]] }
};
let finType = 'emi';

function renderFin(type) {
  finType = type;
  const c = finConfig[type];
  $('#finTitle').textContent = c.title;
  $('#finDesc').textContent = c.desc;
  $$('#finChips .chip').forEach((b) => b.classList.toggle('selected', b.dataset.fin === type));
  $('#finFields').innerHTML = c.fields.map(([id, label, def]) =>
    id === 'mode'
      ? `<label class="field"><span>${label}</span><select class="input" id="fin-${id}"><option value="1">Add GST</option><option value="2">Remove GST</option></select></label>`
      : `<label class="field"><span>${label}</span><input class="input" id="fin-${id}" type="number" inputmode="decimal" min="0" step="any" value="${def}"></label>`
  ).join('');
  $('#finResult').className = 'card result';
  $('#finResult').innerHTML = '<span class="label">RESULTS</span><p class="sub">Enter values and calculate.</p>';
}
$$('#finChips .chip').forEach((b) => b.addEventListener('click', () => renderFin(b.dataset.fin)));
renderFin('emi');

$('#finForm').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const values = finConfig[finType].fields.map(([id]) => Number($('#fin-' + id).value));
  if (values.some((v) => !Number.isFinite(v) || v < 0)) { toast('Enter valid non-negative numbers.'); return; }
  const out = $('#finResult');
  out.className = 'card result';
  out.innerHTML = '<span class="label">RESULTS</span><p class="sub">Calculating with Python…</p>';
  try {
    const d = await post('/api/financial/calculate', { calculator: finType, values });
    out.innerHTML = '<span class="label">RESULTS</span><div class="rows">' +
      d.results.map((r, i) => `<div class="row ${i === d.results.length - 1 ? 'hl' : ''}"><span>${esc(r.label)}</span><b>${fmt(r.value)}</b></div>`).join('') + '</div>';
  } catch (e) {
    out.className = 'card result error';
    out.innerHTML = `<span class="label">COULD NOT CALCULATE</span><h2>Error</h2><p class="sub">${esc(e.message)}</p>`;
    toast(e.message);
  }
});

/* ---------- currency ---------- */
const currencies = [['USD', 'US Dollar'], ['INR', 'Indian Rupee'], ['EUR', 'Euro'], ['GBP', 'British Pound'], ['JPY', 'Japanese Yen'], ['AUD', 'Australian Dollar'], ['CAD', 'Canadian Dollar'], ['CHF', 'Swiss Franc'], ['CNY', 'Chinese Yuan'], ['AED', 'UAE Dirham'], ['SGD', 'Singapore Dollar'], ['SAR', 'Saudi Riyal'], ['ZAR', 'South African Rand'], ['NZD', 'New Zealand Dollar'], ['SEK', 'Swedish Krona'], ['NOK', 'Norwegian Krone'], ['KRW', 'South Korean Won'], ['THB', 'Thai Baht'], ['MYR', 'Malaysian Ringgit'], ['BDT', 'Bangladeshi Taka']];
const curOpts = currencies.map(([c, n]) => `<option value="${c}">${c} — ${n}</option>`).join('');
$('#curFrom').innerHTML = curOpts;
$('#curTo').innerHTML = curOpts;
$('#curFrom').value = 'USD';
$('#curTo').value = 'INR';
$('#curSwap').addEventListener('click', () => { const f = $('#curFrom'), t = $('#curTo'); [f.value, t.value] = [t.value, f.value]; });

$('#curForm').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const amount = Number($('#curAmount').value);
  if (!Number.isFinite(amount) || amount < 0) { toast('Enter a valid amount.'); return; }
  const out = $('#curResult');
  out.className = 'card result';
  out.innerHTML = '<span class="label">CONVERTED AMOUNT</span><h2>Loading…</h2><p class="sub">Fetching the latest rate.</p>';
  $('#curStatus').textContent = 'Fetching provider rate…';
  try {
    const q = new URLSearchParams({ amount: String(amount), from_currency: $('#curFrom').value, to_currency: $('#curTo').value });
    const d = await api('/api/currency/convert?' + q);
    out.innerHTML = `<span class="label">CONVERTED AMOUNT</span><h2>${fmt(d.converted_amount)} ${esc(d.to)}</h2><p class="sub">1 ${esc(d.from)} = ${fmt(d.exchange_rate, 6)} ${esc(d.to)} · ${fmt(d.amount)} ${esc(d.from)}</p>`;
    $('#curStatus').textContent = d.last_updated
      ? `Rate source: ${d.last_updated}`
      : 'Rate retrieved successfully';
  } catch (e) {
    out.className = 'card result error';
    out.innerHTML = `<span class="label">CONVERSION UNAVAILABLE</span><h2>Try again</h2><p class="sub">${esc(e.message)}</p>`;
    $('#curStatus').textContent = 'Provider unavailable';
    toast(e.message);
  }
});

/* ---------- time zones ---------- */
const zones = [['Asia/Kolkata', 'India — Kolkata'], ['UTC', 'UTC'], ['America/New_York', 'USA — New York'], ['America/Los_Angeles', 'USA — Los Angeles'], ['Europe/London', 'UK — London'], ['Europe/Paris', 'France — Paris'], ['Asia/Dubai', 'UAE — Dubai'], ['Asia/Singapore', 'Singapore'], ['Asia/Tokyo', 'Japan — Tokyo'], ['Australia/Sydney', 'Australia — Sydney'], ['Pacific/Auckland', 'New Zealand — Auckland']];
const zoneOpts = zones.map(([z, l]) => `<option value="${z}">${l}</option>`).join('');
$('#zoneFrom').innerHTML = zoneOpts;
$('#zoneTo').innerHTML = zoneOpts;
$('#zoneFrom').value = 'Asia/Kolkata';
$('#zoneTo').value = 'Europe/London';
const browserZone = Intl.DateTimeFormat().resolvedOptions().timeZone;
if (browserZone && browserZone !== 'UTC') {
  if (![...$('#zoneFrom').options].some((option) => option.value === browserZone)) {
    const browserOption = new Option(`My timezone — ${browserZone}`, browserZone);
    $('#zoneFrom').add(browserOption);
  }
  $('#zoneFrom').value = browserZone;
}
const pad = (n) => String(n).padStart(2, '0');
const nowLocal = () => { const d = new Date(); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`; };
$('#zoneDT').value = nowLocal();
$('#zoneSwap').addEventListener('click', () => { const f = $('#zoneFrom'), t = $('#zoneTo'); [f.value, t.value] = [t.value, f.value]; });

$('#zoneForm').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  if (!$('#zoneDT').value || !$('#zoneFrom').value || !$('#zoneTo').value) {
    toast('Choose a date, source time zone and destination time zone.');
    return;
  }
  const out = $('#zoneResult');
  out.className = 'card result';
  out.innerHTML = '<span class="label">CONVERTED LOCAL TIME</span><h2>Converting…</h2>';
  try {
    const q = new URLSearchParams({ local_datetime: $('#zoneDT').value, from_timezone: $('#zoneFrom').value, to_timezone: $('#zoneTo').value });
    const d = await api('/api/timezone/convert?' + q);
    out.innerHTML = `<span class="label">${esc(d.to_timezone)}</span><h2>${esc(d.converted_display)}</h2><p class="sub">Source: ${esc(d.source_datetime.replace('T', ' '))} (${esc(d.from_timezone)}) · destination UTC offset ${esc(d.target_utc_offset)}</p>${d.ambiguity_note ? `<p class="sub">${esc(d.ambiguity_note)}</p>` : ''}`;
  } catch (e) {
    out.className = 'card result error';
    out.innerHTML = `<span class="label">TIME-ZONE ERROR</span><h2>Unable to convert</h2><p class="sub">${esc(e.message)}</p>`;
  }
});

/* ---------- boot ---------- */
const startTab = location.hash.slice(1);
if (['calc', 'finance', 'currency', 'zones'].includes(startTab)) showTab(startTab);
checkBackend();
