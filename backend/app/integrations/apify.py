"""Apify Twitter scraper integration."""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import httpx
from app.config import settings


class ApifyClient:
    """Client for Apify Twitter Scraper API."""

    BASE_URL = "https://api.apify.com/v2"
    ACTOR_ID = "apidojo~tweet-scraper"  # Tweet Scraper V2

    def __init__(self):
        """Initialize Apify client."""
        self.api_key = settings.apify_api_key
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        self.client = httpx.AsyncClient(timeout=60.0)

    async def scrape_tweets(
        self,
        search_query: str,
        max_tweets: int = 100,
        days_back: int = 1,
    ) -> tuple[List[Dict], int]:
        """
        Scrape tweets for a given search query.

        Args:
            search_query: Twitter search query (e.g., "GPT-4 OR ChatGPT")
            max_tweets: Maximum number of tweets to retrieve
            days_back: Number of days to look back

        Returns:
            Tuple of (list of tweet dictionaries, total tweets found)
        """
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)

        # Apify actor input
        run_input = {
            "searchTerms": [search_query],
            "maxTweets": max_tweets,
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "sort": "Latest",
            "tweetLanguage": "en",
            "addUserInfo": True,
        }

        try:
            # Start the actor run
            run_response = await self._start_actor_run(run_input)
            run_id = run_response.get("data", {}).get("id")

            if not run_id:
                raise ValueError("Failed to start Apify actor run")

            # Wait for the run to complete
            await self._wait_for_completion(run_id)

            # Get the results
            raw_tweets = await self._get_dataset_items(run_id)

            # Normalize tweets
            normalized_tweets = self._normalize_tweets(raw_tweets)

            # Total found = number of raw tweets returned by Apify
            # This is our volume signal (up to max_tweets)
            total_found = len(raw_tweets)

            return normalized_tweets, total_found

        except Exception as e:
            print(f"Error scraping tweets: {e}")
            raise

    async def _start_actor_run(self, run_input: Dict) -> Dict:
        """Start an Apify actor run."""
        url = f"{self.BASE_URL}/acts/{self.ACTOR_ID}/runs"

        response = await self.client.post(
            url,
            headers=self.headers,
            json=run_input,
        )
        response.raise_for_status()
        return response.json()

    async def _wait_for_completion(
        self,
        run_id: str,
        max_wait_seconds: int = 300,
        poll_interval: int = 5,
    ) -> None:
        """Wait for an actor run to complete."""
        url = f"{self.BASE_URL}/actor-runs/{run_id}"
        elapsed = 0

        while elapsed < max_wait_seconds:
            response = await self.client.get(url, headers=self.headers)
            response.raise_for_status()

            data = response.json()
            status = data.get("data", {}).get("status")

            if status == "SUCCEEDED":
                return
            elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                raise Exception(f"Actor run {status}")

            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

        raise TimeoutError(f"Actor run did not complete within {max_wait_seconds}s")

    async def _get_dataset_items(self, run_id: str) -> List[Dict]:
        """Get dataset items from a completed run."""
        url = f"{self.BASE_URL}/actor-runs/{run_id}/dataset/items"

        response = await self.client.get(url, headers=self.headers)
        response.raise_for_status()

        return response.json()

    def _normalize_tweets(self, raw_tweets: List[Dict]) -> List[Dict]:
        """
        Normalize Apify tweet data to our schema.

        Expected raw tweet format from Apify may vary, so we handle common fields.
        """
        normalized = []

        print(f"\n[DEBUG] Normalizing {len(raw_tweets)} tweets")
        if raw_tweets and len(raw_tweets) > 0:
            print(f"[DEBUG] Sample tweet keys: {list(raw_tweets[0].keys())}")
            print(f"[DEBUG] Sample tweet data: {raw_tweets[0]}")

        for tweet in raw_tweets:
            try:
                # Handle various field name variations from different actors
                tweet_id = (tweet.get("id") or tweet.get("tweet_id") or
                           tweet.get("id_str") or tweet.get("rest_id") or 0)

                text = (tweet.get("text") or tweet.get("full_text") or
                       tweet.get("content") or "")

                author_data = tweet.get("author", {})
                if isinstance(author_data, dict):
                    author = author_data.get("userName") or author_data.get("screen_name") or author_data.get("username") or ""
                else:
                    author = tweet.get("user_name") or tweet.get("author_name") or tweet.get("username") or ""

                likes = int(tweet.get("likeCount", 0) or tweet.get("likes", 0) or
                           tweet.get("favorite_count", 0) or tweet.get("favoriteCount", 0) or 0)

                retweets = int(tweet.get("retweetCount", 0) or tweet.get("retweets", 0) or
                              tweet.get("retweet_count", 0) or 0)

                replies = int(tweet.get("replyCount", 0) or tweet.get("replies", 0) or
                             tweet.get("reply_count", 0) or 0)

                created_at = self._parse_date(tweet.get("createdAt") or tweet.get("created_at") or
                                              tweet.get("timestamp") or None)

                url = tweet.get("url") or tweet.get("link") or ""

                normalized_tweet = {
                    "id": int(tweet_id) if tweet_id else 0,
                    "text": text,
                    "author": author,
                    "created_at": created_at,
                    "likes": likes,
                    "retweets": retweets,
                    "replies": replies,
                    "url": url,
                }

                if not text or tweet_id == 0:
                    print(f"[WARN] Skipping tweet with missing data: id={tweet_id}, text_len={len(text)}")
                    continue

                normalized.append(normalized_tweet)
            except Exception as e:
                print(f"[ERROR] Error normalizing tweet: {e}")
                print(f"[ERROR] Tweet data: {tweet}")
                continue

        print(f"[DEBUG] Successfully normalized {len(normalized)}/{len(raw_tweets)} tweets\n")
        return normalized

    def _parse_date(self, date_str: Optional[str]) -> datetime:
        """Parse date string to datetime."""
        if not date_str:
            return datetime.utcnow()

        try:
            # Try ISO format first
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except:
            try:
                # Try common Twitter format
                return datetime.strptime(date_str, "%a %b %d %H:%M:%S %z %Y")
            except:
                return datetime.utcnow()

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
