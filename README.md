# FastAPI JWT  Demo

Minimal FastAPI JWT tutorial app using:

- `fastapi`
- `PyJWT` (`import jwt`)
- dummy in-memory users (no database)
- plain password comparison for demo only (no bcrypt)

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open Swagger UI: http://127.0.0.1:8000/docs

## Demo Credentials

- `thirdy / demo123`
- `maria / demo123`

## What to try in Swagger

1. `POST /login` to get `access_token` + `refresh_token`
2. Click **Authorize** and paste `Bearer <access_token>`
3. Call `GET /me`
4. Use `POST /refresh` with the `refresh_token`
5. Try calling `GET /me` with the refresh token to see the error
