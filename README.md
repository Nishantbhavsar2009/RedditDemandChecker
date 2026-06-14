# Reddit Startup Demand Checker

An autonomous validation tool that scans Reddit subreddits (e.g. `r/SideProject`, `r/SaaS`, `r/startups`, `r/selfhosted`, `r/webdev`) to check if there is real, organic demand, recurring complaints, or product questions related to a startup or product idea. It calculates a quantitative "Demand Score" and uses Gemini AI to compile structured pain points, competitor lists, and product opportunities.

## Features
- **Public Scraping Engine**: Queries Reddit search endpoints without needing API keys, ensuring zero-configuration success out of the box.
- **Rule-Based & AI-Powered Analyzer**: Computes a demand score based on keyword density, post scores, and comment counts. Integrates with Gemini AI (`gemini-1.5-flash`) for deep semantic extraction of user pain points and competitor mentions.
- **Industrial Utilitarian Dashboard**: A sleek dark mode dashboard inspired by developer terminal aesthetics, featuring telemetry logging, circular score gauges, and detailed scraped thread analysis.
- **Offline Fallback**: Gracefully operates without a Gemini API key using local NLP rules if no credentials are provided.

## Core Architecture
```mermaid
graph TD
    User([User]) -->|Inputs Concept| Frontend[Vanilla HTML/CSS/JS Frontend]
    Frontend -->|GET /api/analyze?q=...| Backend[FastAPI Server]
    Backend -->|Search JSON Requests| Reddit[Reddit Public Search API]
    Backend -->|If GEMINI_API_KEY Configured| Gemini[Gemini AI Engine]
    Backend -->|Fallback Local Heuristics| RuleEngine[Local Rule-Based Analyzer]
    Reddit -->|Raw JSON Threads| Backend
    Gemini -->|Structured Insights| Backend
    RuleEngine -->|Computed Metrics| Backend
    Backend -->|JSON Report Payload| Frontend
```

## Tech Stack
- **Backend**: FastAPI (Python), Requests, Uvicorn
- **AI/NLP**: Google Generative AI (Gemini SDK), custom regex tokenizer
- **Frontend**: Vanilla HTML5, Vanilla CSS3 (utilizing OKLCH variables, CSS grid layout, SVG-driven animations), Vanilla JS

## Installation

### Prerequisites
- Python 3.12 (highly recommended for compatibility with all dependencies)

### Setup
1. Clone or navigate to the project directory:
   ```bash
   cd "/Users/nishantbhavsar/Projects/RedditDemandChecker"
   ```
2. Initialize virtual environment and install dependencies:
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. (Optional) Set your Gemini API key to enable AI-powered summaries:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

## Usage

1. Start the server:
   ```bash
   python main.py
   ```
2. Open your web browser and navigate to:
   ```
   http://localhost:8000
   ```
3. Enter a concept (e.g., "personal crm") in the parameter input box and hit **INITIATE_SCAN**.

## Project Logs
This project was developed autonomously by Antigravity AI as today's chosen build from Reddit side project reports.
- **Date**: June 14, 2026
- **Source Idea**: [Reddit Startup Demand Checker](https://www.reddit.com/r/SideProject/comments/1u3yo8k/i_checked_100_startup_ideas_for_reddit_demand/)
- **Demand Index**: 92/100 (Winning idea score: 9.25/10)

## GitHub
https://github.com/Nishantbhavsar2009/RedditDemandChecker

