"""
Data collection manager to orchestrate Twitter and Reddit data collection
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from pathlib import Path
import json

from .twitter_collector import TwitterCollector
from .reddit_collector import RedditCollector


class DataManager:
    """
    Manager class to coordinate data collection from multiple sources
    """
    
    def __init__(self, config: Dict[str, Any], logger):
        """
        Initialize data manager
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config
        self.logger = logger
        self.twitter_collector = TwitterCollector(config, logger)
        self.reddit_collector = RedditCollector(config, logger)
        
    def setup_twitter(self, username: str = None, email: str = None, 
                     password: str = None, cookies_file: str = "cookies.json"):
        """
        Setup Twitter collector
        
        Args:
            username: Twitter username
            email: Twitter email
            password: Twitter password
            cookies_file: Path to cookies file
        """
        if self.config.get('twitter', {}).get('enabled', True):
            self.twitter_collector.authenticate(username, email, password, cookies_file)
    
    def setup_reddit(self, client_id: str = None, client_secret: str = None, 
                    user_agent: str = None):
        """
        Setup Reddit collector
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string
        """
        if self.config.get('reddit', {}).get('enabled', True):
            self.reddit_collector.authenticate(client_id, client_secret, user_agent)
    
    def collect_all_data(self, stocks: List[str] = None, start_date: datetime = None, 
                        end_date: datetime = None):
        """
        Collect data from all sources for all stocks
        
        Args:
            stocks: List of stock symbols (if None, uses config)
            start_date: Start date (if None, uses config)
            end_date: End date (if None, uses config)
        """
        # Get stocks from config if not provided
        if stocks is None:
            stocks = self.config.get('stocks', [])
        
        # Get timeframe from config if not provided
        if start_date is None or end_date is None:
            timeframe = self.config.get('timeframe', {})
            if start_date is None:
                start_date_str = timeframe.get('start_date')
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d') if start_date_str else datetime.now() - timedelta(days=365*5)
            if end_date is None:
                end_date_str = timeframe.get('end_date')
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d') if end_date_str else datetime.now()
        
        self.logger.info(f"Starting data collection for {len(stocks)} stocks")
        self.logger.info(f"Date range: {start_date.date()} to {end_date.date()}")
        
        results = {
            'stocks': stocks,
            'start_date': str(start_date.date()),
            'end_date': str(end_date.date()),
            'twitter': {},
            'reddit': {}
        }
        
        for stock in stocks:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"Processing {stock}")
            self.logger.info(f"{'='*60}")
            
            # Collect Twitter data
            if self.config.get('twitter', {}).get('enabled', True):
                try:
                    self.twitter_collector.collect_and_save(stock, start_date, end_date)
                    results['twitter'][stock] = 'success'
                except Exception as e:
                    self.logger.error(f"Failed to collect Twitter data for {stock}: {str(e)}")
                    results['twitter'][stock] = f'failed: {str(e)}'
            
            # Collect Reddit data
            if self.config.get('reddit', {}).get('enabled', True):
                try:
                    self.reddit_collector.collect_and_save(stock, start_date, end_date)
                    results['reddit'][stock] = 'success'
                except Exception as e:
                    self.logger.error(f"Failed to collect Reddit data for {stock}: {str(e)}")
                    results['reddit'][stock] = f'failed: {str(e)}'
        
        # Save summary
        self._save_collection_summary(results)
        
        self.logger.info(f"\n{'='*60}")
        self.logger.info("Data collection completed!")
        self.logger.info(f"{'='*60}")
        
        return results
    
    def _save_collection_summary(self, results: Dict[str, Any]):
        """
        Save collection summary to file
        
        Args:
            results: Results dictionary
        """
        try:
            data_dir = self.config.get('storage', {}).get('data_dir', 'data')
            Path(data_dir).mkdir(parents=True, exist_ok=True)
            
            summary_file = Path(data_dir) / f"collection_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(summary_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            self.logger.info(f"Collection summary saved to {summary_file}")
            
        except Exception as e:
            self.logger.error(f"Failed to save collection summary: {str(e)}")
    
    def get_data_statistics(self):
        """
        Get statistics about collected data
        
        Returns:
            Dictionary with data statistics
        """
        stats = {
            'twitter': {},
            'reddit': {}
        }
        
        # Twitter stats
        twitter_dir = Path(self.config.get('storage', {}).get('twitter_dir', 'data/twitter'))
        if twitter_dir.exists():
            for file in twitter_dir.glob('*.json'):
                try:
                    with open(file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    stats['twitter'][file.stem] = len(data)
                except Exception as e:
                    self.logger.error(f"Error reading {file}: {str(e)}")
        
        # Reddit stats
        reddit_dir = Path(self.config.get('storage', {}).get('reddit_dir', 'data/reddit'))
        if reddit_dir.exists():
            for file in reddit_dir.glob('*.json'):
                try:
                    with open(file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    stats['reddit'][file.stem] = len(data)
                except Exception as e:
                    self.logger.error(f"Error reading {file}: {str(e)}")
        
        return stats
