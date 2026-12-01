# SignalScout — AI-Powered Multi-Platform Prospect Discovery API

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-10b981?style=for-the-badge)](https://ai-prospect-discovery-e7xj.onrender.com)
[![Swagger Docs](https://img.shields.io/badge/API%20Docs-Swagger%20UI-22d3ee?style=for-the-badge)](https://ai-prospect-discovery-e7xj.onrender.com/docs)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

**SignalScout** is a production-ready **FastAPI** engine that turns natural-language audience queries into verified, deduplicated, multi-platform prospect profiles with publicly published contact channels (`Email`, `Phone`, `WhatsApp`) and structured JSON output.

---

## Live Links

| Resource | URL |
|---|---|
| **Live Web Demo (SignalScout UI)** | https://ai-prospect-discovery-e7xj.onrender.com |
| **Prospect Discovery Endpoint** | `POST https://ai-prospect-discovery-e7xj.onrender.com/prospect-discovery` |
| **Interactive API Docs (Swagger)** | https://ai-prospect-discovery-e7xj.onrender.com/docs |
| **Health Check** | https://ai-prospect-discovery-e7xj.onrender.com/health |
| **Public GitHub Repository** | https://github.com/yashsudheerdixit/ai-prospect-discovery |

---

## Key Capabilities

1. **Natural-Language Query Understanding (`QueryService`)**
   - Dynamically extracts `interest`, `audience`, `location` (`city`, `state`, `country`), `target_type` (`individual | business | organization | mixed`), domain keywords, and per-platform search queries using an LLM in strict JSON mode.
   - Includes a `TTLCache` and deterministic fallback parser when LLM credentials are unavailable.
2. **Concurrent 9-Platform Discovery (`app/platforms/`)**
   - Independent, fault-isolated platform modules executed in parallel via `asyncio.gather`:
     - **Google** (`google.py`) — Publicly indexed personal/business websites and profiles (filters out search-engine pages, rosters, and generic listicles).
     - **LinkedIn** (`linkedin.py`) — Public `/in/` and `/company/` profiles via authorized search.
     - **X** (`x_platform.py`) — Public user profiles (`x.com/<handle>`).
     - **YouTube** (`youtube.py`) — Official **YouTube Data API v3** (`search` + `channels`) with search fallback.
     - **Instagram** (`instagram.py`) — Public creator/business profiles (excludes `/p/`, `/reel/`, `/explore/`).
     - **Facebook** (`facebook.py`) — Public profiles and pages.
     - **Threads** (`threads.py`) — Public `@handle` profiles (`threads.net` / `threads.com`).
     - **WhatsApp** (`whatsapp.py`) — Publicly shared `wa.me/` and `api.whatsapp.com/send` contact links (excludes channel directory IDs and foreign country-code mismatches).
     - **Email** (`email_platform.py` + `ProfileExtractor`) — Publicly published contact emails.
3. **Contact Extraction & Strict Validation (`ProfileExtractor`, `validators.py`, `normalizers.py`)**
   - Validates emails (`email-validator`, rejecting `noreply@`, image filenames, and placeholder domains), E.164 phone numbers (`phonenumbers`), country-consistent WhatsApp links (`https://wa.me/<digits>`), and canonical profile URLs.
   - Safely enriches non-auth-walled personal/business websites while **never** bypassing login walls, CAPTCHAs, or private profiles.
4. **Duplicate Detection & Entity Consolidation (`DeduplicationService`)**
   - Consolidates profiles belonging to the same person or business across platforms using shared email, phone/WhatsApp, canonical URL, or matching `@handle` + name similarity, while refusing to merge namesakes across conflicting cities.
5. **Relevance Scoring & City Guard (`RelevanceService`)**
   - Combines deterministic city/keyword/anti-listicle scoring with a single batched LLM classification pass.

---

## Architecture

```text
User Natural-Language Query
         │
         ▼
Query Understanding (LLM JSON Mode + TTL Cache + Heuristic Fallback)
         │
         ▼
Concurrent Multi-Platform Discovery (Serper / Brave / Tavily / YouTube Data API v3)
  ├── Google      ├── LinkedIn    ├── X
  ├── YouTube     ├── Instagram   ├── Facebook
  ├── Threads     ├── WhatsApp    └── Email
         │
         ▼
Profile Extraction & Contact Validation (email-validator + phonenumbers)
         │
         ▼
Multi-Signal Duplicate Detection & Consolidation
         │
         ▼
Deterministic City Guard + Batched LLM Relevance Ranking
         │
         ▼
Structured Pydantic JSON Response + SignalScout Web UI
```

---

## Project Structure

```text
ai-prospect-discovery/
├── app/
│   ├── main.py                        # FastAPI app, SignalScout UI (/), /health, /prospect-discovery
│   ├── config.py                      # Environment-driven Pydantic Settings
│   ├── schemas.py                     # Request, response, and internal pipeline models
│   ├── services/
│   │   ├── llm_service.py             # Multi-provider LLM client (Gemini, OpenAI, Anthropic)
│   │   ├── query_service.py           # NL intent extraction + TTL cache + fallback parser
│   │   ├── search_service.py          # Authorized search client (Serper, Brave, Tavily, Google CSE)
│   │   ├── profile_extractor.py       # Public page metadata, social links, email/phone/WhatsApp extraction
│   │   ├── deduplication_service.py   # Cross-platform entity resolution
│   │   ├── relevance_service.py       # Deterministic city/noise filtering + batched LLM classification
│   │   └── prospect_service.py        # End-to-end pipeline orchestrator
│   ├── platforms/
│   │   ├── __init__.py                # Extensible platform registry
│   │   ├── base.py                    # Abstract BasePlatformDiscoverer
│   │   ├── google.py                  ├── linkedin.py
│   │   ├── x_platform.py              ├── youtube.py
│   │   ├── instagram.py               ├── facebook.py
│   │   ├── threads.py                 ├── whatsapp.py
│   │   └── email_platform.py
│   └── utils/
│       ├── normalizers.py             # URL, name, handle, location, WhatsApp normalizers
│       └── validators.py              # Profile URL, email, phone, and platform validators
├── tests/
│   └── test_prospect_discovery.py     # Unit & integration tests (pytest)
├── Dockerfile
├── render.yaml
├── requirements.txt
├── .env.example
└── README.md
```

---

## Quickstart

### 1. Local Setup

```bash
git clone https://github.com/yashsudheerdixit/ai-prospect-discovery.git
cd ai-prospect-discovery

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Add at least one LLM key (e.g., GEMINI_API_KEY) and one Search key (e.g., SERPER_API_KEY / TAVILY_API_KEY)
```

### 2. Run API Server (Port 4000)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 4000 --reload
```

- **SignalScout UI**: http://localhost:4000
- **API Endpoint**: `POST http://localhost:4000/prospect-discovery`
- **Swagger Docs**: http://localhost:4000/docs

### 3. Run Automated Tests

```bash
pytest -v
```

### 4. Docker / Render Deployment

```bash
docker build -t signalscout .
docker run -p 4000:4000 --env-file .env signalscout
```

Or deploy directly via the included [`render.yaml`](render.yaml) Blueprint on Render.

---

## API Usage & Verified Live Test Logs

### Request

```bash
curl -X POST https://ai-prospect-discovery-e7xj.onrender.com/prospect-discovery \
  -H "Content-Type: application/json" \
  -d '{"query": "Football lovers in Washington DC in USA"}'
```

### Response Contract

```json
{
  "success": true,
  "query": "Football lovers in Washington DC in USA",
  "total_prospects": 1,
  "prospects": [
    {
      "name": "Sports & Social DC",
      "location": "Washington DC",
      "social_link": [
        { "platform": "Google", "link": "https://sportsandsocial.com/dc" },
        { "platform": "Facebook", "link": "https://www.facebook.com/sportssocialdc" },
        { "platform": "Instagram", "link": "https://www.instagram.com/sportssocialdc" },
        { "platform": "Email", "link": "mailto:dcinfo@sportsandsocial.com" }
      ]
    }
  ]
}
```

### All 5 Practical Test Queries (Verified Live on Render)

| # | Query | Parsed Audience | Parsed Location | Target Type | Live Results | Latency |
|---|---|---|---|---|---|---|
| 1 | `Football lovers in Washington DC in USA` | Football lovers | Washington DC, District of Columbia, USA | `individual` | 7 prospects | 8.36s |
| 2 | `Digital marketing agency owners in New York USA` | Digital marketing agency owners | New York, New York, USA | `business` | 9 prospects | 9.70s |
| 3 | `Startup founders in London UK` | Startup founders | London, England, UK | `individual` | 8 prospects | 8.16s |
| 4 | `Cricket lovers in Ahmedabad India` | Cricket lovers | Ahmedabad, Gujarat, India | `individual` | 8 prospects | 4.84s |
| 5 | `Restaurant owners in Dubai UAE` | Restaurant owners | Dubai, Dubai, UAE | `business` | 10 prospects | 7.26s |

<details>
<summary>Observed Live Verification Logs (All 5 Test Queries)</summary>

```text
HOME: 200 True
HEALTH: 200 {"status":"ok","service":"AI-Powered Multi-Platform Prospect Discovery API","llm_configured":true,"search_backends_configured":["serper","tavily","youtube_data_api_v3"]}

QUERY: Football lovers in Washington DC in USA | status=200 | time=8.36s | total=7
  - James Galbally | Washington DC | [('LinkedIn', 'https://www.linkedin.com/in/james-galbally-815038380')]
  - Jordan Stuart | Washington DC | [('LinkedIn', 'https://www.linkedin.com/in/nextmovejordan')]
  - DC Tweet Team Podcast | Washington DC | [('YouTube', 'https://www.youtube.com/@dctweetteampodcast7635')]
  - Robert Darwell | Washington DC | [('Threads', 'https://www.threads.net/@thedailyserver')]
  - Food Drink Sports Watching & Games Sports & Social DC | Washington DC | [('Google', 'https://sportsandsocial.com/dc'), ('Facebook', 'https://www.facebook.com/sportssocialdc'), ('Instagram', 'https://www.instagram.com/sportssocialdc'), ('Email', 'mailto:dcinfo@sportsandsocial.com')]

QUERY: Digital marketing agency owners in New York USA | status=200 | time=9.7s | total=9
  - Digital Marketing Agency New York SEO PPC & Web Services NYC | New York, USA | [('Google', 'https://www.idhlagency.com/us/contact/newyork'), ('Instagram', 'https://www.instagram.com/weareidhl'), ('LinkedIn', 'https://www.linkedin.com/company/weareidhl'), ('X', 'https://x.com/weareIDHL')]
  - Digital Marketing Agency in New York | New York, USA | [('YouTube', 'https://www.youtube.com/@digitalmarketingagencyinne1103'), ('Google', 'https://www.webtonic.io/office/new-york'), ('Email', 'mailto:shalabh.mishra@gmail.com'), ('Phone', 'tel:+13325295442')]
  - Hudson Creative | New York | [('X', 'https://x.com/hudsoncreate')]

QUERY: Startup founders in London UK | status=200 | time=8.16s | total=8
  - John-Pierre Clark | London, UK | [('LinkedIn', 'https://uk.linkedin.com/in/johnpierreclark')]
  - Startupsoflndn | London, UK | [('X', 'https://x.com/startupsoflndn')]
  - Mr. Telugu Startup UK | London, UK | [('YouTube', 'https://www.youtube.com/@mrtelugustartupuk')]

QUERY: Cricket lovers in Ahmedabad India | status=200 | time=4.84s | total=8
  - INDIAN CRICKET LOVERS | Ahmedabad, India | [('LinkedIn', 'https://in.linkedin.com/in/indian-cricket-lovers-41481b296')]
  - Harshil Joshi | Ahmedabad, Gujarat, India | [('LinkedIn', 'https://in.linkedin.com/in/harshil-joshi-37376a145')]
  - Gcamotera | Gujarat | [('X', 'https://x.com/GCAMotera')]

QUERY: Restaurant owners in Dubai UAE | status=200 | time=7.26s | total=10
  - Emirates Sea Restaurants LLC | Dubai, UAE | [('Google', 'https://www.emiratessearestaurants.com/about.php'), ('Facebook', 'https://www.facebook.com/emiratessea'), ('Instagram', 'https://www.instagram.com/emiratessearestaurant'), ('Email', 'mailto:info@emiratessea.ae')]
  - Dubai Foodie | Dubai | [('X', 'https://x.com/dxbfooddiaries'), ('Email', 'mailto:dubaifooddiaries@gmail.com')]
  - Oldtbilisi Uae | Dubai, UAE | [('YouTube', 'https://www.youtube.com/@oldtbilisi_uae'), ('Phone', 'tel:+971545873883')]
  - Shahbaz Shahid Khan | Dubai | [('LinkedIn', 'https://ae.linkedin.com/in/shahbaz-shahid-khan-4b10a6a0')]
```

</details>

---

## Discovery Sources & Platform Limitations

| Platform | Discovery Method | Limitations & Safeguards |
|---|---|---|
| **Google** | Authorized search APIs (Serper.dev, Tavily, Brave Search, legacy Google CSE) | Excludes search-engine pages, rosters, and listicles; Google Custom Search JSON API is sunsetting Jan 1, 2027, so Serper/Tavily/Brave are preferred. |
| **YouTube** | Official **YouTube Data API v3** + search fallback | Subject to daily YouTube API quota (10,000 units/day default). |
| **LinkedIn, X, Instagram, Facebook, Threads** | Authorized search index queries (`site:...`) | Social networks enforce auth walls and anti-scraping rules; direct scraping of login-walled pages is avoided. |
| **WhatsApp & Email** | Public snippet extraction + non-auth-walled site parsing | Rejects `whatsapp.com/channel/` IDs, `noreply@` / asset emails, invalid numbers, and foreign country-code mismatches. |

---

## LLM Platform & Model Research — Cost, Speed & Accuracy

> **Methodology Note**: Token pricing and context windows reflect published provider rates as of late 2026. Response speed and accuracy below are **estimated** for short structured JSON extraction and classification payloads (~400–1,600 tokens).

### A. Provider & Model Comparison

| Provider | Model | API Cost (per 1M Tokens: Input / Output) | Context Window | Est. Speed | Accuracy | JSON Support | Suitability |
|---|---|---|---|---|---|---|---|
| **Google Gemini** | `gemini-2.5-flash-lite` | **$0.10** in / **$0.40** out | 1M | Very Fast (~0.4s–0.9s est.) | High | Native `responseMimeType: "application/json"` | **Best overall** for high-volume JSON pipelines |
| **Google Gemini** | `gemini-3-flash` | **$0.50** in / **$3.00** out | 1M | Fast (~0.7s–1.4s est.) | Very High | Native JSON mode | Strong deeper reasoning, ~5x–7x higher output cost |
| **OpenAI** | `gpt-4.1-nano` | **$0.10** in / **$0.40** out | ~1.05M | Very Fast (~0.4s–0.9s est.) | High | `response_format: {"type": "json_object"}` | **Best fallback** at identical token pricing |
| **OpenAI** | `gpt-5-nano` | **$0.05** in / **$0.40** out | 400K | Very Fast (~0.4s–1.0s est.) | High | `response_format: {"type": "json_object"}` | Lowest input price for larger batches |
| **OpenAI** | `gpt-4o-mini` | **$0.15** in / **$0.60** out | 128K | Fast (~0.5s–1.1s est.) | High | `json_object` / `json_schema` | Solid legacy option, slightly costlier |
| **Anthropic** | `claude-haiku-5-5` | **$0.10** in (≤100K) / **$0.50** out | 1M | Fast (~0.6s–1.2s est.) | Very High | Prompted JSON / tool use | Strong instruction following |
| **Anthropic** | `claude-sonnet-5-5` | **$2.00** in / **$10.00** out | 1M | Moderate (~1.2s–2.5s est.) | Excellent | Prompted JSON / tool use | Overkill cost (20x–25x) for classification |

### B. Cost Optimization Implemented
1. **Two-Call Ceiling per Request**: 1 call for query understanding + 1 **batched** call scoring up to 25 candidates together (~90% fewer tokens vs per-candidate calls).
2. **Deterministic Pre-Filtering**: URL, email, phone, country-code, and listicle rules run in Python before any relevance LLM call.
3. **TTL Caching (`cachetools.TTLCache`)**: Repeated queries reuse cached intents and search results.
4. **Compact Prompt Payloads**: Sends only title, location, URLs, and 280-char bio snippets—never raw HTML.

### C. Final Recommendation
- **Primary Provider & Model**: **Google Gemini — `gemini-2.5-flash-lite`**
- **Fallback Model**: **OpenAI — `gpt-4.1-nano`**
- **Estimated Token Usage / Request**: ~1,680 input tokens + ~730 output tokens
- **Estimated LLM Cost / Request**: **~$0.00046** (`<$0.50` per 1,000 discovery requests)
- **Expected LLM Latency (Estimated)**: ~1.0s–2.0s across both LLM calls (end-to-end API latency ~2–9s depending on search backends, `<1.5s` warm-cached)
