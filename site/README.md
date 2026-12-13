# VitalShift site

Researchers can try the guest demo, open a precomputed synthetic study, choose a train/test cell and inspect its uncertainty. The dashboard returns them to saved studies. A guest can create an account to keep copies of the three studies under Getting started.

Use Node 22.13+ and local Postgres. Copy .env.example to .env and set DATABASE_URL for vitalshift_dev and a random BETTER_AUTH_SECRET of at least 32 characters. Use BETTER_AUTH_URL=http://localhost:3287 for the local checks. Run npm ci, npm run migrate, npm run seed, npm run build and npm start -- -p 3287. For development use npm run dev -- -p 3287 instead.

From the repository root with Python requirements installed, run PYTHONPATH=src python site/scripts/grid.py in Bash, then npm --prefix site run seed. The grid runs the engine at three training sizes. Replay masks use the exported rounded latent values and a shared seeded draw per patient. Results are synthetic and precomputed.

Run npm run lint, npm run typecheck and npm test. With the production build and a fresh test database, npm run e2e starts its own server. It uses installed Chrome locally and Playwright Chromium in CI. Run node scripts/lighthouse.mjs against a running production server on port 3287.

Use a dedicated Neon branch per preview. The main workflow publishes only when the database and auth secrets exist. Set CRON_SECRET for nightly guest resets. Set workspace.admin in Postgres to grant reset and usage visibility in Settings. Only enable OAuth and Turnstile after configuring matching callback URLs and domains. OPENAI_MODEL overrides the server default. The demo falls back to cited synthetic summaries without an OpenAI key. No clinical use.
