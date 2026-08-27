# Test rapidi con Postman

## 1. Registra un utente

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

## 2. Ottieni il token JWT

`POST http://127.0.0.1:8000/api/auth/token/`

```json
{
  "username": "ema",
  "password": "Fjalekalim123!"
}
```

Copia il valore `access` e impostalo in Postman:

`Authorization: Bearer TOKENI_YT`

## 3. Salva un libro

`POST http://127.0.0.1:8000/api/my-library/`

```json
{
  "book": 1
}
```

## 4. Salva il progresso

`POST http://127.0.0.1:8000/api/progress/`

```json
{
  "book": 1,
  "progress_percent": "25.00",
  "position": 45
}
```

## 5. Chiudi la sessione

`POST http://127.0.0.1:8000/api/auth/logout/`

```json
{
  "refresh": "REFRESH_TOKENI_YT"
}
```
