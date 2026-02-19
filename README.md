<div align="center">

<img src="assets/logo.png" alt="VogSnap logo" width="120" />

# VogSnap

**An AI-powered fashion discovery platform.**  
Visual search · Personalised recommendations · Multi-brand scraping · Real-time auth

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Expo](https://img.shields.io/badge/Expo-53-000020?logo=expo&logoColor=white)](https://expo.dev)
[![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?logo=mongodb&logoColor=white)](https://www.mongodb.com)
[![CLIP](https://img.shields.io/badge/OpenAI-CLIP_ViT--B/32-412991?logo=openai&logoColor=white)](https://github.com/openai/CLIP)
[![FAISS](https://img.shields.io/badge/Meta-FAISS-0468D7?logo=meta&logoColor=white)](https://github.com/facebookresearch/faiss)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

---

## Table of Contents

1. [Problem Statement](#-problem-statement)
2. [Feature Highlights](#-feature-highlights)
3. [Architecture](#-architecture)
4. [Tech Stack](#-tech-stack)
5. [Monorepo Structure](#-monorepo-structure)
6. [Quick Start](#-quick-start)
7. [Environment Variables](#-environment-variables)
8. [API Reference](#-api-reference)
9. [Roadmap](#-roadmap)

---

## 🎯 Problem Statement

Fashion discovery is fragmented.  Shoppers jump between dozens of brand websites with no unified search experience and no personalisation. VogSnap solves this by:

* **Aggregating** product catalogues from multiple Pakistani fashion brands via an intelligent scraping pipeline.
* **Understanding** what users like through their interactions and using multimodal AI (CLIP + FAISS) to surface visually and semantically similar products.
* **Delivering** a TikTok-style swipeable feed so discovery feels effortless.

---

## ✨ Feature Highlights

| Feature | Description |
|---|---|
| **Visual Search** | Upload a photo → CLIP encodes it → FAISS finds nearest neighbours in the product catalogue |
| **Smart Recommendations** | Per-user preference vector built from liked products; cold-start handled via text prompt |
| **Multi-Brand Scraping** | 4-stage pipeline: sitemap → Playwright HTML → Groq LLM extraction → MongoDB insert |
| **JWT + Firebase Auth** | Email OTP, Google OAuth and phone-number OTP in one unified auth layer |
| **Real-time Like / Cart** | Optimistic updates on mobile with server-side counter sync |
| **Brand & Designer Portal** | Separate registration flow, brand profiles and dashboard |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Mobile Client (Expo)                       │
│                    React Native · expo-router · Axios               │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ HTTPS / REST
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          FastAPI Backend                            │
│                                                                     │
│   routes/  →  services/  →  repositories/  →  packages/database/   │
│                    │                                                │
│             SearchService                                           │
│          (lazy CLIP + FAISS)                                        │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ Motor (async)
                                ▼
                       ┌────────────────┐
                       │    MongoDB     │
                       │  feedDB  userDB│
                       └────────────────┘

Offline pipeline:
  Scraper  ─────────────────────────────►  MongoDB.feedDB
  image_search (CLIP embed + FAISS build) ► data/*.index / *.npy
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Mobile | React Native 0.79, Expo 53, expo-router, TypeScript |
| API | FastAPI 0.115, Python 3.11, Uvicorn |
| Database | MongoDB 7 (Motor async driver) |
| Auth | JWT (python-jose), bcrypt, Firebase Admin SDK |
| AI / Search | OpenAI CLIP ViT-B/32, FAISS (cpu) |
| Scraping | Playwright, BeautifulSoup 4, Groq llama-3.3-70b |
| Config | Pydantic v2 `BaseSettings`, python-dotenv |
| Containers | Docker, Docker Compose |

---

## 📁 Monorepo Structure

```
vogsnap/
│
├── apps/
│   ├── api/                   # FastAPI backend
│   │   ├── core/              # Security, logging, error handlers
│   │   ├── repositories/      # DB access layer (ProductRepo, CustomerRepo)
│   │   ├── routes/            # Thin HTTP handlers (15 routers)
│   │   ├── services/          # Business logic (ProductService, SearchService, AuthService)
│   │   ├── main.py            # App factory + lifespan
│   │   └── requirements.txt
│   │
│   ├── mobile/                # React Native / Expo app
│   │   ├── api/               # feedApi.ts — no hardcoded URLs
│   │   ├── app/               # expo-router file-based pages
│   │   ├── config/            # env.ts, apiClient.ts (Axios singleton + interceptors)
│   │   ├── components/
│   │   ├── contexts/          # AuthContext
│   │   ├── styles/
│   │   └── app.config.js      # Dynamic Expo config — injects env vars
│   │
│   └── scraper/               # 4-stage scraping pipeline
│       ├── scraper_core/
│       │   ├── sitemap_scraper.py
│       │   ├── product_scraper.py
│       │   ├── json_scraper.py
│       │   └── load_json.py
│       ├── main.py            # Orchestrator
│       └── requirements.txt
│
├── services/
│   ├── image_search/          # CLI: build CLIP embeddings + FAISS index
│   └── recommendation/        # Per-user FAISS recommendation engine
│
├── packages/                  # Shared Python packages
│   ├── config/                # Pydantic BaseSettings — single source of truth
│   ├── database/              # Motor singleton + generic BaseRepository
│   ├── models/                # Pydantic data models (Product, User, …)
│   └── utils/                 # pagination, serializers, responses, email
│
├── infra/
│   └── docker/
│       ├── Dockerfile.api
│       └── Dockerfile.scraper
│
├── docker-compose.yml
├── Makefile
├── .env.example               # All required env vars with descriptions
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+ / npm 10+
- MongoDB 7 (or Docker)
- [Expo Go](https://expo.dev/client) on your device / simulator

### 1 — Clone & configure

```bash
git clone https://github.com/your-handle/vogsnap.git
cd vogsnap
make env          # copies .env.example → .env
$EDITOR .env      # fill in secrets
```

### 2 — Option A: Docker (recommended)

```bash
make docker-build
make docker-up
# API is live at http://localhost:8000
```

### 3 — Option B: Local

```bash
make install      # pip + npm installs + playwright browsers

# Terminal 1 — API
make dev

# Terminal 2 — Mobile
make run-mobile
```

### 4 — Build the search index (first time only)

```bash
make build-index
```

### 5 — Run the scraper

```bash
make run-scraper       # local
# or
make scrape            # inside Docker
```

---

## 🔑 Environment Variables

All variables are documented in [.env.example](.env.example).  
Key groups:

| Group | Variables |
|---|---|
| MongoDB | `MONGO_URI`, `MONGO_FEED_DB`, `MONGO_USER_DB`, `MONGO_SCRAPER_DB` |
| Auth | `JWT_SECRET`, `JWT_ALGORITHM`, `SESSION_SECRET` |
| CLIP / FAISS | `CLIP_FAISS_INDEX_PATH`, `CLIP_EMBEDDINGS_PATH`, `CLIP_PRODUCT_IDS_PATH` |
| Email | `EMAIL_USER`, `EMAIL_PASS`, `SMTP_HOST`, `SMTP_PORT` |
| Firebase | `FIREBASE_SERVICE_ACCOUNT_PATH` |
| Scraping | `GROQ_API_KEY` |
| Mobile | `EXPO_PUBLIC_API_URL`, `EXPO_PUBLIC_IMAGE_HOST` |

---

## 📖 API Reference

Interactive docs are available once the API is running:

| Format | URL |
|---|---|
| Swagger UI | [http://localhost:8000/docs](http://localhost:8000/docs) |
| ReDoc | [http://localhost:8000/redoc](http://localhost:8000/redoc) |
| OpenAPI JSON | [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json) |

Key endpoints:

```
GET  /api/products                   Paginated product feed
GET  /api/products/{id}              Single product detail
POST /api/search                     Multimodal visual/text search (CLIP+FAISS)
GET  /api/recommendations/{user_id}  Personalised recommendations
POST /api/auth/send-code             Email OTP — step 1
POST /api/auth/verify-email          Email OTP — step 2 (returns JWT)
POST /api/auth/signin                Password sign-in
POST /api/customers/likes            Like a product
GET  /api/customers/likes            Get liked product IDs
POST /api/customers/cart             Add to cart
GET  /api/brands                     List all brands
POST /api/designers/register         Brand/designer registration
```

---

## 🗺 Roadmap

- [ ] EAS Build + OTA updates for mobile
- [ ] WebSocket notifications (new drops, likes)
- [ ] Stripe payment integration
- [ ] Admin dashboard (Next.js)
- [ ] A/B-tested recommendation strategies
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] AWS S3 image CDN

---

## 👤 Author

Built by **Imran Khattak** — crafting production-grade software at the intersection of AI and consumer products.

[![GitHub](https://img.shields.io/badge/GitHub-imrankhattak-181717?logo=github)](https://github.com/imrankhattak)

---

<div align="center">
<sub>Made with ☕ and a lot of fashion sense.</sub>
</div>
