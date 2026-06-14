import re
import os
import json
import logging
import google.generativeai as genai

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class RedditDemandAnalyzer:
    def __init__(self):
        # Check for Gemini API key
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.ai_enabled = False
        
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel("gemini-1.5-flash")
                self.ai_enabled = True
                logging.info("Gemini AI successfully enabled for analysis.")
            except Exception as e:
                logging.error(f"Failed to configure Gemini AI: {e}. Falling back to rule-based analysis.")
        else:
            logging.info("GEMINI_API_KEY not found. Operating in offline/rule-based mode.")

        # Keywords that indicate demand, problems, or questions
        self.pain_keywords = [
            r"\bhate\b", r"\bfrustrated\b", r"\btired of\b", r"\bsucks\b", 
            r"\bproblem with\b", r"\balternative to\b", r"\bexpensive\b",
            r"\boverpriced\b", r"\bbuggy\b", r"\bclunky\b", r"\bannoying\b",
            r"\bwish there was\b", r"\bis there an? app\b", r"\blooking for\b",
            r"\banyone know\b", r"\bhow do you guys\b", r"\bfrustration\b",
            r"\bpain point\b", r"\bdoes anyone have\b", r"\bmissing feature\b"
        ]

    def _calculate_post_relevance(self, title: str, text: str) -> float:
        """
        Calculates a relevance score from 0.0 to 1.0 based on keyword density.
        """
        content = (title + " " + text).lower()
        matches = 0
        for keyword in self.pain_keywords:
            if re.search(keyword, content):
                matches += 1
                
        # Scale to max of 1.0 based on matches
        return min(1.0, matches / 4.0)

    def rule_based_analyze(self, posts: list) -> dict:
        """
        Performs rule-based NLP analysis on the scraped posts.
        Returns a compiled report dictionary.
        """
        if not posts:
            return {
                "demand_score": 0,
                "total_relevant_posts": 0,
                "volume_level": "None",
                "pain_points": [],
                "competitors": [],
                "opportunities": ["No data found to evaluate opportunities."]
            }

        analyzed_posts = []
        total_score_weight = 0.0
        total_relevance = 0.0
        
        pain_point_sentences = []
        competitor_mentions = set()
        
        # Simple competitor extraction regex
        competitor_keywords = ["notion", "trello", "jira", "hubspot", "salesforce", "excel", 
                               "sheets", "slack", "zoom", "monday.com", "asana", "airtable", 
                               "clickup", "todoist", "evernote", "intercom", "stripe"]

        for post in posts:
            content = (post["title"] + " " + post["selftext"]).lower()
            relevance = self._calculate_post_relevance(post["title"], post["selftext"])
            
            # Find competitor names mentioned
            for comp in competitor_keywords:
                if re.search(r'\b' + re.escape(comp) + r'\b', content):
                    competitor_mentions.add(comp.capitalize())
            
            # Extract sentences containing pain keywords for preview
            sentences = re.split(r'[.!?\n]', post["selftext"])
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue
                for keyword in self.pain_keywords:
                    if re.search(keyword, sentence.lower()) and len(sentence) > 15 and len(sentence) < 150:
                        pain_point_sentences.append({
                            "text": sentence,
                            "permalink": post["permalink"],
                            "subreddit": post["subreddit"]
                        })
                        break
            
            # Weight is based on post popularity (score + comments)
            weight = max(1.0, float(post["score"] + post["num_comments"]))
            total_score_weight += weight
            total_relevance += (relevance * weight)
            
            analyzed_posts.append({
                **post,
                "relevance": relevance,
                "category": "Pain Point" if relevance > 0.4 else "General Discussion"
            })

        # Calculate average weighted relevance
        avg_relevance = (total_relevance / total_score_weight) if total_score_weight > 0 else 0.0
        
        # Calculate volume metrics
        post_count = len(posts)
        volume_factor = min(1.0, post_count / 15.0)  # max volume at 15 posts
        
        # Final Demand Score (0 to 100)
        # Combines the average relevance of the content and the volume of discussion
        demand_score = int((avg_relevance * 60.0) + (volume_factor * 40.0))
        demand_score = min(100, max(0, demand_score))
        
        # Volume classification
        if post_count >= 15:
            volume_level = "High"
        elif post_count >= 6:
            volume_level = "Moderate"
        elif post_count >= 1:
            volume_level = "Low"
        else:
            volume_level = "None"

        # Unique key pain points (top 5)
        unique_pain_points = []
        seen_texts = set()
        for p in pain_point_sentences:
            cleaned = p["text"].strip().lower()
            if cleaned not in seen_texts:
                seen_texts.add(cleaned)
                unique_pain_points.append(p)
                if len(unique_pain_points) >= 5:
                    break

        return {
            "demand_score": demand_score,
            "total_relevant_posts": post_count,
            "volume_level": volume_level,
            "pain_points": unique_pain_points,
            "competitors": list(competitor_mentions),
            "opportunities": [
                f"Address user frustrations specifically discussed in r/{(posts[0]['subreddit']) if posts else 'SideProject'}.",
                "Build a simplified, highly-focused alternative avoiding features labeled as 'bloated'.",
                "Create a tool with lower/more transparent pricing to compete with legacy SaaS models."
            ],
            "posts_details": analyzed_posts
        }

    def ai_analyze(self, posts: list, query: str) -> dict:
        """
        Uses Gemini to perform advanced semantic analysis on the scraped posts.
        """
        if not self.ai_enabled:
            return self.rule_based_analyze(posts)

        # First generate the rule-based report for baseline metrics
        baseline = self.rule_based_analyze(posts)
        
        if not posts:
            return baseline

        # Compile posts content to send to Gemini
        posts_summary = []
        for i, post in enumerate(posts[:15]): # Limit to top 15 posts to keep token size low
            posts_summary.append(
                f"Post #{i+1} | Subreddit: r/{post['subreddit']} | Title: {post['title']}\n"
                f"Content: {post['selftext'][:400]}...\n"
                f"URL: {post['permalink']}\n"
                f"---"
            )
        
        compiled_posts = "\n".join(posts_summary)
        
        prompt = f"""
        You are an expert startup product analyst. Analyze the following Reddit threads searching for demand for the concept/keyword: '{query}'.
        
        Here are the Reddit posts:
        {compiled_posts}
        
        Task:
        1. Extract the main USER FRUSTRATIONS and PAIN POINTS. Be highly specific and cite user complaints.
        2. Identify any COMPETITORS mentioned in the text (e.g. existing products, websites, or workarounds).
        3. Brainstorm 3 distinct, high-value PRODUCT OPPORTUNITIES or features that would solve these frustrations.
        4. Give a qualitative explanation of the market demand: is it weak, moderate, or strong? Why?
        
        Output your analysis strictly in JSON format with the following keys:
        {{
            "pain_points": [
                {{"text": "detailed summary of frustration", "permalink": "reddit url of the most relevant post from the input"}}
            ],
            "competitors": ["competitor name 1", "competitor name 2"],
            "opportunities": ["product idea or key feature 1", "product idea or key feature 2", "product idea or key feature 3"],
            "demand_explanation": "A paragraph explaining the qualitative market demand based on the threads."
        }}
        
        Respond with ONLY the JSON object. Do not include markdown wraps like ```json.
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Remove any possible markdown blocks if AI ignored instructions
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            ai_data = json.loads(response_text)
            
            # Map permalinks back if missing or generic
            ai_pain_points = []
            for p in ai_data.get("pain_points", []):
                link = p.get("permalink", "")
                if not link.startswith("http"):
                    # Fallback to the first post permalink
                    link = posts[0]["permalink"] if posts else ""
                
                ai_pain_points.append({
                    "text": p.get("text", ""),
                    "permalink": link,
                    "subreddit": posts[0]["subreddit"] if posts else "SideProject"
                })

            return {
                "demand_score": baseline["demand_score"],
                "total_relevant_posts": baseline["total_relevant_posts"],
                "volume_level": baseline["volume_level"],
                "pain_points": ai_pain_points,
                "competitors": ai_data.get("competitors", []),
                "opportunities": ai_data.get("opportunities", []),
                "demand_explanation": ai_data.get("demand_explanation", ""),
                "posts_details": baseline["posts_details"]
            }
        except Exception as e:
            logging.error(f"Gemini API analysis failed: {e}. Falling back to rule-based analysis.")
            return baseline

if __name__ == "__main__":
    # Quick manual test
    analyzer = RedditDemandAnalyzer()
    dummy_posts = [
        {
            "id": "1",
            "title": "I am so frustrated with existing CRMs, they suck",
            "selftext": "Every tool like Salesforce or HubSpot is way too expensive and clunky. I hate setting up complex sales pipelines when I just want a simple personal CRM to remember to email friends.",
            "score": 15,
            "num_comments": 4,
            "permalink": "https://reddit.com/r/SideProject/comments/1",
            "subreddit": "SideProject"
        }
    ]
    report = analyzer.rule_based_analyze(dummy_posts)
    print(f"Demand Score: {report['demand_score']}")
    print(f"Pain Points: {report['pain_points']}")
    print(f"Competitors: {report['competitors']}")
