# website

Static site built with Vite from index.html, 404.html and src/. build/project_data.py writes public/data.json from results/extension-summary.json; build/check_projection.py compares it back; tools/check_export.py checks an exported receiver comparison against the data.

```
npm ci
npm run build
npm run check
npm run preview
```

SITE_BASE sets the base path (default ./). The preview binds 127.0.0.1.
