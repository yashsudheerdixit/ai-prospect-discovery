import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from app.config import Settings, get_settings
from app.schemas import ErrorResponse, ProspectDiscoveryRequest, ProspectDiscoveryResponse
from app.services.prospect_service import ProspectService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logger.info("Starting %s on %s:%s", settings.app_name, settings.host, settings.port)
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title="SignalScout — Multi-Platform Prospect Discovery API",
    description=(
        "SignalScout discovers relevant public prospects across Google, LinkedIn, X, YouTube, "
        "Instagram, WhatsApp, Facebook, Email, and Threads using LLM intent understanding, "
        "authorized search APIs, profile consolidation, and contact validation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


def get_prospect_service(settings: Settings = Depends(get_settings)) -> ProspectService:
    """FastAPI dependency provider for ProspectService."""
    return ProspectService(settings=settings)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    messages = "; ".join(err.get("msg", "Invalid input") for err in exc.errors())
    payload = ErrorResponse(
        success=False,
        error="Invalid request payload",
        detail=messages,
    )
    return JSONResponse(status_code=422, content=payload.model_dump())


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception("Unhandled error during request %s: %s", request.url.path, exc)
    payload = ErrorResponse(
        success=False,
        error="Internal server error",
        detail="An unexpected error occurred while processing the prospect discovery request.",
    )
    return JSONResponse(status_code=500, content=payload.model_dump())


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root_demo_page() -> str:
    """Interactive SignalScout demo UI for the Prospect Discovery API."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SignalScout — Multi-Platform Prospect Discovery</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #050912;
      --bg-panel: rgba(13, 20, 36, 0.86);
      --bg-card: rgba(19, 29, 51, 0.85);
      --bg-input: #090f1d;
      --border: rgba(148, 163, 184, 0.16);
      --border-strong: rgba(34, 211, 238, 0.45);
      --text: #f1f5f9;
      --muted: #94a3b8;
      --cyan: #22d3ee;
      --emerald: #10b981;
      --indigo: #818cf8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Inter", system-ui, -apple-system, sans-serif;
      color: var(--text);
      background-color: var(--bg);
      background-image:
        radial-gradient(ellipse 80% 50% at 50% -10%, rgba(16, 185, 129, 0.16), transparent),
        radial-gradient(ellipse 60% 40% at 85% 15%, rgba(34, 211, 238, 0.12), transparent),
        linear-gradient(rgba(148, 163, 184, 0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 42px 42px, 42px 42px;
      min-height: 100vh;
      padding: 26px 18px 64px;
    }
    .shell { max-width: 1120px; margin: 0 auto; }
    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 28px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--border);
    }
    .brand { display: flex; align-items: center; gap: 13px; }
    .logo {
      width: 42px;
      height: 42px;
      border-radius: 12px;
      background: linear-gradient(135deg, rgba(16,185,129,0.22), rgba(34,211,238,0.22));
      border: 1px solid rgba(34, 211, 238, 0.4);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 24px rgba(34, 211, 238, 0.18);
    }
    .brand-title {
      font-size: 1.25rem;
      font-weight: 800;
      letter-spacing: -0.03em;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .brand-tag {
      font-size: 0.72rem;
      font-weight: 600;
      color: var(--cyan);
      background: rgba(34, 211, 238, 0.1);
      border: 1px solid rgba(34, 211, 238, 0.3);
      padding: 2px 8px;
      border-radius: 999px;
      letter-spacing: 0.02em;
    }
    .brand-sub { color: var(--muted); font-size: 0.84rem; margin-top: 2px; }
    .nav { display: flex; gap: 9px; align-items: center; flex-wrap: wrap; }
    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 0.79rem;
      font-weight: 600;
      color: #a7f3d0;
      background: rgba(16, 185, 129, 0.12);
      border: 1px solid rgba(16, 185, 129, 0.32);
      padding: 7px 12px;
      border-radius: 999px;
    }
    .pulse-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
      animation: pulse 2s infinite;
    }
    @keyframes pulse {
      0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
      70% { box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
      100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    .nav a {
      text-decoration: none;
      color: var(--text);
      background: var(--bg-panel);
      border: 1px solid var(--border);
      padding: 8px 13px;
      border-radius: 10px;
      font-size: 0.83rem;
      font-weight: 500;
      transition: border-color .15s, background .15s, transform .1s;
    }
    .nav a:hover { border-color: var(--border-strong); background: rgba(30, 41, 59, 0.9); transform: translateY(-1px); }

    .hero-copy { margin-bottom: 22px; }
    .hero-copy h1 {
      margin: 0 0 8px;
      font-size: clamp(1.65rem, 3vw, 2.3rem);
      font-weight: 800;
      letter-spacing: -0.035em;
      line-height: 1.15;
      background: linear-gradient(95deg, #ffffff 10%, #a5f3fc 60%, #6ee7b7 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .hero-copy p { margin: 0; color: var(--muted); font-size: 0.96rem; max-width: 740px; line-height: 1.5; }

    .console {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 22px;
      backdrop-filter: blur(14px);
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    }
    .search-box {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: stretch;
    }
    .input-wrap {
      flex: 1;
      min-width: 260px;
      position: relative;
      display: flex;
      align-items: center;
    }
    .input-icon {
      position: absolute;
      left: 14px;
      color: var(--cyan);
      pointer-events: none;
      display: flex;
    }
    input#q {
      width: 100%;
      padding: 14px 16px 14px 42px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: var(--text);
      font-size: 0.98rem;
      font-family: inherit;
      outline: none;
      transition: border-color .15s, box-shadow .15s;
    }
    input#q:focus { border-color: var(--cyan); box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.14); }
    button.scout-btn {
      padding: 14px 24px;
      border: none;
      border-radius: 12px;
      background: linear-gradient(135deg, #06b6d4, #10b981);
      color: #03111a;
      font-weight: 700;
      font-size: 0.95rem;
      font-family: inherit;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: filter .15s, transform .1s;
    }
    button.scout-btn:hover { filter: brightness(1.08); transform: translateY(-1px); }
    button.scout-btn:disabled { opacity: 0.65; cursor: wait; transform: none; }

    .presets {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 14px;
      align-items: center;
    }
    .presets-label { font-size: 0.78rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; margin-right: 4px; }
    .chip {
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid var(--border);
      color: #cbd5e1;
      border-radius: 999px;
      padding: 6px 12px;
      font-size: 0.8rem;
      font-family: inherit;
      cursor: pointer;
      transition: border-color .15s, color .15s, background .15s;
    }
    .chip:hover { border-color: var(--cyan); color: #fff; background: rgba(34, 211, 238, 0.1); }

    .metrics {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 10px;
      margin: 20px 0 16px;
    }
    .metric {
      background: rgba(9, 15, 29, 0.78);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
    }
    .metric-label { font-size: 0.74rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }
    .metric-val { font-size: 1.28rem; font-weight: 700; margin-top: 4px; color: #f8fafc; }

    .toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;
    }
    .filter-pills { display: flex; gap: 6px; flex-wrap: wrap; }
    .filter-pill {
      border: 1px solid var(--border);
      background: rgba(9, 15, 29, 0.8);
      color: var(--muted);
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
    }
    .filter-pill.active { background: rgba(34, 211, 238, 0.15); border-color: var(--cyan); color: var(--cyan); }

    .actions { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .tabs { display: inline-flex; background: var(--bg-input); border: 1px solid var(--border); border-radius: 9px; padding: 3px; }
    .tab {
      border: none;
      background: transparent;
      color: var(--muted);
      padding: 6px 12px;
      border-radius: 7px;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
    }
    .tab.active { background: rgba(34, 211, 238, 0.18); color: var(--cyan); }
    .ghost-btn {
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: #cbd5e1;
      padding: 7px 12px;
      border-radius: 9px;
      font-size: 0.8rem;
      font-weight: 500;
      cursor: pointer;
    }
    .ghost-btn:hover { border-color: var(--border-strong); color: #fff; }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
      gap: 14px;
    }
    .prospect-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: border-color .15s, transform .15s;
    }
    .prospect-card:hover { border-color: rgba(34, 211, 238, 0.35); transform: translateY(-2px); }
    .prospect-head { display: flex; align-items: center; gap: 12px; }
    .avatar {
      width: 42px;
      height: 42px;
      border-radius: 11px;
      background: linear-gradient(135deg, #0891b2, #10b981);
      color: #03151e;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 0.92rem;
      flex-shrink: 0;
    }
    .p-meta { min-width: 0; flex: 1; }
    .p-name { font-weight: 700; font-size: 1rem; line-height: 1.25; overflow-wrap: anywhere; }
    .p-loc { font-size: 0.8rem; color: var(--muted); margin-top: 3px; }
    .link-count {
      font-size: 0.72rem;
      font-weight: 600;
      color: var(--cyan);
      background: rgba(34, 211, 238, 0.1);
      border: 1px solid rgba(34, 211, 238, 0.25);
      padding: 3px 8px;
      border-radius: 999px;
      white-space: nowrap;
    }
    .links-wrap { display: flex; flex-wrap: wrap; gap: 7px; }
    .s-pill {
      text-decoration: none;
      font-size: 0.78rem;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 8px;
      background: var(--bg-input);
      color: #e2e8f0;
      border: 1px solid var(--border);
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: border-color .15s, transform .1s;
    }
    .s-pill:hover { transform: translateY(-1px); border-color: var(--cyan); }
    .plat-LinkedIn { border-color: rgba(59, 130, 246, 0.45); color: #93c5fd; }
    .plat-X { border-color: rgba(148, 163, 184, 0.45); color: #e2e8f0; }
    .plat-YouTube { border-color: rgba(239, 68, 68, 0.45); color: #fca5a5; }
    .plat-Instagram { border-color: rgba(236, 72, 153, 0.45); color: #f9a8d4; }
    .plat-Facebook { border-color: rgba(56, 189, 248, 0.45); color: #7dd3fc; }
    .plat-Threads { border-color: rgba(167, 139, 250, 0.45); color: #c4b5fd; }
    .plat-WhatsApp { border-color: rgba(16, 185, 129, 0.5); color: #6ee7b7; }
    .plat-Email { border-color: rgba(245, 158, 11, 0.45); color: #fcd34d; }
    .plat-Phone { border-color: rgba(20, 184, 166, 0.45); color: #5eead4; }
    .plat-Google { border-color: rgba(99, 102, 241, 0.45); color: #a5b4fc; }

    pre {
      background: #020617;
      border: 1px solid var(--border);
      color: #e2e8f0;
      padding: 16px;
      border-radius: 12px;
      overflow-x: auto;
      font-family: "JetBrains Mono", ui-monospace, monospace;
      font-size: 0.82rem;
      line-height: 1.5;
      margin: 0;
    }
    .empty-state {
      text-align: center;
      padding: 36px 20px;
      border: 1px dashed var(--border);
      border-radius: 14px;
      color: var(--muted);
      font-size: 0.92rem;
    }
    .api-bar {
      margin-top: 20px;
      background: rgba(9, 15, 29, 0.82);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      font-family: "JetBrains Mono", ui-monospace, monospace;
      font-size: 0.78rem;
      color: #cbd5e1;
    }
    .hidden { display: none; }
  </style>
</head>
<body>
  <div class="shell">
    <header class="topbar">
      <div class="brand">
        <div class="logo" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#22d3ee" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="9" opacity="0.45"></circle>
            <circle cx="12" cy="12" r="5" opacity="0.75"></circle>
            <circle cx="12" cy="12" r="1.8" fill="#10b981" stroke="none"></circle>
            <path d="M12 12 L18.5 5.5"></path>
          </svg>
        </div>
        <div>
          <div class="brand-title">SignalScout <span class="brand-tag">v1.0 • FastAPI</span></div>
          <div class="brand-sub">AI-Powered Multi-Platform Prospect Discovery API</div>
        </div>
      </div>
      <nav class="nav">
        <span id="health-pill" class="status-pill"><span class="pulse-dot"></span> Checking API...</span>
        <a href="/docs">Swagger /docs</a>
        <a href="/health">Health JSON</a>
        <a href="https://github.com/yashsudheerdixit/ai-prospect-discovery" target="_blank" rel="noreferrer">GitHub Repo</a>
      </nav>
    </header>

    <section class="hero-copy">
      <h1>Discover &amp; consolidate verified prospects across 9 networks.</h1>
      <p>
        Enter any natural-language audience and location. SignalScout extracts search intent with an LLM, queries authorized sources across Google, LinkedIn, X, YouTube, Instagram, Facebook, Threads, WhatsApp, and Email, deduplicates identities, and ranks real public matches.
      </p>
    </section>

    <main class="console">
      <div class="search-box">
        <div class="input-wrap">
          <span class="input-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.3-4.3"></path>
            </svg>
          </span>
          <input id="q" type="text" value="Football lovers in Washington DC in USA" placeholder="e.g. Startup founders in London UK" onkeydown="if(event.key==='Enter') runQuery()" />
        </div>
        <button id="btn" class="scout-btn" onclick="runQuery()">Run Discovery</button>
      </div>

      <div class="presets">
        <span class="presets-label">Test Cases:</span>
        <button class="chip" onclick="setQuery('Football lovers in Washington DC in USA')">Football · Washington DC</button>
        <button class="chip" onclick="setQuery('Digital marketing agency owners in New York USA')">Marketing Agencies · New York</button>
        <button class="chip" onclick="setQuery('Startup founders in London UK')">Startup Founders · London</button>
        <button class="chip" onclick="setQuery('Cricket lovers in Ahmedabad India')">Cricket · Ahmedabad</button>
        <button class="chip" onclick="setQuery('Restaurant owners in Dubai UAE')">Restaurants · Dubai</button>
      </div>

      <div class="metrics">
        <div class="metric"><div class="metric-label">Prospects</div><div id="m-total" class="metric-val">—</div></div>
        <div class="metric"><div class="metric-label">Verified Links</div><div id="m-links" class="metric-val">—</div></div>
        <div class="metric"><div class="metric-label">Platforms Hit</div><div id="m-plats" class="metric-val">—</div></div>
        <div class="metric"><div class="metric-label">Latency</div><div id="m-time" class="metric-val">—</div></div>
      </div>

      <div class="toolbar">
        <div id="filter-pills" class="filter-pills"></div>
        <div class="actions">
          <button class="ghost-btn" onclick="copyJson()">Copy JSON</button>
          <button class="ghost-btn" onclick="downloadJson()">Export JSON</button>
          <div class="tabs">
            <button id="tab-cards" class="tab active" onclick="switchView('cards')">Cards</button>
            <button id="tab-json" class="tab" onclick="switchView('json')">Raw JSON</button>
          </div>
        </div>
      </div>

      <div id="cards-view">
        <div class="empty-state">Choose a test query above or type your own, then click <strong>Run Discovery</strong>.</div>
      </div>
      <pre id="json-view" class="hidden">{}</pre>

      <div class="api-bar">
        <span id="curl-snippet">curl -X POST http://localhost:4000/prospect-discovery -H "Content-Type: application/json" -d '{"query":"Football lovers in Washington DC in USA"}'</span>
        <button class="ghost-btn" onclick="copyCurl()">Copy cURL</button>
      </div>
    </main>
  </div>

  <script>
    let lastPayload = null;
    let activePlatform = "All";

    async function loadHealth() {
      const pill = document.getElementById("health-pill");
      try {
        const res = await fetch("/health");
        const h = await res.json();
        const backends = (h.search_backends_configured || []).length;
        pill.innerHTML = `<span class="pulse-dot"></span> ${h.llm_configured ? "LLM + " + backends + " Search APIs Ready" : "API Online (Heuristic Mode)"}`;
      } catch {
        pill.textContent = "API Status Unknown";
      }
      updateCurlSnippet();
    }

    function updateCurlSnippet() {
      const q = (document.getElementById("q").value || "Football lovers in Washington DC in USA").replace(/'/g, "");
      document.getElementById("curl-snippet").textContent =
        `curl -X POST ${window.location.origin}/prospect-discovery -H "Content-Type: application/json" -d '{"query":"${q}"}'`;
    }

    function setQuery(text) {
      document.getElementById("q").value = text;
      updateCurlSnippet();
      runQuery();
    }

    function switchView(view) {
      document.getElementById("tab-cards").classList.toggle("active", view === "cards");
      document.getElementById("tab-json").classList.toggle("active", view === "json");
      document.getElementById("cards-view").classList.toggle("hidden", view !== "cards");
      document.getElementById("json-view").classList.toggle("hidden", view !== "json");
    }

    function initials(name) {
      return (name || "?").split(/\\s+/).slice(0, 2).map(p => p[0] || "").join("").toUpperCase() || "?";
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
    }

    function renderFilterPills(prospects) {
      const counts = { All: prospects.length };
      for (const p of prospects) {
        const seen = new Set();
        for (const s of (p.social_link || [])) {
          if (!seen.has(s.platform)) {
            seen.add(s.platform);
            counts[s.platform] = (counts[s.platform] || 0) + 1;
          }
        }
      }
      const el = document.getElementById("filter-pills");
      el.innerHTML = Object.entries(counts).map(([plat, count]) =>
        `<button class="filter-pill ${activePlatform === plat ? "active" : ""}" onclick="setFilter('${escapeHtml(plat)}')">${escapeHtml(plat)} (${count})</button>`
      ).join("");
    }

    function setFilter(plat) {
      activePlatform = plat;
      if (lastPayload) {
        renderFilterPills(lastPayload.prospects || []);
        renderCards(lastPayload.prospects || []);
      }
    }

    function renderCards(prospects) {
      const cardsEl = document.getElementById("cards-view");
      const filtered = activePlatform === "All"
        ? prospects
        : prospects.filter(p => (p.social_link || []).some(s => s.platform === activePlatform));

      if (!filtered.length) {
        cardsEl.innerHTML = `<div class="empty-state">No verified prospects matched this filter.</div>`;
        return;
      }

      cardsEl.innerHTML = `<div class="grid">` + filtered.map(p => {
        const linksList = p.social_link || [];
        const linksHtml = linksList.map(s =>
          `<a class="s-pill plat-${escapeHtml(s.platform)}" href="${escapeHtml(s.link)}" target="_blank" rel="noreferrer">${escapeHtml(s.platform)} ↗</a>`
        ).join("");
        return `
          <article class="prospect-card">
            <div class="prospect-head">
              <div class="avatar">${escapeHtml(initials(p.name))}</div>
              <div class="p-meta">
                <div class="p-name">${escapeHtml(p.name)}</div>
                <div class="p-loc">📍 ${escapeHtml(p.location || "Location not listed")}</div>
              </div>
              <span class="link-count">${linksList.length} ${linksList.length === 1 ? "link" : "links"}</span>
            </div>
            <div class="links-wrap">${linksHtml}</div>
          </article>
        `;
      }).join("") + `</div>`;
    }

    async function runQuery() {
      const btn = document.getElementById("btn");
      const cardsEl = document.getElementById("cards-view");
      const jsonEl = document.getElementById("json-view");
      const query = document.getElementById("q").value.trim();
      if (!query) return;

      updateCurlSnippet();
      btn.disabled = true;
      btn.textContent = "Scanning...";
      cardsEl.innerHTML = `<div class="empty-state">Scanning authorized search indexes, extracting contacts, and consolidating profiles...</div>`;
      const started = performance.now();

      try {
        const res = await fetch("/prospect-discovery", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query })
        });
        const data = await res.json();
        const elapsed = ((performance.now() - started) / 1000).toFixed(2);
        lastPayload = data;
        activePlatform = "All";
        jsonEl.textContent = JSON.stringify(data, null, 2);

        if (!res.ok || !data.success) {
          cardsEl.innerHTML = `<div class="empty-state">Error (${res.status}): ${escapeHtml(data.detail || data.error || "Request failed")}</div>`;
          return;
        }

        const list = data.prospects || [];
        const allLinks = list.reduce((sum, p) => sum + (p.social_link || []).length, 0);
        const uniquePlats = new Set(list.flatMap(p => (p.social_link || []).map(s => s.platform))).size;

        document.getElementById("m-total").textContent = String(data.total_prospects || 0);
        document.getElementById("m-links").textContent = String(allLinks);
        document.getElementById("m-plats").textContent = String(uniquePlats);
        document.getElementById("m-time").textContent = elapsed + "s";

        renderFilterPills(list);
        renderCards(list);
      } catch (err) {
        cardsEl.innerHTML = `<div class="empty-state">Request failed: ${escapeHtml(err)}</div>`;
      } finally {
        btn.disabled = false;
        btn.textContent = "Run Discovery";
      }
    }

    async function copyJson() {
      if (!lastPayload) return;
      await navigator.clipboard.writeText(JSON.stringify(lastPayload, null, 2));
    }

    function downloadJson() {
      if (!lastPayload) return;
      const blob = new Blob([JSON.stringify(lastPayload, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "signalscout-prospects.json";
      a.click();
      URL.revokeObjectURL(a.href);
    }

    async function copyCurl() {
      await navigator.clipboard.writeText(document.getElementById("curl-snippet").textContent);
    }

    loadHealth();
  </script>
</body>
</html>"""


@app.get("/health", tags=["System"])
async def health_check(settings: Settings = Depends(get_settings)) -> dict:
    """Health check endpoint reporting service status and configured integrations."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "llm_configured": bool(
            settings.gemini_api_key or settings.openai_api_key or settings.anthropic_api_key
        ),
        "search_backends_configured": [
            name
            for name, present in (
                ("serper", bool(settings.serper_api_key)),
                ("brave", bool(settings.brave_search_api_key)),
                ("tavily", bool(settings.tavily_api_key)),
                ("google_cse", bool(settings.google_cse_api_key and settings.google_cse_cx)),
                ("youtube_data_api_v3", bool(settings.youtube_api_key)),
            )
            if present
        ],
    }


@app.post(
    "/prospect-discovery",
    response_model=ProspectDiscoveryResponse,
    responses={
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    tags=["Prospect Discovery"],
)
async def discover_prospects(
    payload: ProspectDiscoveryRequest,
    service: ProspectService = Depends(get_prospect_service),
) -> ProspectDiscoveryResponse:
    """Discover, consolidate, validate, and rank public prospects from a natural-language query."""
    return await service.discover_prospects(payload.query)


if __name__ == "__main__":
    import uvicorn

    cfg = get_settings()
    uvicorn.run("app.main:app", host=cfg.host, port=cfg.port, reload=True)
