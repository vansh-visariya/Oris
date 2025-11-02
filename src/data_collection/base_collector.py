"""
Base class for data collectors
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any
import json
from pathlib import Path


class BaseCollector(ABC):
    """
    Abstract base class for data collectors
    """
    
    def __init__(self, config: Dict[str, Any], logger):
        """
        Initialize base collector
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config
        self.logger = logger
        self.storage_config = config.get('storage', {})
        
    @abstractmethod
    def collect_data(self, stock_symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Collect data for a specific stock symbol
        
        Args:
            stock_symbol: Stock ticker symbol
            start_date: Start date for data collection
            end_date: End date for data collection
            
        Returns:
            List of collected data items
        """
        pass
    
    @abstractmethod
    def authenticate(self):
        """
        Authenticate with the data source
        """
        pass
    
    def save_data(self, data: List[Dict[str, Any]], filename: str, directory: str):
        """
        Save collected data to JSON file
        
        Args:
            data: List of data items to save
            filename: Name of the output file
            directory: Directory to save the file
        """
        # Create directory if it doesn't exist
        Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Full path
        filepath = Path(directory) / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            
            self.logger.info(f"Saved {len(data)} items to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving data to {filepath}: {str(e)}")
            raise
    
    def load_data(self, filename: str, directory: str) -> List[Dict[str, Any]]:
        """
        Load data from JSON file
        
        Args:
            filename: Name of the file to load
            directory: Directory containing the file
            
        Returns:
            List of data items
        """
        filepath = Path(directory) / filename
        
        if not filepath.exists():
            self.logger.warning(f"File not found: {filepath}")
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.info(f"Loaded {len(data)} items from {filepath}")
            return data
            
        except Exception as e:
            self.logger.error(f"Error loading data from {filepath}: {str(e)}")
            raise
