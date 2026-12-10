// Cloudflare Worker: serves the static site (via the ASSETS binding) and handles the contact form.
// Only /api/* reaches this code (see "run_worker_first" in wrangler.jsonc); all other URLs come straight from /public.
// Required configuration (see README.md):
//   Vars:    ROCKY_FORM_ID (the Rocky form that stores and emails each message)

const MAX = { name: 120, email: 200, phone: 40, interest: 80, message: 5000 };
const INTERESTS = ['Selling gold', 'Selling silver', 'Selling platinum', 'Selling diamonds', 'Rare coins', 'Buying bullion', 'Currency', 'Something else'];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/contact') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed.' }, 405, { Allow: 'POST' });
      return handleContact(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};

async function handleContact(request, env) {
  const wantsJson = (request.headers.get('Accept') || '').includes('application/json');
  const fail = (msg, status = 400) =>
    wantsJson ? json({ error: msg }, status) : new Response(msg, { status, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });

  let data;
  try { data = await request.formData(); } catch { return fail('Invalid form submission.'); }

  // Honeypot: real visitors never fill this field.
  if ((data.get('company') || '').toString().trim() !== '') return wantsJson ? json({ ok: true }) : redirectSent(request);

  const clean = (key) => (data.get(key) || '').toString().replace(/\r/g, '').trim();
  const name = clean('name');
  const email = clean('email');
  const phone = clean('phone');
  const interest = clean('interest');
  const message = clean('message');

  if (!name || !email || !phone || !message) return fail('Please fill in your name, email, phone, and message.');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail('Please enter a valid email address.');
  for (const [k, v] of Object.entries({ name, email, phone, interest, message })) {
    if (v.length > MAX[k]) return fail('One of the fields is too long.');
  }
  const topic = INTERESTS.includes(interest) ? interest : 'Something else';

  // Submissions are saved in Rocky (RSM's CRM) and emailed to the business from there.
  const res = await fetch(`https://rocky.joinrsm.com/api/public/form/${env.ROCKY_FORM_ID}/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name, email, phone, interest: topic, message,
      text_consent: data.get('text_consent') ? 'yes' : '',
      _page: request.headers.get('Referer') || 'https://www.empiregoldandsilver.com/contact/',
    }),
  }).catch(() => null);

  if (!res || !res.ok) return fail('We could not send your message. Please call (706) 866-4000.', 502);
  return wantsJson ? json({ ok: true }) : redirectSent(request);
}

function redirectSent(request) {
  return Response.redirect(new URL('/thanks/', request.url).toString(), 303);
}

function json(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra },
  });
}

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
