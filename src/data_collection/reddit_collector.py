"""
Reddit data collector using PRAW
"""
import praw
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import time

from .base_collector import BaseCollector


class RedditCollector(BaseCollector):
    """
    Collector for Reddit data using PRAW
    """
    
    def __init__(self, config: Dict[str, Any], logger):
        """
        Initialize Reddit collector
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        super().__init__(config, logger)
        self.reddit_config = config.get('reddit', {})
        self.reddit = None
        self.subreddits = self.reddit_config.get('subreddits', [])
        self.max_posts = self.reddit_config.get('max_posts_per_stock', 1000)
        self.max_comments = self.reddit_config.get('max_comments_per_post', 50)
        
    def authenticate(self, client_id: str = None, client_secret: str = None, 
                    user_agent: str = None):
        """
        Authenticate with Reddit API
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string
        """
        # Use provided credentials or fall back to config
        client_id = client_id or self.reddit_config.get('client_id')
        client_secret = client_secret or self.reddit_config.get('client_secret')
        user_agent = user_agent or self.reddit_config.get('user_agent')
        
        if not all([client_id, client_secret, user_agent]):
            raise ValueError("Reddit API credentials required: client_id, client_secret, user_agent")
        
        try:
            self.logger.info("Authenticating with Reddit API...")
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
            
            # Test authentication
            self.reddit.user.me()
            self.logger.info("Successfully authenticated with Reddit API")
            
        except Exception as e:
            self.logger.error(f"Reddit authentication failed: {str(e)}")
            raise
    
    def collect_data(self, stock_symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Collect Reddit posts and comments for a specific stock symbol
        
        Args:
            stock_symbol: Stock ticker symbol (e.g., 'AAPL')
            start_date: Start date for data collection
            end_date: End date for data collection
            
        Returns:
            List of Reddit post/comment data dictionaries
        """
        if not self.reddit:
            raise RuntimeError("Reddit client not authenticated. Call authenticate() first.")
        
        self.logger.info(f"Collecting Reddit data for ${stock_symbol} from {start_date.date()} to {end_date.date()}")
        
        all_data = []
        
        # Convert dates to timestamps
        start_timestamp = int(start_date.timestamp())
        end_timestamp = int(end_date.timestamp())
        
        # Search terms
        search_queries = [
            f"${stock_symbol}",
            f"{stock_symbol} stock",
            stock_symbol,
        ]
        
        for subreddit_name in self.subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                self.logger.info(f"Searching r/{subreddit_name}...")
                
                for query in search_queries:
                    posts_data = self._search_subreddit(
                        subreddit, query, start_timestamp, end_timestamp
                    )
                    all_data.extend(posts_data)
                    self.logger.info(f"Collected {len(posts_data)} items from r/{subreddit_name} for query: {query}")
                    
                    # Rate limiting
                    time.sleep(1)
                    
            except Exception as e:
                self.logger.error(f"Error collecting from r/{subreddit_name}: {str(e)}")
                continue
        
        # Remove duplicates
        unique_data = self._remove_duplicates(all_data)
        self.logger.info(f"Total unique Reddit items collected for ${stock_symbol}: {len(unique_data)}")
        
        return unique_data
    
    def _search_subreddit(self, subreddit, query: str, start_timestamp: int, 
                         end_timestamp: int) -> List[Dict[str, Any]]:
        """
        Search a specific subreddit for posts
        
        Args:
            subreddit: PRAW Subreddit object
            query: Search query
            start_timestamp: Start timestamp
            end_timestamp: End timestamp
            
        Returns:
            List of post and comment dictionaries
        """
        data = []
        posts_collected = 0
        
        try:
            # Search posts
            for post in subreddit.search(query, limit=self.max_posts, time_filter='all'):
                # Filter by date
                if start_timestamp <= post.created_utc <= end_timestamp:
                    # Add post data
                    post_data = self._parse_post(post)
                    data.append(post_data)
                    
                    # Collect comments
                    comments_data = self._collect_comments(post)
                    data.extend(comments_data)
                    
                    posts_collected += 1
                    
                    if posts_collected >= self.max_posts:
                        break
                    
        except Exception as e:
            self.logger.error(f"Error searching subreddit: {str(e)}")
        
        return data
    
    def _parse_post(self, post) -> Dict[str, Any]:
        """
        Parse Reddit post to dictionary
        
        Args:
            post: PRAW Submission object
            
        Returns:
            Dictionary with post data
        """
        return {
            'id': post.id,
            'type': 'post',
            'title': post.title,
            'text': post.selftext,
            'author': str(post.author) if post.author else '[deleted]',
            'created_utc': datetime.fromtimestamp(post.created_utc).isoformat(),
            'subreddit': str(post.subreddit),
            'score': post.score,
            'upvote_ratio': post.upvote_ratio,
            'num_comments': post.num_comments,
            'url': post.url,
            'permalink': f"https://reddit.com{post.permalink}",
            'is_self': post.is_self,
            'link_flair_text': post.link_flair_text,
            'source': 'reddit'
        }
    
    def _collect_comments(self, post) -> List[Dict[str, Any]]:
        """
        Collect comments from a post
        
        Args:
            post: PRAW Submission object
            
        Returns:
            List of comment dictionaries
        """
        comments_data = []
        
        try:
            # Expand all comments
            post.comments.replace_more(limit=0)
            
            # Get all comments (flattened)
            all_comments = post.comments.list()
            
            for comment in all_comments[:self.max_comments]:
                try:
                    comment_dict = self._parse_comment(comment, post.id)
                    comments_data.append(comment_dict)
                except Exception as e:
                    self.logger.debug(f"Error parsing comment: {str(e)}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error collecting comments: {str(e)}")
        
        return comments_data
    
    def _parse_comment(self, comment, post_id: str) -> Dict[str, Any]:
        """
        Parse Reddit comment to dictionary
        
        Args:
            comment: PRAW Comment object
            post_id: ID of parent post
            
        Returns:
            Dictionary with comment data
        """
        return {
            'id': comment.id,
            'type': 'comment',
            'post_id': post_id,
            'text': comment.body,
            'author': str(comment.author) if comment.author else '[deleted]',
            'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat(),
            'subreddit': str(comment.subreddit),
            'score': comment.score,
            'is_submitter': comment.is_submitter,
            'parent_id': comment.parent_id,
            'permalink': f"https://reddit.com{comment.permalink}",
            'source': 'reddit'
        }
    
    def _remove_duplicates(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate items based on ID
        
        Args:
            data: List of data dictionaries
            
        Returns:
            List of unique items
        """
        seen_ids = set()
        unique_data = []
        
        for item in data:
            item_id = item.get('id')
            if item_id and item_id not in seen_ids:
                seen_ids.add(item_id)
                unique_data.append(item)
        
        return unique_data
    
    def collect_and_save(self, stock_symbol: str, start_date: datetime, end_date: datetime):
        """
        Collect Reddit data and save to file
        
        Args:
            stock_symbol: Stock ticker symbol
            start_date: Start date for collection
            end_date: End date for collection
        """
        data = self.collect_data(stock_symbol, start_date, end_date)
        
        if data:
            reddit_dir = self.storage_config.get('reddit_dir', 'data/reddit')
            filename = f"{stock_symbol}_reddit_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.json"
            self.save_data(data, filename, reddit_dir)
