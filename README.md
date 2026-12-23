# SignalScout — Multi-Platform Prospect Discovery API

**Async FastAPI engine turning natural-language audience queries into verified, deduplicated multi-platform prospect profiles with structured contact extraction.**

[Live Web Demo](https://ai-prospect-discovery-e7xj.onrender.com) | [Swagger API Docs](https://ai-prospect-discovery-e7xj.onrender.com/docs) | [Preview Screenshots](#demo-preview) | [![SignalScout CI](https://github.com/yashsudheerdixit/ai-prospect-discovery/actions/workflows/ci.yml/badge.svg)](https://github.com/yashsudheerdixit/ai-prospect-discovery/actions/workflows/ci.yml)

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat&logo=fastapi&logoColor=white) ![AsyncIO](https://img.shields.io/badge/AsyncIO-9%20Connectors-22D3EE?style=flat) ![Pytest](https://img.shields.io/badge/Pytest-12%2F12%20Passing-10B981?style=flat)

<a id="demo-preview"></a>

![SignalScout Radar UI & Prospect Results](docs/assets/signalscout-ui.png)

> **Live App:** https://ai-prospect-discovery-e7xj.onrender.com | **Swagger `/docs`:** https://ai-prospect-discovery-e7xj.onrender.com/docs | **Health:** https://ai-prospect-discovery-e7xj.onrender.com/health  
> *(Note: Hosted on Render free tier — first request after idle may take ~30–40s to wake up. Also ships with a built-in keyless demo fallback so local/CI runs produce structured results even without search keys.)*

---

## Problem & Engineering Highlights

Manual prospect research wastes hours stitching together fragmented LinkedIn, X, YouTube, and website handles while filtering out noise. **SignalScout** automates discovery end-to-end with deterministic safety guarantees:

- **Concurrent 9-Platform Discovery (`app/platforms/`):** Runs independent, fault-isolated connectors for **Google, LinkedIn, X, YouTube, Instagram, Facebook, Threads, WhatsApp, and Email** in parallel via `asyncio.gather`—a failing connector never breaks the pipeline.
- **LLM Intent Parsing + Heuristic Fallback (`app/services/query_service.py`):** Extracts structured `interest`, `audience`, `location` (`city`/`state`/`country`), `target_type`, and platform queries using LLM JSON mode + `TTLCache`, falling back cleanly to deterministic parsing when LLM credentials are absent.
- **Strict Contact Validation (`app/services/profile_extractor.py`, `app/utils/validators.py`):** Validates emails (`email-validator`, rejecting placeholder/noreply traps), E.164 phone numbers (`phonenumbers`), country-consistent WhatsApp `wa.me/` links, and canonical profile URLs without ever bypassing logins or CAPTCHAs.
- **Entity Resolution Without False Merges (`app/services/deduplication_service.py`):** Consolidates profiles matching across email, phone/WhatsApp, canonical URL, or `@handle` + fuzzy name while explicitly refusing to merge namesakes across conflicting cities.
- **Enterprise Radar UI & OpenAPI Spec (`app/templates/index.html`, `app/main.py`):** Interactive Cards / Table / JSON / cURL views with Three.js signal backdrop alongside full Swagger OpenAPI 3.1 documentation.

![SignalScout OpenAPI Swagger Documentation](docs/assets/signalscout-docs.png)

---

## Architecture

```mermaid
flowchart LR
  IN["Natural-Language Query\n(POST /prospect-discovery)"] --> QS["QueryService\n(LLM JSON Mode + TTLCache +\nHeuristic Fallback)"]
  QS --> DISC["AsyncIO 9-Platform Connectors\n(Google, LinkedIn, X, YouTube,\nInstagram, Facebook, Threads,\nWhatsApp, Email)"]
  DISC -->|"Demo Mode if\nKeys Unset"| DEMO["Keyless Demo Fallback"]
  DISC & DEMO --> EXT["ProfileExtractor + Validators\n(Email, E.164 Phone, wa.me, URLs)"]
  EXT --> DEDUP["DeduplicationService\n(Cross-Platform Consolidation +\nCity/Namesake Guard)"]
  DEDUP --> REL["RelevanceService\n(Anti-Listicle + Batched LLM Score)"]
  REL --> OUT["ProspectDiscoveryResponse JSON\n& SignalScout Web UI"]
```

---

## Verified Test & CI Output

Measured locally via `pytest -v` and verified in CI:

| Verification Check | Command | Verified Result |
| --- | --- | --- |
| **Pytest Unit & API Suite** | `pytest -v` | **12 / 12 passed** (`0.71s`: URL normalization, contact validation, 5 heuristic query cases, namesake dedup, `/health`, validation errors, E2E + keyless demo fallback) |
| **Live Production Health & Docs** | `GET /health` & `GET /docs` | HTTP `200 OK` (`llm_configured: true`, `search_backends_configured: ["serper", "tavily", "youtube_data_api_v3"]`) |
| **Docker Runtime Config** | `Dockerfile` & `render.yaml` | Python 3.12-slim container exposing `uvicorn app.main:app` on `${PORT:-4000}` |

---

## Quick Start

1. **Clone & install dependencies:**
   ```bash
   git clone https://github.com/yashsudheerdixit/ai-prospect-discovery.git
   cd ai-prospect-discovery
   python -m venv .venv && pip install -r requirements.txt
   ```
2. **Configure optional environment variables:**
   ```bash
   cp .env.example .env
   ```
   *(Works immediately in keyless demo mode if external LLM/search keys are blank; add `GEMINI_API_KEY` + `SERPER_API_KEY` / `TAVILY_API_KEY` / `YOUTUBE_API_KEY` for live multi-platform crawling.)*
3. **Run FastAPI & inspect Swagger `/docs`:**
   ```bash
   uvicorn app.main:app --reload --port 4000
   ```
   Open http://127.0.0.1:4000 (Web UI) or http://127.0.0.1:4000/docs (Swagger UI).

## Recent UI & Security Updates
- **Editorial Restraint UI:** Matte graphite (`#0c0d0f`) aesthetic, solid bone-white Instrument Serif headline, flat hairline command bar, and concise plain-language copy.
- **Security Hardening:** Env-configured CORS allowlist (set `CORS_ORIGINS` to a comma-separated list of origins in production; empty = same-origin only), FastAPI security headers middleware, and safe DOM rendering for the health indicator pill.
