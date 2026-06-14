# Walkthrough - Reddit Startup Demand Checker

A step-by-step documentation of the design decisions, implementation steps, and validation of the Reddit Startup Demand Checker tool.

## 1. Context & Motivation
Founders and developers often build features or entire side projects that fail to gain traction because there was no organic user demand. By analyzing popular Reddit subreddits where makers and early adopters congregate (`r/SideProject`, `r/SaaS`, `r/startups`, etc.), we can extract:
1. Whether users are searching for solutions to this problem.
2. Recurring frustrations or features users hate in existing solutions.
3. Named competitors (which indicates market validation).
4. Product opportunities to build a better or simpler alternative.

This project scrapes public search endpoints, applies local NLP rules to extract competitor mentions and key frustration sentences, and passes the context to Gemini AI (if available) for qualitative analysis.

## 2. Technical Decisions
- **Public Scraping Over PRAW**: The standard PRAW wrapper requires setting up an API application in Reddit developer preferences, creating client secrets, and authorizing them. To ensure a zero-configuration developer experience, this project accesses Reddit's public `.json` search endpoints using custom HTTP headers and rate limit handlers.
- **Python 3.12 Virtual Environment**: During test execution, we encountered a metaclass conflict with `protobuf` in Python 3.14.5. We successfully diagnosed and resolved this by pinning the virtual environment to Python 3.12.
- **FastAPI Backend + Static Files**: Serving the frontend straight from FastAPI simplifies the local running instructions to a single command: `python main.py`.
- **Aesthetic Direction**: Followed the **Industrial Utilitarian** direction. The dashboard features:
  - Solid 2px dark slate borders and sharp box structures.
  - A neon orange/red accent matching Reddit's brand color.
  - A scroll-driven system telemetry log that emulates real-time pipeline checkpoints.
  - CSS custom properties (`--bg-primary`, `--accent-color`, etc.) for seamless color palette coherence.

## 3. Implementation Chronology
1. **Scraper Engine (`scraper.py`)**: Built search request handler that scrapes `search.json` across subreddits with backoff sleep times to respect Reddit's server limits.
2. **Analyzer Engine (`analyzer.py`)**: Developed regex-based keyword density logic for "pain points" and "competitor detection", along with Gemini API generative modeling prompts.
3. **API Layer (`main.py`)**: Mounted static routes and served standard REST API routes for health status and concept analysis.
4. **Interface (`static/index.html`, `static/style.css`, `static/app.js`)**: Designed a high-craft dashboard with CSS-grid and interactive conic dashboard dials.
5. **Validation (`tests/test_app.py`)**: Configured unit tests covering rule-based parsing and mocking search operations.

## 4. Verification Results
- Unit tests executed using Pytest confirmed correct parsing of keyword triggers, correct extraction of competitor keywords (e.g. Notion), and correct scraper de-duplication behaviors.
