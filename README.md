# That's What She Baked.

*Innocent until proven delicious.* Website for a home bakery selling hand-dipped treats at farmers markets around Punta Gorda, FL.

Live at https://thatswhatshebaked.shop

- `index.html`: the public page (menu, coming-soon notice, market schedule). Built from `dev/design/Main.dc.html`, so don't edit it by hand.
- `admin/`: the market schedule editor, used from a phone (password protected).
- `images/`: product photos, logo and favicon.
- `dev/`: everything for development: the schedule API (Cloudflare Worker), the design source, the build script and tests. Start with `dev/README.md`.

The market schedule is stored by a small Cloudflare Worker at `api.thatswhatshebaked.shop`, so updating it never needs a code change.
