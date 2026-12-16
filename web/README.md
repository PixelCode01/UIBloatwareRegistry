# Web explorer

The searchable package list at https://pixelcode01.github.io/UIBloatwareRegistry/. React 18 and Vite.

It reads `public/data.json`, which is built from `packages_registry.json`:

```bash
python ../scripts/generate_data_bundle.py --out ../build/data.json --public public/data.json
npm install
npm run dev                                   # http://localhost:5173
npm run build                                 # static site in dist/
```

The "Deploy Explorer" workflow does the same on every push to `main` and publishes `dist/` to GitHub Pages.
