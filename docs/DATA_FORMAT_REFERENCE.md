# Sample Data Format Reference

This document shows example data structures for Twitter and Reddit collected data.

## Twitter Data Format

### Single Tweet Example

```json
{
  "id": "1234567890123456789",
  "text": "$AAPL looking strong today! Great earnings report. 🚀📈 #stocks #trading",
  "created_at": "2023-05-15 14:30:25+00:00",
  "user_id": "987654321",
  "username": "stock_trader_pro",
  "user_followers": 15420,
  "retweet_count": 45,
  "favorite_count": 238,
  "reply_count": 12,
  "quote_count": 8,
  "is_retweet": false,
  "hashtags": ["stocks", "trading"],
  "urls": ["https://example.com/earnings-report"],
  "source": "twitter"
}
```

### Array of Tweets (File Structure)

```json
[
  {
    "id": "1234567890123456789",
    "text": "$AAPL looking strong today!...",
    "created_at": "2023-05-15 14:30:25+00:00",
    "user_id": "987654321",
    "username": "stock_trader_pro",
    "user_followers": 15420,
    "retweet_count": 45,
    "favorite_count": 238,
    "reply_count": 12,
    "quote_count": 8,
    "is_retweet": false,
    "hashtags": ["stocks", "trading"],
    "urls": [],
    "source": "twitter"
  },
  {
    "id": "1234567890123456790",
    "text": "Apple stock prediction for Q3...",
    "created_at": "2023-05-15 15:45:10+00:00",
    "user_id": "123456789",
    "username": "market_analyst",
    "user_followers": 52300,
    "retweet_count": 120,
    "favorite_count": 567,
    "reply_count": 34,
    "quote_count": 15,
    "is_retweet": false,
    "hashtags": ["AAPL", "stockmarket"],
    "urls": ["https://example.com/analysis"],
    "source": "twitter"
  }
]
```

### Field Descriptions (Twitter)

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique tweet identifier |
| text | string | Full tweet text content |
| created_at | string (ISO 8601) | Tweet creation timestamp |
| user_id | string | Author's user ID |
| username | string | Author's username/handle |
| user_followers | integer | Author's follower count |
| retweet_count | integer | Number of retweets |
| favorite_count | integer | Number of likes/favorites |
| reply_count | integer | Number of replies |
| quote_count | integer | Number of quote tweets |
| is_retweet | boolean | Whether this is a retweet |
| hashtags | array | List of hashtags used |
| urls | array | List of URLs mentioned |
| source | string | Always "twitter" |

## Reddit Data Format

### Reddit Post Example

```json
{
  "id": "abc123def",
  "type": "post",
  "title": "AAPL Technical Analysis - Strong Buy Signal",
  "text": "After analyzing the charts, I see a clear bullish pattern forming...",
  "author": "technical_trader",
  "created_utc": "2023-05-15T14:30:25",
  "subreddit": "wallstreetbets",
  "score": 1250,
  "upvote_ratio": 0.92,
  "num_comments": 156,
  "url": "https://i.redd.it/abc123.png",
  "permalink": "https://reddit.com/r/wallstreetbets/comments/abc123/...",
  "is_self": true,
  "link_flair_text": "DD",
  "source": "reddit"
}
```

### Reddit Comment Example

```json
{
  "id": "xyz789ghi",
  "type": "comment",
  "post_id": "abc123def",
  "text": "Great analysis! I'm also bullish on AAPL long-term.",
  "author": "value_investor",
  "created_utc": "2023-05-15T15:22:10",
  "subreddit": "wallstreetbets",
  "score": 89,
  "is_submitter": false,
  "parent_id": "t3_abc123def",
  "permalink": "https://reddit.com/r/wallstreetbets/comments/abc123/.../xyz789ghi",
  "source": "reddit"
}
```

### Array of Reddit Data (File Structure)

```json
[
  {
    "id": "abc123def",
    "type": "post",
    "title": "AAPL Technical Analysis - Strong Buy Signal",
    "text": "After analyzing the charts...",
    "author": "technical_trader",
    "created_utc": "2023-05-15T14:30:25",
    "subreddit": "wallstreetbets",
    "score": 1250,
    "upvote_ratio": 0.92,
    "num_comments": 156,
    "url": "https://i.redd.it/abc123.png",
    "permalink": "https://reddit.com/r/wallstreetbets/comments/abc123/...",
    "is_self": true,
    "link_flair_text": "DD",
    "source": "reddit"
  },
  {
    "id": "xyz789ghi",
    "type": "comment",
    "post_id": "abc123def",
    "text": "Great analysis! I'm also bullish on AAPL long-term.",
    "author": "value_investor",
    "created_utc": "2023-05-15T15:22:10",
    "subreddit": "wallstreetbets",
    "score": 89,
    "is_submitter": false,
    "parent_id": "t3_abc123def",
    "permalink": "https://reddit.com/r/wallstreetbets/comments/abc123/.../xyz789ghi",
    "source": "reddit"
  },
  {
    "id": "def456ghi",
    "type": "post",
    "title": "Why AAPL is my top pick for 2024",
    "text": "Here are 5 reasons why...",
    "author": "long_term_holder",
    "created_utc": "2023-05-15T16:10:00",
    "subreddit": "stocks",
    "score": 542,
    "upvote_ratio": 0.88,
    "num_comments": 78,
    "url": "https://reddit.com/r/stocks/comments/def456/...",
    "permalink": "https://reddit.com/r/stocks/comments/def456/...",
    "is_self": true,
    "link_flair_text": "Discussion",
    "source": "reddit"
  }
]
```

### Field Descriptions (Reddit Posts)

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique post identifier |
| type | string | Always "post" for posts |
| title | string | Post title |
| text | string | Post body/selftext |
| author | string | Post author username |
| created_utc | string (ISO 8601) | Post creation timestamp |
| subreddit | string | Subreddit name |
| score | integer | Post score (upvotes - downvotes) |
| upvote_ratio | float | Ratio of upvotes (0.0-1.0) |
| num_comments | integer | Number of comments |
| url | string | Post URL or linked content |
| permalink | string | Direct link to post |
| is_self | boolean | Whether it's a text post |
| link_flair_text | string/null | Post flair text |
| source | string | Always "reddit" |

### Field Descriptions (Reddit Comments)

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique comment identifier |
| type | string | Always "comment" for comments |
| post_id | string | Parent post ID |
| text | string | Comment body text |
| author | string | Comment author username |
| created_utc | string (ISO 8601) | Comment creation timestamp |
| subreddit | string | Subreddit name |
| score | integer | Comment score |
| is_submitter | boolean | Whether author is post author |
| parent_id | string | Parent post/comment ID |
| permalink | string | Direct link to comment |
| source | string | Always "reddit" |

## Data Loading Example (Python)

```python
import json
from pathlib import Path
from datetime import datetime

# Load Twitter data
def load_twitter_data(stock_symbol, data_dir='data/twitter'):
    """Load Twitter data for a stock"""
    files = Path(data_dir).glob(f"{stock_symbol}_twitter_*.json")
    all_tweets = []
    
    for file in files:
        with open(file, 'r', encoding='utf-8') as f:
            tweets = json.load(f)
            all_tweets.extend(tweets)
    
    return all_tweets

# Load Reddit data
def load_reddit_data(stock_symbol, data_dir='data/reddit'):
    """Load Reddit data for a stock"""
    files = Path(data_dir).glob(f"{stock_symbol}_reddit_*.json")
    all_data = []
    
    for file in files:
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_data.extend(data)
    
    return all_data

# Example usage
tweets = load_twitter_data('AAPL')
print(f"Loaded {len(tweets)} tweets for AAPL")

reddit_data = load_reddit_data('AAPL')
posts = [item for item in reddit_data if item['type'] == 'post']
comments = [item for item in reddit_data if item['type'] == 'comment']
print(f"Loaded {len(posts)} posts and {len(comments)} comments for AAPL")
```

## Data Analysis Example

```python
import pandas as pd
from datetime import datetime

# Convert to DataFrame
def twitter_to_dataframe(tweets):
    """Convert Twitter data to pandas DataFrame"""
    df = pd.DataFrame(tweets)
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['engagement'] = df['retweet_count'] + df['favorite_count'] + df['reply_count']
    return df

def reddit_to_dataframe(reddit_data):
    """Convert Reddit data to pandas DataFrame"""
    df = pd.DataFrame(reddit_data)
    df['created_utc'] = pd.to_datetime(df['created_utc'])
    return df

# Example analysis
tweets_df = twitter_to_dataframe(load_twitter_data('AAPL'))
reddit_df = reddit_to_dataframe(load_reddit_data('AAPL'))

# Get most engaged tweets
top_tweets = tweets_df.nlargest(10, 'engagement')[['text', 'engagement', 'created_at']]
print("Top 10 most engaged tweets:")
print(top_tweets)

# Get top posts by score
top_posts = reddit_df[reddit_df['type'] == 'post'].nlargest(10, 'score')[['title', 'score', 'created_utc']]
print("\nTop 10 Reddit posts by score:")
print(top_posts)

# Time series analysis
tweets_df.set_index('created_at')['id'].resample('D').count().plot(title='Tweets per Day')
```

## File Naming Convention

### Twitter Files
Format: `{STOCK}_twitter_{START_DATE}_{END_DATE}.json`

Examples:
- `AAPL_twitter_20201102_20251102.json`
- `GOOGL_twitter_20201102_20251102.json`
- `MSFT_twitter_20201102_20251102.json`
- `TSLA_twitter_20201102_20251102.json`

### Reddit Files
Format: `{STOCK}_reddit_{START_DATE}_{END_DATE}.json`

Examples:
- `AAPL_reddit_20201102_20251102.json`
- `GOOGL_reddit_20201102_20251102.json`
- `MSFT_reddit_20201102_20251102.json`
- `TSLA_reddit_20201102_20251102.json`

### Collection Summary
Format: `collection_summary_{TIMESTAMP}.json`

Example:
```json
{
  "stocks": ["AAPL", "GOOGL", "MSFT", "TSLA"],
  "start_date": "2020-11-02",
  "end_date": "2025-11-02",
  "twitter": {
    "AAPL": "success",
    "GOOGL": "success",
    "MSFT": "success",
    "TSLA": "success"
  },
  "reddit": {
    "AAPL": "success",
    "GOOGL": "success",
    "MSFT": "success",
    "TSLA": "success"
  }
}
```

## Notes

- All dates are in ISO 8601 format
- File encoding is UTF-8
- JSON is formatted with 2-space indentation
- Missing values are represented as `null`
- Deleted users show as `"[deleted]"`
- Arrays can be empty `[]` if no items found
- All numeric values are native JSON numbers (not strings)
