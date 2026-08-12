# TC 1 FastAPI Backend

TC 1 is a small FastAPI backend that lets authenticated users request multiplication tables for numbers from 1 through 10. Each request is stored in MySQL and can be listed, retrieved, updated, or deleted by its owner.

## Stack

- FastAPI with async endpoints
- SQLAlchemy 2.x async ORM
- MySQL via `aiomysql`
- JWT authentication with `python-jose`
- Password hashing with `passlib[bcrypt]` and `bcrypt==4.0.1`
- Pytest + HTTPX ASGI tests

## Project Tree

```text
app/
  core/
    auth.py
    security.py
  routers/
    auth.py
    tables.py
  database.py
  main.py
  models.py
  schemas.py
tests/
  conftest.py
  test_auth.py
  test_tables.py
  utils/factories.py
seed.py
start.sh
start.bat
Dockerfile
docker-compose.yml
Makefile
```

## Environment

The required environment file is `.env_9bfa9f1f5b4ce56b`.

Key variables:

| Variable | Default |
| --- | --- |
| `DATABASE_URL` | `mysql+aiomysql://root:mysql@mysql:3306/generator_db` |
| `SECRET_KEY` | local development fallback |
| `JWT_ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` |
| `PORT` | `58337` |

## Run Locally

```bash
chmod +x ./start.sh
PORT=58337 bash ./start.sh
```

The API will listen on `http://localhost:58337`.

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/` | Root metadata |
| POST | `/api/v1/auth/register` | Register a user |
| POST | `/api/v1/auth/login` | Get a JWT access token |
| GET | `/api/v1/auth/me` | Read current authenticated user |
| POST | `/api/v1/tables` | Generate and store a multiplication table for a number 1-10 |
| POST | `/api/v1/tables/multiply` | Multiply two numbers and return the result |
| GET | `/api/v1/tables` | List the current user's stored table queries with offset pagination |
| GET | `/api/v1/tables/{query_id}` | Retrieve a stored table query |
| PATCH | `/api/v1/tables/{query_id}` | Update the number and regenerate the stored table |
| DELETE | `/api/v1/tables/{query_id}` | Delete a stored table query |

## Example Flow

```bash
curl --max-time 60 -X POST http://localhost:58337/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"password123"}'

TOKEN=$(curl --max-time 60 -s -X POST http://localhost:58337/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"password123"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])')

curl --max-time 60 -X POST http://localhost:58337/api/v1/tables \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"number":7}'
```

## Seed Data

```bash
python seed.py
```

## Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests use a real MySQL database. The test database name is derived by appending `_test` to the configured database name.

## Docker

```bash
docker compose up --build
```

## Notes

- Multiplication table input is strictly validated to the range 1 through 10.
- JWT-protected table-query endpoints only expose records owned by the authenticated user.
- The server port is fixed to `58337` by the generated start scripts and Docker configuration.
