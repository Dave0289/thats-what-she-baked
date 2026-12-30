# Developer guide: thatswhatshebaked.shop

Everything needed to change, rebuild and redeploy the website and its market schedule. **No passwords or keys are stored in this repo**; they live only in Cloudflare (see "Secrets").

## How the pieces fit

| Piece | Where it runs | Source in this repo |
|---|---|---|
| Public website | GitHub Pages, repo root, branch `main`, custom domain in `CNAME` | `index.html` (built), `images/` |
| Market schedule editor (owner's phone) | GitHub Pages at `/admin/` (not linked from the site, `noindex`) | `admin/index.html` (hand-written, edit directly) |
| Schedule API | Cloudflare Worker `twsb-markets` at `https://api.thatswhatshebaked.shop` | `dev/worker/worker.js` |
| Schedule storage | Cloudflare KV namespace `twsb-markets`, bound as `MARKETS` | n/a |
| Design source of the public page | Claude design canvas "What she baked — website" (https://claude.ai/artifact/HYG6FPKpKsVrUaZvuPcbrf) | `dev/design/Main.dc.html` (copy) |

Flow: the public page and the admin page are static. Both call `api.thatswhatshebaked.shop/events`. GET is public (upcoming markets only; `?all=1` includes the last 60 days). PUT replaces the whole list and needs `Authorization: Bearer <ADMIN_PASSWORD>`; `PUT /events?check=1` only checks the password. The admin page always re-reads the list right before saving and matches edits and deletes by content, so two phones don't overwrite each other.

## Change the public page

1. Edit `dev/design/Main.dc.html` (copy text, prices, sections; menu data is in `renderVals()` at the bottom). Or edit in the Claude design canvas and copy the file back here.
2. Rebuild: `python dev/tools/build_site.py` (writes `index.html`; images map from the canvas's `/_blob/<id>` names to `images/` inside the script).
3. Test: `python dev/tests/test_site.py` (needs `pip install playwright` and `playwright install chromium`).
4. Commit and push `main`. GitHub Pages publishes in about a minute.

`index.html` is generated, so edit the design source, not `index.html`, or the next build will undo the change.

## Change the schedule API (Worker)

1. Edit `dev/worker/worker.js`; check it with `node dev/tests/test_worker.mjs`.
2. Deploy: Cloudflare dashboard → Workers & Pages → `twsb-markets` → Edit code → replace all → Deploy. (Pasting works; typing into the web editor tends to crash it.) Bindings and secrets survive a code deploy.
3. Check: `https://api.thatswhatshebaked.shop/events` returns a JSON list.

## Secrets (names only)

- `ADMIN_PASSWORD`: Worker secret (Settings → Variables and secrets). The owner's schedule password. Changing it signs the owner out on her phone.
- Planned: a Clover Hosted Checkout private key, also as a Worker secret, never in this repo.

## Cloudflare setup (account dlewis0289@outlook.com)

- Domain `thatswhatshebaked.shop` registered at Cloudflare Registrar (auto-renew on).
- DNS, all "DNS only": `A @` → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153; `CNAME www` → `dave0289.github.io`. `api` is a Worker custom domain (Cloudflare creates it).
- Security rule (rate limiting): "Limit schedule password attempts", `http.host eq "api.thatswhatshebaked.shop" and http.request.method eq "PUT"`, 4 requests per 10 seconds per IP, block 10 seconds.

## GitHub Pages settings

Settings → Pages: deploy from branch `main`, folder `/ (root)`; custom domain `thatswhatshebaked.shop`; Enforce HTTPS on. Keep `CNAME` and `.nojekyll` in the root. **If the repo moves to another account**, redo these settings there, update the `www` CNAME record in Cloudflare to `<new-owner>.github.io`, and remove the custom domain from the old repo first.

## Reviews

- Dec 3, 2026: independent review by Claude Fable, verdict "Healthy with fixes". All Must-fix and Should-fix items were fixed and re-verified (placeholders removed, swapped links, admin login and save robustness, stale-list overwrites, remember-me, pruning, card edge cases, tap targets, brute-force limit moved to a Cloudflare rate-limit rule). Open: product images are low resolution (cut from 1024 px graphics).

## Planned next: online orders with shipping (not started)

Clover Hosted Checkout. The site builds a cart; a new Worker route creates a Clover checkout session (private key as a Worker secret) and returns its URL; Clover's page takes card and shipping address; the customer returns to a thank-you page; a Clover webhook records the paid order for a private orders page. Hosted Checkout does not use Clover inventory or Clover's default tax settings, so prices and any sales tax are set by the site. Open decisions are listed in the owner's handoff file.

## 2026-12-30 menu update

- Removed cake pops, cakecicles, white and raspberry truffles, and the Custom Creations section.
- Added a "Baked Fresh" section (`baked` list in `Main.dc.html`): Chocolate Chunk Cookies ($3.00 each) and Mini Cakes (price "Ask us at the market").
- Truffles are now Dark and Dark with Caramel (both use `t_dark.png` until a real photo arrives).
- Market section has a "Look for the pink tent" block: `images/tent.jpg` (owner's booth rendering) and an inline SVG map of Herald Court drawn by `dev/tools/make_map.py` (paste its output over the `<svg>` in `Main.dc.html`).
- `images/cookie.jpg` and `images/minicake.jpg` are drawn stand-ins from `dev/tools/draw_placeholder_items.py`; replace with real photos.
- Email in the footer: thatswhatshebaked.shop@gmail.com.
- Old images (`pop.png`, `cakecicle.png`, `custom.png`, `t_white.png`, `t_rasp.png`) are no longer used but kept in case items come back.

## 2026-12-30 (afternoon) update

- Baked Fresh now has four cards in a 2 x 2 grid (one column on phones): cookies, mini cakes, Rosemary Parm Dinner Rolls and Cheddar Garlic Dinner Rolls ($8.00 per dozen).
- Roll pictures `images/rolls_rosemary.jpg` and `images/rolls_cheddar.jpg` are drawn stand-ins (same script); replace with real photos.
- The "Online ordering" box now includes the email link.
