"""
Main script for data collection
"""
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.utils.logger import setup_logger
from src.utils.config_loader import load_config
from src.data_collection.data_manager import DataManager


def main():
    """
    Main function to run data collection
    """
    # Setup logger
    logger = setup_logger('data_collection', log_dir='logs')
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config = load_config('config/config.yaml')
        
        # Initialize data manager
        logger.info("Initializing data manager...")
        manager = DataManager(config, logger)
        
        # Setup Twitter (you need to provide credentials)
        # Option 1: Use existing cookies
        logger.info("Setting up Twitter collector...")
        try:
            manager.setup_twitter(cookies_file="cookies.json")
        except:
            # Option 2: Login with credentials (uncomment and fill in)
            # manager.setup_twitter(
            #     username="your_twitter_username",
            #     email="your_twitter_email",
            #     password="your_twitter_password",
            #     cookies_file="cookies.json"
            # )
            logger.warning("Twitter authentication skipped - please configure credentials")
        
        # Setup Reddit (you need to provide API credentials)
        logger.info("Setting up Reddit collector...")
        try:
            manager.setup_reddit()  # Uses credentials from config.yaml
        except:
            # Or provide credentials directly:
            # manager.setup_reddit(
            #     client_id="your_client_id",
            #     client_secret="your_client_secret",
            #     user_agent="your_user_agent"
            # )
            logger.warning("Reddit authentication skipped - please configure credentials")
        
        # Collect data for all stocks
        logger.info("Starting data collection...")
        results = manager.collect_all_data()
        
        # Print statistics
        logger.info("\nData Collection Summary:")
        stats = manager.get_data_statistics()
        
        logger.info("\nTwitter data:")
        for key, count in stats['twitter'].items():
            logger.info(f"  {key}: {count} items")
        
        logger.info("\nReddit data:")
        for key, count in stats['reddit'].items():
            logger.info(f"  {key}: {count} items")
        
        logger.info("\nData collection completed successfully!")
        
    except Exception as e:
        logger.error(f"Data collection failed: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
