# Auth Service (FastAPI, PostgreSQL, Docker)

## Features
- Registration
- Login (JWT access) + DB-stored refresh token with rotation
- Refresh endpoint (rotates refresh token)
- Logout (revokes provided refresh token)
- Protected `GET /users/me` using JWT from `Authorization: Bearer <access>`


## Run (dev)
1. Copy `.env.example` to `.env` and set values.
2. Start project:
   ```bash
   docker-compose up --build
   ```
3. Open http://localhost:8000/docs

## Endpoints
- `POST /auth/register` — email, password, name
- `POST /auth/login` — returns `access_token` + `refresh_token`
- `POST /auth/refresh` — provide `refresh_token` to get new pair (rotating)
- `POST /auth/logout` — revoke `refresh_token`
- `GET /users/me` — requires `Authorization: Bearer <access_token>`
