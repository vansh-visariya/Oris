"""
Configuration loader utility
"""
import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to config file
        
    Returns:
        Configuration dictionary
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    return config


def get_stock_symbols(config: Dict[str, Any]) -> list:
    """
    Get list of stock symbols from config
    
    Args:
        config: Configuration dictionary
        
    Returns:
        List of stock symbols
    """
    return config.get('stocks', [])


def get_timeframe(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get timeframe configuration
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Timeframe configuration
    """
    return config.get('timeframe', {})
