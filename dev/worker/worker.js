// That's What She Baked. - market schedule API
// GET  /events            -> public list of upcoming markets (JSON); ?all=1 includes recent past
// PUT  /events            -> replace the list, returns the saved list (Authorization: Bearer <ADMIN_PASSWORD>)
// PUT  /events?check=1    -> password check only, changes nothing
// Bindings: KV namespace MARKETS, secret ADMIN_PASSWORD

const KEY = "events";
const MAX_EVENTS = 200;
const KEEP_PAST_DAYS = 60;
// Guessing is limited by a Cloudflare rate-limiting rule on PUT requests to this hostname.

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, PUT, OPTIONS",
  "Access-Control-Allow-Headers": "Authorization, Content-Type",
  "Access-Control-Max-Age": "86400",
};

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...cors },
  });
}

async function safeEqual(a, b) {
  const enc = new TextEncoder();
  const [ha, hb] = await Promise.all([
    crypto.subtle.digest("SHA-256", enc.encode(a)),
    crypto.subtle.digest("SHA-256", enc.encode(b)),
  ]);
  const x = new Uint8Array(ha), y = new Uint8Array(hb);
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}

const str = (v, max) => (typeof v === "string" ? v.trim().slice(0, max) : "");
const TIME = /^([01]\d|2[0-3]):[0-5]\d$/;
function realDate(s) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const d = new Date(s + "T00:00:00Z");
  return !isNaN(d) && d.toISOString().slice(0, 10) === s;
}
const dayStr = (msAgo) => new Date(Date.now() - msAgo).toISOString().slice(0, 10);

function clean(list) {
  if (!Array.isArray(list)) throw new Error("Expected a list of markets");
  const oldest = dayStr(KEEP_PAST_DAYS * 86400000);
  const out = list
    .map((e) => ({
      date: str(e && e.date, 10),
      start: str(e && e.start, 5),
      end: str(e && e.end, 5),
      name: str(e && e.name, 120),
      address: str(e && e.address, 200),
      note: str(e && e.note, 200),
    }))
    .map((e) => ({ ...e, start: TIME.test(e.start) ? e.start : "", end: TIME.test(e.end) ? e.end : "" }))
    .filter((e) => realDate(e.date) && e.name && e.date >= oldest)
    .sort((a, b) => (a.date + a.start).localeCompare(b.date + b.start));
  if (out.length > MAX_EVENTS) throw new Error("Too many markets");
  return out;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (url.pathname !== "/events") return json({ error: "Not found" }, 404);

    if (request.method === "GET") {
      const all = (await env.MARKETS.get(KEY, "json")) || [];
      if (url.searchParams.get("all") === "1") return json(all);
      // hide markets that ended more than a day ago
      const cutoff = dayStr(36 * 3600 * 1000);
      return json(all.filter((e) => e.date >= cutoff));
    }

    if (request.method === "PUT") {
      const auth = request.headers.get("Authorization") || "";
      const given = auth.startsWith("Bearer ") ? auth.slice(7).trim() : "";
      const secret = (env.ADMIN_PASSWORD || "").trim();
      if (!secret || !given || !(await safeEqual(given, secret))) {
        await new Promise((r) => setTimeout(r, 800));
        return json({ error: "Wrong password" }, 401);
      }
      if (url.searchParams.get("check") === "1") return json({ ok: true });

      let body;
      try { body = await request.json(); } catch { return json({ error: "Bad data" }, 400); }
      let list;
      try { list = clean(body); } catch (e) { return json({ error: e.message }, 400); }
      await env.MARKETS.put(KEY, JSON.stringify(list));
      return json({ ok: true, events: list });
    }

    return json({ error: "Method not allowed" }, 405);
  },
};
