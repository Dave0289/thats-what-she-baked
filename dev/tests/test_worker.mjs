// Unit checks for dev/worker/worker.js with an in-memory KV.  Run: node dev/tests/test_worker.mjs
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os"; import { join, dirname } from "node:path"; import { fileURLToPath } from "node:url";
const here = dirname(fileURLToPath(import.meta.url));
const tmp = join(mkdtempSync(join(tmpdir(), "twsb-")), "worker.mjs");
writeFileSync(tmp, readFileSync(join(here, "../worker/worker.js")));
const w = (await import(tmp)).default;
const kv = { m: new Map(), async get(k, t) { const v = this.m.get(k); return v == null ? null : t === "json" ? JSON.parse(v) : v; }, async put(k, v) { this.m.set(k, v); } };
const env = { MARKETS: kv, ADMIN_PASSWORD: " test-pass\n" };
const req = (q, m, b, h = {}) => new Request("https://x/events" + q, { method: m, body: b, headers: h });
const ok = (c, msg) => { if (!c) { console.error("FAIL:", msg); process.exitCode = 1; } else console.log("ok -", msg); };
ok((await w.fetch(req("?check=1", "PUT", "[]", { Authorization: "Bearer nope" }), env)).status === 401, "wrong password refused");
ok((await w.fetch(req("?check=1", "PUT", "[]", { Authorization: "Bearer test-pass" }), env)).status === 200, "password check passes (secret trimmed)");
const r = await w.fetch(req("", "PUT", JSON.stringify([{ date: "2020-01-01", name: "old" }, { date: "2030-02-30", name: "bad date" }, { date: "2030-01-02", name: "B", start: "09:00" }, { date: "2030-01-01", name: "A", start: "zz:zz" }]), { Authorization: "Bearer test-pass" }), env);
const saved = (await r.json()).events;
ok(saved.length === 2 && saved[0].name === "A" && saved[0].start === "", "old and invalid entries dropped, junk time blanked, sorted");
ok((await (await w.fetch(req("", "GET"), env)).json()).length === 2, "public GET lists upcoming markets");
ok((await w.fetch(req("", "OPTIONS"), env)).status === 204, "CORS preflight");
