from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

from scraper import RedditScraper
from analyzer import RedditDemandAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = FastAPI(
    title="Reddit Startup Demand Checker API",
    description="Backend API for scanning and analyzing Reddit threads for startup validation.",
    version="1.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
scraper = RedditScraper()
analyzer = RedditDemandAnalyzer()

# API Endpoints
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "ai_enabled": analyzer.ai_enabled,
        "scanned_subreddits": scraper.target_subreddits
    }

@app.get("/api/analyze")
async def analyze_query(q: str = Query(..., min_length=2, description="The startup concept or keyword to search for")):
    logging.info(f"Received analysis request for query: '{q}'")
    try:
        # 1. Scrape posts from target subreddits
        raw_posts = scraper.search_all_targets(q, limit_per_sub=8)
        logging.info(f"Found {len(raw_posts)} total posts across target subreddits.")
        
        # 2. Analyze demand using NLP or Gemini AI
        if analyzer.ai_enabled:
            analysis_report = analyzer.ai_analyze(raw_posts, q)
        else:
            analysis_report = analyzer.rule_based_analyze(raw_posts)
            
        return JSONResponse(content=analysis_report)
    except Exception as e:
        logging.error(f"Error during analysis of '{q}': {e}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

# Serve Static Frontend Files
# Ensure the static directory exists first
os.makedirs("static", exist_ok=True)

# Mount the static directory
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    raise HTTPException(status_code=404, detail="static/index.html not found. Please build the frontend.")

if __name__ == "__main__":
    import uvicorn
    # Start server locally on port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
