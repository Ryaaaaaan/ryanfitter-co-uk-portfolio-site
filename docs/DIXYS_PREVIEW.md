# Dixy’s Colne design preview

Standalone HTML/CSS/JavaScript in `public/review/dixiescolne/`. The existing React portfolio, private dashboard and backend are separate.

## Local preview

Run `npm run dev` from the repository root, then open the server’s printed URL with **`/review/dixiescolne/index.html`** appended. Include `index.html`: Vite’s directory-only URL can fall back to the portfolio. Add `#/about`, `#/contact` or `#/menu` to go directly to those views.

For the built preview, run `npm run build`, then `npm run preview` and use the same explicit path. Neither command deploys anything.

## Content and assets

- `assets/js/menu-data.js`: 106 entries transcribed from the supplied menu screenshot, 13 categories, 10 popular items and four featured picks. Prices are integer pence and displayed as **Sample price**. They are a reference snapshot, not a current price list or offer. All descriptions are labelled placeholders.
- `assets/js/homepage-data.js`: the three banner content slots. This is local configuration, not an owner-facing editor.
- `assets/js/site.js`: shared cards, page layouts, client-side routing, category/search filtering and grid/list state.
- `assets/css/site.css`: isolated brand styling and desktop/tablet/mobile layouts.
- `assets/official-logo.png`: original supplied logo, unchanged.
- `assets/images/`: the same four illustrative food photos are shared throughout. They do not establish ingredients or show every individual product; cards label this explicitly. `pizza-feature.jpg` is the existing pizza asset under its current filename.

The four homepage cards reference entries in the menu data so names, imagery and sample prices stay consistent. The wrap photo illustrates the supplied Rolo Wrap entry, rather than asserting a separate shawarma product not listed in the screenshot.

The address (33 Market Street, Colne, BB8 0LL) comes from the supplied reference. Telephone and hours remain unconfirmed. About uses Lorem Ipsum intentionally. Confirm menu transcription, prices, sizes, ingredients, allergens, offers, business details and product-specific photography before any production use.

## Behaviour and boundaries

This is a browsing prototype. There is no cart, checkout, payment, account, database or ordering script. The visual contact form validates locally and displays a no-send message; it makes no submission and stores nothing. Category, search and display choices live only in page memory and reset on refresh. The preview remains `noindex,nofollow`.

## Checks

- `npm run build`
- `node --check public/review/dixiescolne/assets/js/site.js`
- `node --check public/review/dixiescolne/assets/js/menu-data.js`
- `node --check public/review/dixiescolne/assets/js/homepage-data.js`
- `git diff --check`

`scripts/dixys-preview-smoke.mjs` uses Node’s built-in WebSocket client with a **dedicated** headless Chrome debugging instance. It exercises all four routes at 1440, 768, 390 and 320px; checks images and overflow; and tests categories, search, reset, grid/list, demo form and mobile navigation. It needs Node 22+, the local Vite server and Chrome; no dependency installation is required.

Example browser command on Linux:

```bash
google-chrome-stable --headless --disable-gpu --remote-debugging-port=9229 --user-data-dir=/tmp/dixys-preview-browser about:blank
```

Then, in another terminal:

```bash
node scripts/dixys-preview-smoke.mjs
```

Set `DIXYS_PREVIEW_URL` if Vite selected another port, `DIXYS_CDP_URL` if Chrome uses another debug port, and optionally `DIXYS_SCREENSHOT_DIR` for screenshots. Stop your test browser and server when finished. Passing smoke checks does not replace owner review or manual screen-reader testing.

No publishing or deployment is part of these commands.
