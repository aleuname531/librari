# Librari Backend

Backend API për platformën dixhitale **Librari**, ndërtuar me Django, Django REST Framework dhe JWT.

## Çfarë përmban faza e parë

- regjistrim përdoruesi;
- hyrje me JWT dhe rifreskim token-i;
- katalog librash, autorësh dhe kategorish;
- kërkim sipas titullit ose autorit;
- filtrim sipas kategorisë;
- biblioteka personale;
- progresi i leximit;
- shënime dhe faqeruajtëse;
- menaxhim i katalogut nga Django Admin.

## Nisja në Windows / VS Code

Hape terminalin brenda dosjes së projektit:

```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py manage.py makemigrations
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver 8000
```

Admin: `http://127.0.0.1:8000/admin/`

API: `http://127.0.0.1:8000/api/books/`

## Frontend-i lokal

Frontend-i shërbehet nga Django në të njëjtin port me API-n.

Frontend: `http://127.0.0.1:8000/`
Biblioteka: `http://127.0.0.1:8000/library.html`
Po lexoj: `http://127.0.0.1:8000/reading.html`
Të preferuarat: `http://127.0.0.1:8000/favorites.html`

Për të mbushur katalogun me të dhëna demo:

```powershell
py manage.py seed_demo
```

## Endpoint-et kryesore

| Metoda | Endpoint | Përdorimi |
|---|---|---|
| POST | `/api/auth/register/` | Regjistrimi |
| POST | `/api/auth/token/` | Login dhe token JWT |
| POST | `/api/auth/token/refresh/` | Rifreskimi i token-it |
| POST | `/api/auth/logout/` | Dalja nga sesioni |
| GET | `/api/books/` | Katalogu publik |
| GET | `/api/books/?search=...` | Kërkimi |
| GET | `/api/books/?category=roman` | Filtrimi |
| GET | `/api/books/?language=sq` | Filtrimi sipas gjuhës |
| GET | `/api/books/?format=ebook` | Filtrimi sipas formatit |
| GET | `/api/books/?featured=true` | Librat e veçuar |
| GET/POST/DELETE | `/api/my-library/` | Librat e përdoruesit |
| GET/POST/DELETE | `/api/favorites/` | Librat e preferuar |
| GET/POST | `/api/progress/` | Progresi |
| GET/POST | `/api/bookmarks/` | Faqeruajtëset |
| GET/POST | `/api/notes/` | Shënimet |

## Shënim

SQLite përdoret vetëm për zhvillimin e parë. Para publikimit, databaza do të kalojë në PostgreSQL dhe skedarët e librave në object storage. Mos publiko libra me copyright pa licencën përkatëse.

Për production vendos `DJANGO_ENV=production`, një `DJANGO_SECRET_KEY` të fortë dhe hostet reale në `DJANGO_ALLOWED_HOSTS`.

Për PostgreSQL plotëso `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` dhe `POSTGRES_PORT` në `.env`, pastaj vendos `DATABASE_ENGINE=postgresql`. Cover-at kufizohen në 5 MB, ndërsa skedarët ebook/audio në 100 MB; në production rekomandohet object storage dhe skanim antivirus.
