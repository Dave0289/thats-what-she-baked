# That's What She Baked.

*Innocent until proven delicious.* Website for a home bakery selling hand-dipped treats at farmers markets around Punta Gorda, FL.

Live at https://thatswhatshebaked.shop

- `index.html` – the public page (menu, coming-soon notice, market schedule)
- `admin/` – the market schedule editor, used from a phone (password protected)
- `images/` – product photos and logo

The market schedule is stored by a small Cloudflare Worker at `api.thatswhatshebaked.shop`, so updating it never needs a code change.
