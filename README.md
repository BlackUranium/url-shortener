# URL Shortener API

API sederhana untuk memendekkan URL, menghitung klik, dan mengatur masa berlaku link.  
Dibuat dari nol pakai FastAPI, SQLAlchemy, dan SQLite.

## Fitur

- Slug acak atau custom
- Redirect `307 Temporary Redirect` (klik tetap terhitung)
- Counter klik
- Masa berlaku link (`410 Gone` kalau expired)
- Validasi URL, slug, dan reserved slug
- List & delete link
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
Buka http://localhost:8000/docs
Contoh pakai
# bikin link
curl -X POST localhost:8000/api/links \
  -H "content-type: application/json" \
  -d '{"url":"https://github.com","slug":"gh","expires_in_days":30}'

# redirect
curl -i localhost:8000/gh

# statistik
curl localhost:8000/api/links/gh

# list
curl "localhost:8000/api/links?limit=10"

# hapus
curl -X DELETE localhost:8000/api/links/gh
Test
pytest
Struktur
app/
  main.py       # entrypoint FastAPI
  config.py     # setting dari .env
  database.py   # engine + session
  models.py     # model Link
  schemas.py    # validasi request/response
  services.py   # logika bisnis
  utils.py      # helper
  routers/
    links.py    # CRUD /api/links
    redirect.py # GET /{slug}
tests/
