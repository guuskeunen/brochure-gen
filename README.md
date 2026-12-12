# PropDeck · Brochure Generator

Turn a property listing link into a polished, print-ready A4 brochure in seconds.
Paste a link (or load the demo listing), add the agent's photo and contact details,
pick a brand colour and typography, and download the PDF. The preview updates live.

<p align="center">
  <img src="docs/ui.png" alt="PropDeck brochure studio" width="100%">
</p>

<p align="center">
  <img src="docs/brochure-cover.png" alt="Brochure cover" width="32%">
  <img src="docs/brochure-details.png" alt="Brochure details page" width="32%">
  <img src="docs/brochure-plan.png" alt="Brochure payment plan page" width="32%">
</p>

Example output: [docs/demo-brochure.pdf](docs/demo-brochure.pdf). The demo listing
is fictional; its photos come from [Unsplash](https://unsplash.com/license), so it is safe to
use in demos and videos.

## Features

- **Import from a link**: Bayut (via a RapidAPI Bayut API), Reelly off-plan projects, or any
  listing page that publishes schema.org / OpenGraph data. Or start blank and fill it in.
- **Everything editable**: headline, tagline, price, specs, description, amenities.
- **Smart photo selection**: the most striking photo becomes the cover (scored with OpenCV);
  pick your own cover, exclude photos or upload new ones.
- **Agent branding**: headshot, name, phone (WhatsApp link added automatically), email,
  agency name, logo and website, remembered in the browser.
- **Design controls**: 8 curated brand colours or any hex, 6 typography pairings,
  custom call to action, and toggles for the map, payment plan, floor plan and credit line.
- **Location map** styled in the brand colour (OpenStreetMap; Google Static Maps if a key is set).
- **AI copywriting** (optional, OpenAI): headline, tagline and a two-sentence description.
  Without a key, a rule-based clean-up strips listing fluff like "High ROI".
- **Print-ready PDF** rendered with Playwright/Chromium. The preview and the PDF share the same HTML.

## The brochure

Three A4 pages; sections hide themselves when the listing has no data for them.

1. **Cover**: hero photo with agency logo and property type, price tag, tagline, headline,
   key facts (bedrooms, bathrooms, size, handover) and the agent card.
2. **Details**: description, three-photo gallery, top 8 amenities with icons, map with the
   nearest landmarks, and a call-to-action band with WhatsApp and phone buttons.
3. **Plans** (only with a payment plan or floor plan): payment timeline, floor plan, two more
   photos and the call-to-action band.

## Recording a demo

1. Run `./scripts/dev.sh` and open http://localhost:5173.
2. Click **Try the demo listing**, or **Start blank** and upload your own photos.
3. Fill in the agent (or accept the listing's agent), switch colours and typography; the
   preview updates as you go. Use the expand button above the preview to zoom to full width.
4. Click **Download PDF**.

## Quick start

Requirements: Python 3.11–3.13 with [uv](https://docs.astral.sh/uv/) (or Poetry), Node 20+.

```sh
uv sync                              # Python deps
uv run playwright install chromium   # PDF renderer
cp .env.example .env                 # optional: add API keys
./scripts/dev.sh                     # API on :8000, UI on http://localhost:5173
```

Click **Try the demo listing** to see it work without any API keys.

To serve everything from one process, run `npm run build` in `frontend/`; the API then serves
the built UI at http://localhost:8000.

## Configuration

All keys are optional (see [.env.example](.env.example)):

| Variable | Enables |
| --- | --- |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | AI copywriting |
| `BAYUT_API_KEY`, `BAYUT_API_HOST`, `BAYUT_DETAILS_PATH`, `BAYUT_ID_PARAM` | Bayut import via RapidAPI. The parser reads both the snake_case and the camelCase response shapes that Bayut APIs on RapidAPI return. |
| `REELLY_API_KEY` | Reelly import (`/api/v2/clients/projects/{id}`) |
| `GOOGLE_MAPS_API_KEY` | Google static maps instead of OpenStreetMap |

`GET /api/config` reports which features are switched on; the UI adapts to it.

## API

| Endpoint | |
| --- | --- |
| `GET /api/demo` | The fictional demo listing |
| `POST /api/extract` `{url}` | Listing data from a link |
| `POST /api/enhance` | Brochure copy for a listing |
| `POST /api/preview` | Brochure HTML (`{listing, contact, options}`) |
| `POST /api/pdf` | Brochure PDF (same body) |

## Project structure

```
src/
  main.py            FastAPI routes
  shared_models.py   Listing, ContactInfo, BrochureOptions, ...
  extractors/        bayut.py, reelly.py, generic.py (+ common helpers, URL routing in base.py)
  brochure.py        context building, colour palette, HTML + PDF rendering
  templates/         Jinja2 brochure: cover, details and plans pages, shared CSS
  copywriter.py      OpenAI copy with a rule-based fallback
  image_utils.py     download, cache, compress, embed as data URIs
  image_sorter.py    photo quality ranking
  map_utils.py       brand-tinted static map
  icons.py           Iconify icons (cached in src/assets/icons) and amenity matching
frontend/            Vite + React + Tailwind brochure studio
tests/               parser tests against examples/*.json, API + PDF smoke test
examples/            demo listing + sample Bayut / Reelly API payloads
docs/                screenshots, demo PDF, roadmap, archive
```

Run the tests with `uv run --group dev pytest`.

## Docs

- [docs/ROADMAP.md](docs/ROADMAP.md): what's next
- [docs/archive/](docs/archive/): the v0 prototype's design notes, todo list and brochure output

## License

MIT
