import requests
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class RedditScraper:
    def __init__(self):
        # Reddit prefers unique User-Agent strings. Using the format: <platform>:<app ID>:<version> (by /u/<username>)
        self.headers = {
            "User-Agent": "macOS:reddit.startup.demand.checker:v1.0.0 (by /u/Nishantbhavsar2009)"
        }
        self.target_subreddits = ["SideProject", "SaaS", "startups", "selfhosted", "webdev"]

    def search_subreddit(self, subreddit: str, query: str, limit: int = 10) -> list:
        """
        Searches a specific subreddit for posts matching the query.
        Returns a list of parsed post dictionaries.
        """
        url = f"https://www.reddit.com/r/{subreddit}/search.json"
        params = {
            "q": query,
            "restrict_sr": 1,
            "limit": limit,
            "sort": "relevance",
            "t": "all" # search all time for historical validation, can be adjusted
        }
        
        logging.info(f"Searching r/{subreddit} for '{query}'...")
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            if response.status_code == 429:
                logging.warning(f"Rate limited by Reddit on r/{subreddit}. Waiting 2 seconds...")
                time.sleep(2)
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                
            if response.status_code != 200:
                logging.error(f"Failed to fetch r/{subreddit} search. Status code: {response.status_code}")
                return []
                
            data = response.json()
            posts = []
            children = data.get("data", {}).get("children", [])
            for child in children:
                post_data = child.get("data", {})
                posts.append({
                    "id": post_data.get("id"),
                    "title": post_data.get("title"),
                    "selftext": post_data.get("selftext", ""),
                    "score": post_data.get("score", 0),
                    "upvote_ratio": post_data.get("upvote_ratio", 1.0),
                    "num_comments": post_data.get("num_comments", 0),
                    "url": post_data.get("url"),
                    "permalink": f"https://reddit.com{post_data.get('permalink')}",
                    "subreddit": post_data.get("subreddit"),
                    "created_utc": post_data.get("created_utc"),
                    "author": post_data.get("author")
                })
            return posts
        except Exception as e:
            logging.error(f"Error searching r/{subreddit}: {e}")
            return []

    def search_all_targets(self, query: str, limit_per_sub: int = 8) -> list:
        """
        Scans all target subreddits for the given query and compiles the results.
        """
        all_posts = []
        for sub in self.target_subreddits:
            posts = self.search_subreddit(sub, query, limit=limit_per_sub)
            all_posts.extend(posts)
            # Sleep slightly to prevent rate limiting
            time.sleep(0.5)
            
        # De-duplicate posts by id
        seen_ids = set()
        deduped_posts = []
        for post in all_posts:
            if post["id"] not in seen_ids:
                seen_ids.add(post["id"])
                deduped_posts.append(post)
                
        # Sort by score descending
        deduped_posts.sort(key=lambda x: x["score"], reverse=True)
        return deduped_posts

if __name__ == "__main__":
    # Quick manual test
    scraper = RedditScraper()
    results = scraper.search_all_targets("crm", limit_per_sub=2)
    print(f"Scraped {len(results)} posts.")
    for r in results[:3]:
        print(f"- [{r['subreddit']}] {r['title']} (Score: {r['score']})")
