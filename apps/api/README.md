# VogSnap API

Production-grade FastAPI backend for the VogSnap fashion discovery platform.

## Stack

| Technology | Role |
|---|---|
| FastAPI 0.115 | HTTP framework |
| Motor 3 | Async MongoDB driver |
| Pydantic v2 | Data validation + settings |
| python-jose | JWT signing |
| passlib / bcrypt | Password hashing |
| Firebase Admin SDK | Google OAuth + phone OTP |
| CLIP + FAISS | Visual search & recommendations |

## Directory Layout

```
apps/api/
├── core/
│   ├── errors.py      # Global exception handlers
│   ├── logging.py     # Structured logging setup
│   └── security.py    # JWT helpers, password hashing
├── repositories/
│   ├── customer_repo.py
│   └── product_repo.py
├── routes/            # One file per resource (15 routers)
├── services/
│   ├── auth_service.py
│   ├── product_service.py
│   └── search_service.py   # Lazy CLIP+FAISS singleton
├── main.py            # App factory + lifespan
└── requirements.txt
```

All database access flows through `packages/database/` — there is exactly **one** Motor client for the entire process lifetime.

All configuration comes from `packages/config/settings.py` — no literals or `os.getenv()` calls inside application code.

## Running Locally

```bash
# From monorepo root
make dev
# → uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Routes

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/products` | Paginated feed |
| `GET` | `/api/products/{id}` | Single product |
| `POST` | `/api/search` | CLIP visual/text search |
| `GET` | `/api/recommendations/{uid}` | Personalised recs |
| `POST` | `/api/auth/send-code` | Email OTP step 1 |
| `POST` | `/api/auth/verify-email` | Email OTP step 2 → JWT |
| `POST` | `/api/auth/signin` | Password sign-in |
| `POST` | `/api/customers/likes` | Like product |
| `DELETE` | `/api/customers/likes` | Unlike product |
| `POST` | `/api/customers/cart` | Add to cart |
| `POST` | `/api/brands/follow` | Follow brand |
| `GET` | `/api/brands` | List brands |
| `POST` | `/api/designers/register` | Designer onboarding |
| `GET` | `/api/dashboard` | HTML metrics dashboard |

Full interactive docs: `http://localhost:8000/docs`
