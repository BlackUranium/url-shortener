# URL Shortener API

API sederhana untuk memendekkan URL, menghitung klik, dan mengatur masa berlaku link.
Dibuat pakai FastAPI, SQLAlchemy, dan SQLite.

[![CI](https://github.com/BlackUranium/url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/BlackUranium/url-shortener/actions/workflows/ci.yml)
[![Live Demo](https://img.shields.io/badge/live%20demo-online-brightgreen)](https://url-shortener-production-841c415a.up.railway.app/dashboard)

**Live demo:** <https://url-shortener-production-841c415a.up.railway.app/dashboard>
**API docs:** <https://url-shortener-production-841c415a.up.railway.app/docs>

> Free plan Railway bisa tidur saat idle — request pertama kadang butuh beberapa detik.

## Fitur

- Slug acak atau custom
- Redirect `307 Temporary Redirect` (klik tetap terhitung)
- Counter klik
- Masa berlaku link (`410 Gone` kalau expired)
- Validasi URL, slug, dan reserved slug
- List & delete link
- QR code PNG untuk setiap link
- Dashboard statistik berbasis HTML (`/dashboard`)
- Dokumentasi otomatis di `/docs`

## Cara jalanin

```bash
git clone https://github.com/BlackUranium/url-shortener.git
cd url-shortener
uv venv --python 3.12
source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
```

Buka:

- Dashboard: <http://localhost:8000/dashboard>
- Swagger UI: <http://localhost:8000/docs>

## Contoh pakai

```bash
# bikin link (butuh API key kalau SHORTENER_API_KEY diisi)
curl -X POST localhost:8000/api/links \
  -H "content-type: application/json" \
  -H "X-API-Key: $SHORTENER_API_KEY" \
  -d '{"url":"https://github.com","slug":"gh","expires_in_days":30}'

# redirect
curl -i localhost:8000/gh

# statistik satu link
curl localhost:8000/api/links/gh

# list
curl "localhost:8000/api/links?limit=10"

# QR code (PNG)
curl -o qr.png localhost:8000/api/links/gh/qr

# hapus (butuh API key)
curl -X DELETE localhost:8000/api/links/gh \
  -H "X-API-Key: $SHORTENER_API_KEY"
```

## Konfigurasi

Semua setting lewat environment variable dengan prefix `SHORTENER_`:

| Variable | Default | Keterangan |
| --- | --- | --- |
| `SHORTENER_APP_NAME` | `URL Shortener API` | Nama aplikasi |
| `SHORTENER_BASE_URL` | `http://localhost:8000` | Base URL untuk short link & QR |
| `SHORTENER_DATABASE_URL` | `sqlite:///./shortener.db` | Koneksi database |
| `SHORTENER_DEFAULT_SLUG_LENGTH` | `6` | Panjang slug acak |
| `SHORTENER_API_KEY` | kosong | Kalau diisi, `POST`/`DELETE` wajib header `X-API-Key` |
| `SHORTENER_SESSION_SECRET` | kosong | Secret cookie session dashboard; wajib di production |


## Endpoint

| Method | Path | Keterangan |
| --- | --- | --- |
| `GET` | `/` | Info aplikasi |
| `GET` | `/ping` | Health check |
| `POST` | `/api/links` | Buat short link |
| `GET` | `/api/links` | List link (pagination) |
| `GET` | `/api/links/{slug}` | Statistik satu link |
| `DELETE` | `/api/links/{slug}` | Hapus link |
| `GET` | `/api/links/{slug}/qr` | QR code PNG |
| `GET` | `/dashboard` | Dashboard statistik |
| `GET` | `/{slug}` | Redirect ke URL asli |

## Test

```bash
ruff check .
ruff format --check .
pytest
```

## Deploy (Railway)

Repo ini sudah punya `Dockerfile`, jadi Railway tinggal build otomatis.

1. Buka [railway.app](https://railway.app), login pakai GitHub.
2. **New Project → Deploy from GitHub repo** → pilih repo ini.
3. Tambah **Volume** dengan mount path `/data`.
4. Isi **Variables**:

   ```text
   SHORTENER_API_KEY=<string-random>
   SHORTENER_SESSION_SECRET=<string-random>
   SHORTENER_DATABASE_URL=sqlite:////data/shortener.db
   SHORTENER_BASE_URL=https://<domain-railway-lu>
   ```

5. **Settings → Networking → Generate Domain**, lalu sesuaikan `SHORTENER_BASE_URL` dengan domain tersebut dan redeploy.
6. Cek `https://<domain>/ping`, `/dashboard`, dan `/docs`.

Lewat CLI, langkah 3–5 kira-kira begini:

```bash
railway link
railway volume add --mount-path /data
railway variables --set "SHORTENER_API_KEY=<random>" \
  --set "SHORTENER_SESSION_SECRET=<random>" \
  --set "SHORTENER_DATABASE_URL=sqlite:////data/shortener.db"
railway domain --port 8080   # domain harus ngarah ke port tempat uvicorn dengar
railway variables --set "SHORTENER_BASE_URL=https://<domain-yang-muncul>"
railway logs -n 30
```

> Port: Railway meng-inject `PORT=8080`, dan `CMD` di `Dockerfile` memakai `${PORT:-8000}`, jadi uvicorn dengar di **8080**. Domain publik harus diarahkan ke port itu (atau dibiarkan auto-detect); kalau tidak, browser dapat **502**.

Generate secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

> Catatan: plan Free Railway bisa tidur setelah beberapa menit idle, jadi request pertama bisa agak lambat. Volume `/data` membuat data SQLite tetap ada walau container restart/redeploy.

## Struktur

```text
app/
  main.py          # entrypoint FastAPI
  config.py        # setting dari .env
  database.py      # engine + session
  models.py        # model Link
  schemas.py       # validasi request/response
  services.py      # logika bisnis
  qr.py            # generator QR PNG
  security.py      # validasi API key
  utils.py         # helper
  routers/
    links.py       # CRUD /api/links + QR
    dashboard.py   # halaman HTML /dashboard + form
    redirect.py    # GET /{slug}
    meta.py        # / dan /ping
templates/
  dashboard.html   # template Jinja2 dashboard
  login.html       # halaman login dashboard
tests/
Dockerfile         # image production
railway.toml       # konfigurasi deploy Railway
```
