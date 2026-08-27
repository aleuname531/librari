# Librari Backend

Backend API per la piattaforma digitale **Librari**, sviluppato con Django, Django REST Framework e JWT.

## Contenuti della prima fase

- registrazione degli utenti;
- accesso con JWT e rinnovo del token;
- catalogo di libri, autori e categorie;
- ricerca per titolo o autore;
- filtro per categoria;
- biblioteca personale;
- progresso di lettura;
- note e segnalibri;
- gestione del catalogo tramite Django Admin.

## Avvio su Windows / VS Code

Apri un terminale nella cartella del progetto:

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

## Frontend locale

Il frontend iniziale si trova nella cartella `frontend/` e utilizza l'API Django.
In un altro terminale, dalla cartella del progetto, avvialo con:

```powershell
py -m http.server 3000 --directory frontend
```

Frontend: `http://127.0.0.1:3000/`

Per popolare il catalogo con dati demo:

```powershell
py manage.py seed_demo
```

## Endpoint principali

| Metodo | Endpoint | Utilizzo |
|---|---|---|
| POST | `/api/auth/register/` | Registrazione |
| POST | `/api/auth/token/` | Accesso e token JWT |
| POST | `/api/auth/token/refresh/` | Rinnovo del token |
| POST | `/api/auth/logout/` | Chiusura della sessione |
| GET | `/api/books/` | Catalogo pubblico |
| GET | `/api/books/?search=...` | Ricerca |
| GET | `/api/books/?category=roman` | Filtro |
| GET | `/api/books/?language=sq` | Filtro per lingua |
| GET | `/api/books/?format=ebook` | Filtro per formato |
| GET | `/api/books/?featured=true` | Libri in evidenza |
| GET/POST/DELETE | `/api/my-library/` | Libri dell'utente |
| GET/POST | `/api/progress/` | Progresso |
| GET/POST | `/api/bookmarks/` | Segnalibri |
| GET/POST | `/api/notes/` | Note |

## Nota

SQLite viene utilizzato solo per lo sviluppo iniziale. Prima della pubblicazione, il database dovrà passare a PostgreSQL e i file dei libri all'object storage. Non pubblicare libri protetti da copyright senza la relativa licenza.

In produzione imposta `DJANGO_ENV=production`, un `DJANGO_SECRET_KEY` robusto e gli host reali in `DJANGO_ALLOWED_HOSTS`.

Per PostgreSQL compila `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` e `POSTGRES_PORT` nel file `.env`, quindi imposta `DATABASE_ENGINE=postgresql`. Le copertine sono limitate a 5 MB, mentre i file e-book/audio a 100 MB; in produzione sono consigliati object storage e scansione antivirus.
