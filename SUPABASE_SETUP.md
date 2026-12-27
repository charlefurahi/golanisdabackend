# Picha kwenye Supabase

1. supabase.com: fungua project. Storage > New bucket, jina `media`, washa **Public bucket**.
2. Project Settings > API Keys: nakili **Secret key** (`sb_secret_...`). Project URL: `https://xxxx.supabase.co`.
3. Render > backend service > Environment:
   - `SUPABASE_URL` = Project URL
   - `SUPABASE_SECRET_KEY` = secret key (kamwe usiiweke kwenye Vercel au GitHub)
   - `SUPABASE_BUCKET` = `media`
4. Deploy upya, kisha **pakia tena** picha za zamani (zilizokuwa kwenye disk ya Render hazihamishwi zenyewe).
