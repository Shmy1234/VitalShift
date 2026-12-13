# VitalShift progress

## Current state, 13 December 2026

- Built the Next.js 16 research site in `site/` on branch `redesign/site` with Postgres + Drizzle, Better Auth (email/password and read-only guest demo), per-user library with folders/search/starring, and cited AI explanations for synthetic matrix cells.
- Precomputed three synthetic studies (`400`, `800`, `1200` patients per training site) from the Python engine and wired Study matrix, Explore trajectories, Intervals, and Methods to shared URL state.
- Local gate is green: lint, typecheck, unit tests (8/8), Playwright E2E + axe (3/3 across public and app routes, light/dark, desktop/phone), Lighthouse home (100 performance, 100 accessibility), and legacy `./verify --fast`.
- Screenshots for both themes on desktop and phone are saved in `site/docs/screenshots/`.
- Older session notes were removed to keep this file short. Read them with `git log -p -- PROGRESS.md`.

## Next

- Owner review of the draft PR (`redesign/site`), `protected-change` label for `.github/workflows/site.yml`, and Neon/OpenAI secrets at deploy time.
