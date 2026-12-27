# Shaheen Academy — Learn Without Limits

Free, mobile-first, installable PWA e-learning platform: Punjab Board school curriculum (Classes 1–12), MDCAT / ECAT / CSS test prep, and practical skills courses (web development, Python, freelancing, digital marketing).

- **Live site:** https://drsahmad.github.io/shaheen-academy/
- **Stack:** static HTML/CSS/JS — no backend, no build step. Works offline after first visit via service worker.
- **Progress:** XP, levels, daily streaks, per-course progress and printable completion certificates, all stored on-device (`localStorage`).

## Project layout

| Path | Purpose |
|---|---|
| `index.html` | App shell, loads data files then the engine |
| `styles.css` | Mobile-first emerald + gold theme |
| `app.js` | Hash router, quiz engine, XP/streaks, certificates, search |
| `data/school.js` | Class 9 (Punjab Board) |
| `data/school10.js` | Class 10 (Punjab Board) |
| `data/school-other.js` | Classes 1–8 & 11–12 structures + seeded lessons |
| `data/testprep.js` | MDCAT, ECAT, CSS |
| `data/skills.js` | Web dev, Python, freelancing, digital marketing |
| `manifest.json`, `sw.js`, `icons/` | PWA installability + offline |

## Content counts

- **82 courses · 628 chapters** (158 with full lessons, 470 honestly labelled "coming soon")
- **527 lessons · 2,098 MCQ questions** with explanations

## Honesty rules (do not break)

- Certificates are **internal completion awards only** — the site never claims board, university, HEC, or government accreditation (disclaimer printed on every certificate).
- `comingSoon: true` chapters must stay empty — never fake lessons.
- No personal email/phone numbers on public pages.

## Architecture

```mermaid
flowchart TD
  I[index.html app shell] --> D[data/*.js course data]
  I --> F[js/features.js dynamic home/search]
  I --> E[js/engine.js router, lessons, quiz, XP]
  I --> P[js/pages.js blog/static pages]
  I --> M[js/mock-test.js timed tests]
  I --> S[styles.css entry] --> C[css/part-*.css in cascade order]
  SW[sw.js versioned cache] -.precaches.-> I
  SW -.-> F & E & P & M & C
  T[tools/maintain.py via Actions] -.split/check.-> F & C
```

Load order matters: data files first, then `js/features.js`, `js/engine.js`,
`js/pages.js`, `js/mock-test.js` (the former `app.js`, split at its banner
comments; each part is a self-contained IIFE). `styles.css` only `@import`s
`css/part-*.css` in the original order, so the cascade is unchanged.
The large `data/*.js` files stay split by board/track on purpose: each is one
course catalogue, and splitting a single array further would add load-order
risk for no user benefit.

## Maintenance

Actions → **Maintain site** → choose `split-app`, `split-css` or `check`.
Every task runs the checks (JS syntax via `node --check`, local references,
versioned service-worker cache) before committing, so a broken change is
never pushed. Bump `CACHE_VERSION` in `tools/maintain.py` and `sw.js`
together on each release; old caches are deleted on activation.
Rollback: revert the maintenance commit (`git revert <sha>`) and push —
GitHub Pages redeploys the previous version.
