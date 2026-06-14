# Implementation Plan - Reddit Startup Demand Checker

An automated validator that scans Reddit subreddits (e.g. r/SideProject, r/startup, r/SaaS, r/selfhosted) to check for organic demand, recurring complaints, and questions related to a startup or product idea.

## 1. Design Direction Summary
- **Aesthetic Name**: Industrial Utilitarian / Sleek Analytics (Reddit Orange Accent)
- **DFII Score**: 14/15
- **Fonts**:
  - Display: `Space Grotesk` (expressive, geometric, sans-serif)
  - Body: `JetBrains Mono` or system mono (highly legible, fits the developer/analyst utility vibe)
- **Color Variables (CSS)**:
  - `--bg-primary`: `#0a0a0c` (deep rich black)
  - `--bg-secondary`: `#121216` (slate-dark surface card)
  - `--border-color`: `#262630` (subtle border)
  - `--accent-color`: `#ff4500` (Reddit neon orange/red)
  - `--text-primary`: `#f4f4f7` (soft white)
  - `--text-secondary`: `#8e8e9f` (cool gray)
  - `--success-color`: `#00e676` (vibrant neon green)
- **Motion Philosophy**:
  - Single entrance fade-up for search results with clipping boundaries.
  - Hover states on cards: subtle scale (`scale(1.02)`) and border color transition.
  - Interactive grid lines that activate when analysis is running.
- **Differentiation Anchor**: The dashboard will feature a vertical "System Status" telemetry sidebar with live execution logs, visual gauge indicators for the "Demand Score" using custom conic gradients, and structured data tables wrapped in retro-styled terminal output frames.

## 2. Core File Layout
```
RedditDemandChecker/
├── main.py                   # FastAPI server, API endpoints, static file serving
├── scraper.py                # Public Reddit JSON scraping utility
├── analyzer.py               # Rule-based NLP and Gemini-based sentiment/pain-point extractor
├── requirements.txt          # Python dependencies
├── static/
│   ├── index.html            # Core frontend markup
│   ├── app.js                # Frontend client logic & charting
│   └── style.css             # Vanilla CSS styling with custom theme
├── tests/
│   └── test_app.py           # Verification scripts
└── README.md                 # Project documentation
```

## 3. Step-by-Step Build Checklist
- [ ] **Setup Workspace**: Create directories, set up `requirements.txt`, install dependencies.
- [ ] **Scraper Engine (`scraper.py`)**: Implement search using Reddit's public search JSON endpoint (e.g. `https://www.reddit.com/search.json?q=...&limit=25`). This requires no OAuth tokens or client IDs, ensuring out-of-the-box success.
- [ ] **Analyzer Engine (`analyzer.py`)**:
  - Implement rule-based scoring (post age, score, upvote ratio, number of comments, keyword presence like "how to", "is there a", "frustrated with", "alternative to").
  - If a Gemini API key is configured, use it for qualitative analysis (summarizing pain points, extracting competitor mentions, generating a summary report).
- [ ] **FastAPI Server (`main.py`)**: Define endpoints:
  - `/api/analyze?q=...` -> Triggers scraping, analysis, and returns structured analysis payload.
  - `/api/health` -> Simple status check.
  - Serve static files for frontend.
- [ ] **Frontend Styling (`static/style.css`)**: Implement CSS variables, typography, sleek dark mode dashboard, responsive layout, loading states, and animations.
- [ ] **Frontend Markup & JavaScript (`static/index.html`, `static/app.js`)**: Create search forms, system telemetry logger, score gauges, card grids for pain points, and full detail panels.
- [ ] **Testing & Verification**: Create simple pytest script to verify scraper, analyzer, and API server.
- [ ] **GitHub Push**: Initialize repo, commit, create public GitHub repository under `Nishantbhavsar2009`, and push.

## 4. Verification Plan
- Execute `pytest` or a manual python test script `test_app.py` to ensure search returns correct posts.
- Run `main.py` and curl `/api/analyze?q=crm` to verify JSON payload contains expected fields (score, posts list, summaries).
