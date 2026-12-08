# website

Static site for the GRN study: the question and result, the paper section, the baseline check, the extension and one case viewer over the 50 evaluation images.

- `npm ci`, then `npm run build` (projects the validated run rows with build/project_data.py, then builds with Vite into dist/).
- `npm run check`: build/check_projection.py confirms the site data equals the validated rows.
- `npm run preview`: serves dist/ on 127.0.0.1.
- tools/check_export.py: checks a file exported from the viewer.
- `SITE_BASE` sets the base path at build time (default `./`).

Image files are not bundled; the viewer shows measured values only.
