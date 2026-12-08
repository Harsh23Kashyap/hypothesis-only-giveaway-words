# website

Static site for the study (Vite and TypeScript). npm ci, then npm run build writes dist/ (index.html, 404.html, data.json); npm run check compares the projected data back to claims.json and its sources; npm run preview serves it on 127.0.0.1. SITE_BASE sets the base path (default "./").

- build/project_data.py builds public/data.json only from validation records that passed, checking their input hashes.
- build/check_projection.py compares every projected field back to its source.
- tools/check_export.py checks an exported word-card.json.
- UI-SPEC.md, palette.json and UNSLOP_REVIEW.md record the design decisions and checks.
