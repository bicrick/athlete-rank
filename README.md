# The Most Dominant Athletes of All Time, by the Numbers

Interactive static site for a finished quantitative analysis of career dominance integrals and single-season peaks across baseball, basketball, hockey, tennis, soccer, track, cricket, golf, and the NFL.

## Stack

- Vite + React + TypeScript
- Precomputed JSON under `public/data/` (no server)
- Vercel-ready (`vercel.json`)

## Local development

```bash
# Optional: rebuild JSON from /tmp analysis dumps (or keep committed public/data)
python3 scripts/prepare-data.py

npm install
npm run dev
```

## Production build

```bash
npm run build
npm run preview
```

## Deploy on Vercel

1. Import this repository in the Vercel dashboard (Framework Preset: Vite).
2. Build command: `npm run build`
3. Output directory: `dist`
4. Deploy. No environment variables required (leave `VITE_BASE` unset so assets use `/`).

Or with the CLI:

```bash
npx vercel --yes
```

## Deploy on GitHub Pages

This repo includes `.github/workflows/pages.yml`. For a public `bicrick/athlete-rank` repo:

1. Push `main` to GitHub.
2. Settings → Pages → Source: **GitHub Actions**.
3. The workflow builds with `VITE_BASE=/athlete-rank/` and publishes to  
   `https://bicrick.github.io/athlete-rank/`.

## Data

Built from the v3 `results/site/*` exports (`scripts/prepare-data.py`). Source README and site JSON live under `raw-source/`. Season CSVs are large; the site ships trimmed stream/athlete JSON only.

- **Headline**: per-sport normalized dominance integral (`total_norm`).
- **Raw / robust**: available via ranking toggles.
- **Coverage**: `coverage.json` table + explicit gap list.

## Design

Follows Anthropic’s frontend-design skill (committed at `.cursor/skills/frontend-design/SKILL.md`): athletic-field chalk-and-turf visual language, Archivo Narrow + Newsreader, interactive rankings / number lines / race chart rather than a generic dashboard.
