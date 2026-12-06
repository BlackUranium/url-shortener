# URL Shortener API

API sederhana untuk memendekkan URL, menghitung klik, dan mengatur masa berlaku link.
Dibuat pakai FastAPI, SQLAlchemy, dan SQLite.

![CI](https://github.com/BlackUranium/url-shortener/actions/workflows/ci.yml/badge.svg)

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
# bikin link
curl -X POST localhost:8000/api/links \
  -H "content-type: application/json" \
  -d '{"url":"https://github.com","slug":"gh","expires_in_days":30}'

# redirect
curl -i localhost:8000/gh

# statistik satu link
curl localhost:8000/api/links/gh

# list
curl "localhost:8000/api/links?limit=10"

# QR code (PNG)
curl -o qr.png localhost:8000/api/links/gh/qr

# hapus
curl -X DELETE localhost:8000/api/links/gh
```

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
  utils.py         # helper
  routers/
    links.py       # CRUD /api/links + QR
    dashboard.py   # halaman HTML /dashboard
    redirect.py    # GET /{slug}
    meta.py        # / dan /ping
templates/
  dashboard.html   # template Jinja2
tests/
```
