import os
import sys
import pytest

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scraper import RedditScraper
from analyzer import RedditDemandAnalyzer

def test_scraper_initialization():
    scraper = RedditScraper()
    assert scraper.headers["User-Agent"] is not None
    assert "SideProject" in scraper.target_subreddits

def test_analyzer_rule_based():
    analyzer = RedditDemandAnalyzer()
    dummy_posts = [
        {
            "id": "t1",
            "title": "I am so frustrated with Notion, it is too slow",
            "selftext": "Notion has become a bloated mess. I hate how slow it is to open on mobile. I need a fast alternative to organize my simple markdown notes.",
            "score": 50,
            "num_comments": 12,
            "permalink": "https://reddit.com/r/SideProject/comments/t1",
            "subreddit": "SideProject"
        }
    ]
    
    report = analyzer.rule_based_analyze(dummy_posts)
    
    assert report["total_relevant_posts"] == 1
    assert len(report["pain_points"]) > 0
    # Notion should be recognized as a competitor
    assert "Notion" in report["competitors"]
    # The demand score should be computed and non-zero
    assert report["demand_score"] > 0
    assert report["volume_level"] == "Low"

def test_scraper_search_mock(monkeypatch):
    scraper = RedditScraper()
    
    # Mocking search_subreddit to return mock results instead of hitting the actual network during unit tests
    def mock_search_subreddit(subreddit, query, limit=10):
        return [
            {
                "id": f"mock_{subreddit}",
                "title": f"Mock post about {query} in {subreddit}",
                "selftext": "This is mock text containing problems and frustrations with it.",
                "score": 10,
                "num_comments": 2,
                "permalink": f"https://reddit.com/r/{subreddit}/comments/mock",
                "subreddit": subreddit
            }
        ]
        
    monkeypatch.setattr(scraper, "search_subreddit", mock_search_subreddit)
    
    results = scraper.search_all_targets("crm", limit_per_sub=1)
    
    # It should query all 5 target subreddits
    assert len(results) == 5
    assert results[0]["id"].startswith("mock_")
