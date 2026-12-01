# Website: green tally

Static site for this study. It shows the paper's claim about word edits, the small GPT-2 reproduction and extension, and an application that opens one of the 30 evaluation texts, compares two conditions and exports the comparison.

- `npm ci` installs Vite and TypeScript from package-lock.json.
- `npm run build` runs build/project_data.py (writes public/data.json from validated results only; it stops if a validation did not pass, an input hash changed or the clean rerun did not match) and then writes dist/ with index.html, 404.html and data.json.
- `npm run check` runs build/check_projection.py, which compares every field of dist/data.json back to claims.json and results/.
- `python3 tools/check_export.py <export.json>` checks an exported comparison against dist/data.json (hash, claim ids, values and changes).
- Base path: set `SITE_BASE` before building (vite.config.ts); it defaults to relative paths.

Design decisions are in UI-SPEC.md, the design review in UNSLOP_REVIEW.md, and the declared colour pairs in palette.json.
