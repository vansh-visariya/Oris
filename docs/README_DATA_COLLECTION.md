# Data Collection Guide

This guide explains how to collect Twitter and Reddit data for stock sentiment analysis.

## Overview

The data collection system supports:
- **Twitter** data collection using `twikit`
- **Reddit** data collection using `praw`
- Collection for 4 stocks (AAPL, GOOGL, MSFT, TSLA) over a 5-year timeframe
- Data saved in JSON format with proper structure

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Settings

Edit `config/config.yaml` to customize:
- Stock symbols
- Time frame
- Subreddits to search
- Maximum posts/tweets per stock
- Storage directories

### 3. Setup API Credentials

#### Twitter (Twikit)

Twikit requires Twitter account credentials. You have two options:

**Option A: Use existing cookies (recommended for subsequent runs)**
- If you have a `cookies.json` file from a previous session, place it in the root directory
- The system will automatically use it

**Option B: Login with credentials (first time)**
- Edit the `main.py` file and uncomment the Twitter authentication section
- Provide your Twitter username, email, and password
- The system will save cookies for future use

#### Reddit (PRAW)

1. Create a Reddit app at https://www.reddit.com/prefs/apps
2. Click "create another app" or "create app"
3. Select "script" as the app type
4. Fill in the details:
   - Name: Your app name
   - Redirect URI: http://localhost:8080
5. Copy the client ID (under the app name) and client secret

Then either:
- Update `config/config.yaml` with your credentials, OR
- Edit `main.py` to provide credentials directly

**For security**, you can also use environment variables:
```bash
# Copy the example file
cp .env.example .env

# Edit .env with your credentials
```

## Usage

### Basic Usage

Run the main data collection script:

```bash
python src/data_collection/main.py
```

This will:
1. Load configuration from `config/config.yaml`
2. Authenticate with Twitter and Reddit
3. Collect data for all configured stocks
4. Save data to JSON files in `data/twitter/` and `data/reddit/`

### Advanced Usage

You can also use the collectors programmatically:

```python
from src.utils.logger import setup_logger
from src.utils.config_loader import load_config
from src.data_collection import TwitterCollector, RedditCollector, DataManager
from datetime import datetime, timedelta

# Setup
logger = setup_logger('data_collection')
config = load_config('config/config.yaml')

# Create manager
manager = DataManager(config, logger)

# Setup collectors
manager.setup_twitter(
    username="your_username",
    email="your_email",
    password="your_password"
)
manager.setup_reddit(
    client_id="your_client_id",
    client_secret="your_client_secret",
    user_agent="your_user_agent"
)

# Collect data
end_date = datetime.now()
start_date = end_date - timedelta(days=365*5)  # 5 years

manager.collect_all_data(
    stocks=['AAPL', 'GOOGL', 'MSFT', 'TSLA'],
    start_date=start_date,
    end_date=end_date
)
```

### Individual Collectors

#### Twitter Only

```python
from src.data_collection import TwitterCollector
from datetime import datetime, timedelta

collector = TwitterCollector(config, logger)
collector.authenticate(username="...", email="...", password="...")

tweets = collector.collect_data(
    stock_symbol='AAPL',
    start_date=datetime(2020, 11, 2),
    end_date=datetime(2025, 11, 2)
)

# Save to file
collector.collect_and_save('AAPL', start_date, end_date)
```

#### Reddit Only

```python
from src.data_collection import RedditCollector
from datetime import datetime

collector = RedditCollector(config, logger)
collector.authenticate(
    client_id="...",
    client_secret="...",
    user_agent="..."
)

posts = collector.collect_data(
    stock_symbol='AAPL',
    start_date=datetime(2020, 11, 2),
    end_date=datetime(2025, 11, 2)
)

# Save to file
collector.collect_and_save('AAPL', start_date, end_date)
```

## Output Format

### Twitter Data Structure

```json
{
  "id": "1234567890",
  "text": "Tweet text here",
  "created_at": "2023-01-01T12:00:00",
  "user_id": "9876543210",
  "username": "twitter_user",
  "user_followers": 1000,
  "retweet_count": 10,
  "favorite_count": 50,
  "reply_count": 5,
  "quote_count": 2,
  "is_retweet": false,
  "hashtags": ["stocks", "trading"],
  "urls": ["https://example.com"],
  "source": "twitter"
}
```

### Reddit Data Structure

**Post:**
```json
{
  "id": "abc123",
  "type": "post",
  "title": "Post title",
  "text": "Post content",
  "author": "reddit_user",
  "created_utc": "2023-01-01T12:00:00",
  "subreddit": "wallstreetbets",
  "score": 100,
  "upvote_ratio": 0.95,
  "num_comments": 50,
  "url": "https://...",
  "permalink": "https://reddit.com/...",
  "is_self": true,
  "link_flair_text": "Discussion",
  "source": "reddit"
}
```

**Comment:**
```json
{
  "id": "def456",
  "type": "comment",
  "post_id": "abc123",
  "text": "Comment text",
  "author": "reddit_user",
  "created_utc": "2023-01-01T13:00:00",
  "subreddit": "wallstreetbets",
  "score": 25,
  "is_submitter": false,
  "parent_id": "t3_abc123",
  "permalink": "https://reddit.com/...",
  "source": "reddit"
}
```

## File Structure

Collected data is saved in the following structure:

```
data/
├── twitter/
│   ├── AAPL_twitter_20201102_20251102.json
│   ├── GOOGL_twitter_20201102_20251102.json
│   ├── MSFT_twitter_20201102_20251102.json
│   └── TSLA_twitter_20201102_20251102.json
├── reddit/
│   ├── AAPL_reddit_20201102_20251102.json
│   ├── GOOGL_reddit_20201102_20251102.json
│   ├── MSFT_reddit_20201102_20251102.json
│   └── TSLA_reddit_20201102_20251102.json
└── collection_summary_YYYYMMDD_HHMMSS.json
```

## Rate Limiting

The collectors implement rate limiting to avoid API restrictions:

- **Twitter**: 2-second delay between requests (configurable)
- **Reddit**: 1-second delay between subreddit searches
- Both handle rate limit errors gracefully with exponential backoff

## Troubleshooting

### Twitter Authentication Issues

- Ensure your Twitter account is not locked or restricted
- Try using cookies from a browser session
- Check that your credentials are correct

### Reddit API Issues

- Verify your Reddit app credentials
- Ensure your app is set to "script" type
- Check that you haven't exceeded Reddit's API rate limits

### No Data Collected

- Check the date range (data might not exist for very old dates)
- Verify the stock symbols are correct
- Check network connectivity
- Review logs in the `logs/` directory

## Logs

All activities are logged to:
- Console (INFO level and above)
- Log file in `logs/` directory (DEBUG level and above)

Check the log files for detailed information about the collection process and any errors.

## Best Practices

1. **Start Small**: Test with a shorter date range first
2. **Monitor Rate Limits**: Watch for rate limit warnings in logs
3. **Save Cookies**: Keep the Twitter cookies.json file for faster authentication
4. **Regular Backups**: Back up collected data regularly
5. **Check Data Quality**: Review collected data for completeness and accuracy

## Next Steps

After collecting data, you can:
1. Preprocess the text data
2. Perform sentiment analysis
3. Extract features for ML models
4. Correlate with stock price data
5. Build predictive models
