// Cloudflare Worker: serves the static site (via the ASSETS binding) and handles the contact form.
// Only /api/* reaches this code (see "run_worker_first" in wrangler.jsonc); all other URLs come straight from /public.
// Required configuration (see README.md):
//   Secrets: RESEND_API_KEY, TURNSTILE_SECRET_KEY
//   Vars:    CONTACT_TO (where messages go), CONTACT_FROM (verified sender, e.g. "Website <noreply@yourdomain.com>")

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

  if (!env.RESEND_API_KEY || !env.TURNSTILE_SECRET_KEY || !env.CONTACT_TO || !env.CONTACT_FROM) {
    return fail('The contact form is not configured yet. Please call (706) 866-4000.', 500);
  }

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
  const textOk = data.get('text_consent') ? 'Yes' : 'No';

  if (!name || !email || !phone || !message) return fail('Please fill in your name, email, phone, and message.');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail('Please enter a valid email address.');
  for (const [k, v] of Object.entries({ name, email, phone, interest, message })) {
    if (v.length > MAX[k]) return fail('One of the fields is too long.');
  }
  const topic = INTERESTS.includes(interest) ? interest : 'General question';

  const token = (data.get('cf-turnstile-response') || '').toString();
  if (!token) return fail('Please complete the spam check and try again.');
  const verify = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
    method: 'POST',
    body: new URLSearchParams({
      secret: env.TURNSTILE_SECRET_KEY,
      response: token,
      remoteip: request.headers.get('CF-Connecting-IP') || '',
    }),
  }).then((r) => r.json()).catch(() => ({ success: false }));
  if (!verify.success) return fail('The spam check failed. Please try again.');

  const html =
    '<h2>New website inquiry</h2>' +
    `<p><strong>Name:</strong> ${esc(name)}<br>` +
    `<strong>Email:</strong> ${esc(email)}<br>` +
    `<strong>Phone:</strong> ${esc(phone)}<br>` +
    `<strong>OK to text:</strong> ${textOk}<br>` +
    `<strong>Interested in:</strong> ${esc(topic)}</p>` +
    `<p>${esc(message).replace(/\n/g, '<br>')}</p>`;

  const send = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.CONTACT_FROM,
      to: [env.CONTACT_TO],
      reply_to: email,
      subject: `Website inquiry: ${topic} (${name.replace(/[\r\n]+/g, ' ').slice(0, 60)})`,
      html,
    }),
  });

  if (!send.ok) return fail('We could not send your message. Please call (706) 866-4000.', 502);
  return wantsJson ? json({ ok: true }) : redirectSent(request);
}

function redirectSent(request) {
  return Response.redirect(new URL('/contact/?sent=1', request.url).toString(), 303);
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
