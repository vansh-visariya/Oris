"""
Twitter data collector using twikit
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from twikit import Client
from twikit.errors import TooManyRequests
import time
from pathlib import Path

from .base_collector import BaseCollector


class TwitterCollector(BaseCollector):
    """
    Collector for Twitter data using twikit
    """
    
    def __init__(self, config: Dict[str, Any], logger):
        """
        Initialize Twitter collector
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        super().__init__(config, logger)
        self.twitter_config = config.get('twitter', {})
        self.client = None
        self.max_tweets = self.twitter_config.get('max_tweets_per_stock', 1000)
        self.rate_limit_delay = self.twitter_config.get('rate_limit_delay', 2)
        self.language = self.twitter_config.get('language', 'en')
        
    def authenticate(self, username: str = None, email: str = None, password: str = None, 
                    cookies_file: str = "cookies.json"):
        """
        Authenticate with Twitter
        
        Args:
            username: Twitter username
            email: Twitter email
            password: Twitter password
            cookies_file: Path to cookies file for session persistence
        """
        self.client = Client(language=self.language)
        
        cookies_path = Path(cookies_file)
        
        try:
            # Try to load existing cookies
            if cookies_path.exists():
                self.logger.info("Loading existing Twitter session from cookies...")
                self.client.load_cookies(str(cookies_path))
                self.logger.info("Successfully loaded Twitter session")
            else:
                # Login with credentials
                if not all([username, email, password]):
                    raise ValueError("Username, email, and password required for initial login")
                
                self.logger.info("Logging in to Twitter...")
                asyncio.run(self.client.login(
                    auth_info_1=username,
                    auth_info_2=email,
                    password=password
                ))
                
                # Save cookies for future use
                self.client.save_cookies(str(cookies_path))
                self.logger.info("Successfully logged in and saved session")
                
        except Exception as e:
            self.logger.error(f"Authentication failed: {str(e)}")
            raise
    
    def collect_data(self, stock_symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Collect tweets for a specific stock symbol
        
        Args:
            stock_symbol: Stock ticker symbol (e.g., 'AAPL')
            start_date: Start date for data collection
            end_date: End date for data collection
            
        Returns:
            List of tweet data dictionaries
        """
        if not self.client:
            raise RuntimeError("Client not authenticated. Call authenticate() first.")
        
        self.logger.info(f"Collecting tweets for ${stock_symbol} from {start_date.date()} to {end_date.date()}")
        
        collected_tweets = []
        search_queries = [
            f"${stock_symbol}",
            f"${stock_symbol} stock",
            f"{stock_symbol} trading",
        ]
        
        for query in search_queries:
            try:
                tweets = self._search_tweets(query, start_date, end_date)
                collected_tweets.extend(tweets)
                self.logger.info(f"Collected {len(tweets)} tweets for query: {query}")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.error(f"Error collecting tweets for query '{query}': {str(e)}")
                continue
        
        # Remove duplicates based on tweet ID
        unique_tweets = self._remove_duplicates(collected_tweets)
        self.logger.info(f"Total unique tweets collected for ${stock_symbol}: {len(unique_tweets)}")
        
        return unique_tweets
    
    def _search_tweets(self, query: str, start_date: datetime, end_date: datetime, 
                      max_tweets: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search for tweets matching a query
        
        Args:
            query: Search query
            start_date: Start date
            end_date: End date
            max_tweets: Maximum number of tweets to collect
            
        Returns:
            List of tweet dictionaries
        """
        if max_tweets is None:
            max_tweets = self.max_tweets
        
        tweets_data = []
        
        try:
            # Build search query with date filters
            search_query = f"{query} lang:{self.language}"
            
            self.logger.info(f"Searching for: {search_query}")
            
            # Search tweets (twikit uses async)
            tweets = asyncio.run(self._async_search_tweets(search_query, max_tweets))
            
            for tweet in tweets:
                # Filter by date
                tweet_date = tweet.created_at
                if isinstance(tweet_date, str):
                    tweet_date = datetime.strptime(tweet_date, '%a %b %d %H:%M:%S %z %Y')
                
                # Make tweet_date offset-naive for comparison
                if tweet_date.tzinfo is not None:
                    tweet_date = tweet_date.replace(tzinfo=None)
                
                if start_date <= tweet_date <= end_date:
                    tweet_dict = self._parse_tweet(tweet)
                    tweets_data.append(tweet_dict)
            
        except TooManyRequests as e:
            self.logger.warning(f"Rate limit hit. Waiting before retrying...")
            time.sleep(60)  # Wait 1 minute
            
        except Exception as e:
            self.logger.error(f"Error in tweet search: {str(e)}")
        
        return tweets_data
    
    async def _async_search_tweets(self, query: str, max_tweets: int):
        """
        Async search for tweets
        
        Args:
            query: Search query
            max_tweets: Maximum tweets to retrieve
            
        Returns:
            List of tweet objects
        """
        tweets = await self.client.search_tweet(query, product='Latest')
        all_tweets = []
        
        while len(all_tweets) < max_tweets:
            all_tweets.extend(tweets)
            
            if not tweets:
                break
            
            # Get next batch
            try:
                tweets = await tweets.next()
                await asyncio.sleep(self.rate_limit_delay)
            except:
                break
        
        return all_tweets[:max_tweets]
    
    def _parse_tweet(self, tweet) -> Dict[str, Any]:
        """
        Parse tweet object to dictionary
        
        Args:
            tweet: Tweet object from twikit
            
        Returns:
            Dictionary with tweet data
        """
        return {
            'id': tweet.id,
            'text': tweet.text,
            'created_at': str(tweet.created_at),
            'user_id': tweet.user.id if tweet.user else None,
            'username': tweet.user.screen_name if tweet.user else None,
            'user_followers': tweet.user.followers_count if tweet.user else 0,
            'retweet_count': tweet.retweet_count,
            'favorite_count': tweet.favorite_count,
            'reply_count': tweet.reply_count,
            'quote_count': tweet.quote_count if hasattr(tweet, 'quote_count') else 0,
            'is_retweet': hasattr(tweet, 'retweeted_tweet') and tweet.retweeted_tweet is not None,
            'hashtags': [tag.get('text', '') for tag in (tweet.entities.get('hashtags', []) if hasattr(tweet, 'entities') else [])],
            'urls': [url.get('expanded_url', '') for url in (tweet.entities.get('urls', []) if hasattr(tweet, 'entities') else [])],
            'source': 'twitter'
        }
    
    def _remove_duplicates(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate tweets based on tweet ID
        
        Args:
            tweets: List of tweet dictionaries
            
        Returns:
            List of unique tweets
        """
        seen_ids = set()
        unique_tweets = []
        
        for tweet in tweets:
            tweet_id = tweet.get('id')
            if tweet_id and tweet_id not in seen_ids:
                seen_ids.add(tweet_id)
                unique_tweets.append(tweet)
        
        return unique_tweets
    
    def collect_and_save(self, stock_symbol: str, start_date: datetime, end_date: datetime):
        """
        Collect tweets and save to file
        
        Args:
            stock_symbol: Stock ticker symbol
            start_date: Start date for collection
            end_date: End date for collection
        """
        tweets = self.collect_data(stock_symbol, start_date, end_date)
        
        if tweets:
            twitter_dir = self.storage_config.get('twitter_dir', 'data/twitter')
            filename = f"{stock_symbol}_twitter_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.json"
            self.save_data(tweets, filename, twitter_dir)
