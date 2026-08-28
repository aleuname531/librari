# Prova të shpejta në Postman

## 1. Regjistro përdoruesin

`POST http://127.0.0.1:8000/api/auth/register/`

```json
{
  "username": "ema",
  "email": "ema@example.com",
  "first_name": "Emanuela",
  "last_name": "Gjinaj",
  "password": "Fjalekalim123!"
}
```

## 2. Merr token-in JWT

`POST http://127.0.0.1:8000/api/auth/token/`

```json
{
  "username": "ema",
  "password": "Fjalekalim123!"
}
```

Kopjo vlerën `access` dhe vendose në Postman:

`Authorization: Bearer TOKENI_YT`

## 3. Ruaj një libër

`POST http://127.0.0.1:8000/api/my-library/`

```json
{
  "book": 1
}
```

## 4. Ruaj progresin

`POST http://127.0.0.1:8000/api/progress/`

```json
{
  "book": 1,
  "progress_percent": "25.00",
  "position": 45
}
```

## 5. Dil nga sesioni

`POST http://127.0.0.1:8000/api/auth/logout/`

```json
{
  "refresh": "REFRESH_TOKENI_YT"
}
```

## 6. Shto një libër te të preferuarat

`POST http://127.0.0.1:8000/api/favorites/`

```json
{
  "book": 1
}
```

Për t'i parë përdor `GET /api/favorites/`; për ta hequr një preferencë përdor `DELETE /api/favorites/ID/`.
