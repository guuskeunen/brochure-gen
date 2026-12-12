# Roadmap

Open items, carried over from the v0 todo list ([archive](archive/todo-v0.md)) and updated
for the current app.

## Next
- Verify Bayut and Reelly imports against the live APIs (parsers are tested against
  `examples/*.json` only)
- Multiple brochure templates (template picker in the Design panel)
- WhatsApp QR code on the brochure
- Share via WhatsApp / email straight from the studio
- Input sanitisation and size limits on uploads

## Product
- User accounts, saved brochures dashboard, usage limits / paywall
- Multi-language brochures
- Import branding (fonts, colours) from an existing PDF
- Import listing details from an existing brochure PDF
- Visual (WYSIWYG) editing on the preview

## Quality
- Embed fonts locally instead of loading Google Fonts at render time
- Interior photo classification (e.g. CLIP) to label and order rooms
- Aesthetic photo ranking (e.g. NIMA) on top of the current OpenCV scoring
- Travel time instead of distance on the location block
- PDF compression for very photo-heavy brochures

## Deployment
- Docker image (Python, Node build, Playwright Chromium)
- Restrict API keys (Google, OpenAI) and tile usage for production
