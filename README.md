# Inventory Management API

Simple FastAPI-based inventory and order tracking API with JWT auth and SQLite persistence for local testing.

Quick start

1. Create a virtualenv and install dependencies:

```
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Run the server:

```
uvicorn main:app --reload
```

3. Use Postman or HTTP client. Endpoints:
- POST /signup {username,password}
- POST /token (form) -> access_token
- CRUD /items (auth required for create/update/delete)
- POST /orders (auth required)
