# Oris: Project Execution Plan

This document breaks down the end-to-end project into distinct, manageable phases.

---

## 🎯 Target Stocks (Example)

- **TSLA** (Tesla)  
- **AAPL** (Apple)  
- **BTC-USD** (Bitcoin)  
- **^GSPC** (S&P 500 Index)

---

## Phase 0: Prototyping & Setup (The "Lab")

**Goal:** Prove the core concept works in a controlled environment (a single notebook).

### Environment Setup
- [*] Create a conda or venv environment.  
- [*] Install base libraries:  
  `jupyter, pandas, yfinance, snscrape, transformers, tensorflow/pytorch, scikit-learn, pandas-ta`.

### Data Collection (Sample)
- [*] In a Jupyter notebook, fetch **5 years** of daily stock data for **all target stocks** (TSLA, AAPL, BTC-USD, ^GSPC) using `yfinance`.
- [*] Fetch ~**5,000 tweets** for each stock using `snscrape`.
- [*] Fetch ~**1,000 Reddit comments** from `r/wallstreetbets` or `r/stocks` for each stock using `snscrape`.

### Feature Engineering (Sample)
- [*] **Sentiment:** Load `ProsusAI/finbert`. Run sentiment analysis on all collected tweets/comments for all stocks.
- [*] **Psychology (Technical):** Use `pandas-ta` to calculate **RSI (14-day)**, **MACD**, and **Bollinger Bands** on the `yfinance` data for all stocks.
- [*] **Aggregation:** Aggregate sentiment scores per day for each stock (e.g., `avg_sentiment`, `num_positive_mentions`, `tweet_volume`).
- [*] **Alignment:** Join the daily price/technical data with the aggregated daily sentiment data for each stock.
  - **Crucial Decision:** How to handle weekends/market holidays for social media data?
    (e.g., aggregate all weekend sentiment and apply it to Monday's market open).

### Model Prototyping
- [ ] Create the target variable (e.g., `price_goes_up_tmrw (0/1)` for classification, or `%_change_tmrw` for regression).  
- [ ] Scale all features (`MinMaxScaler`).  
- [ ] Reshape data for a time-series model (e.g., look back at the last **30 days** of features to predict the next day).  
- [ ] Build a simple **LSTM model** in PyTorch.  
- [ ] Train on **4 years** of data, validate on **1 year**.  
- [ ] **Checkpoint:** Do the results look promising?  
  Is sentiment data providing any lift over just using price data?  
  If yes, proceed.

---

## Phase 1: Data Ingestion Pipeline

**Goal:** Automate the collection of new data and store it in a reliable place (e.g., S3 bucket or local filesystem).

- [ ] Write `scripts/ingest/get_prices.py` to fetch latest daily prices for target stocks and append to `data/raw/prices/`.  
- [ ] Write `scripts/ingest/get_social.py` to fetch latest social media posts (since last run) and append to `data/raw/social/`.  
- [ ] **Storage:** Set up the `data/raw/` directory structure, organized by date and data source.

---

## Phase 2: ETL & Feature Pipeline

**Goal:** Convert raw data from Phase 1 into model-ready features, creating a **Feature Store**.

- [ ] Write `scripts/etl/run_feature_pipeline.py`.

### This script should:
- [ ] Load new raw data from `data/raw/`.  
- [ ] Run the sentiment analysis model on new text data.  
- [ ] Calculate technical indicators on new price data.  
- [ ] Perform daily aggregation and time-alignment (as defined in Phase 0).  
- [ ] Append final, clean feature rows to a **feature store** (`data/processed/features.parquet`).

### Data Validation
- [ ] Integrate **Great Expectations** (or simple `assert` statements).  
  - Check for nulls.  
  - Ensure sentiment scores are between `-1` and `1`.  
  - Ensure prices are positive.  
  - If checks fail, log an error and stop.

---

## Phase 3: Model Training & Registry Pipeline

**Goal:** Automate the training, validation, and versioning of the model.

- [ ] Write `src/pipeline/run_training_pipeline.py`.  
- [ ] **MLflow Setup:** Integrate `mlflow`.

### This script should:
- [ ] Start an `mlflow.start_run()`.  
- [ ] Load the entire dataset from `data/processed/features.parquet`.  
- [ ] Perform a **time-series aware** train/validation split.  
- [ ] Log model parameters (e.g., `learning_rate`, `lstm_units`) to MLflow.  
- [ ] Train the model (defined in reusable `src/components/model.py`).  
- [ ] Log metrics (e.g., `val_accuracy`, `val_loss`) to MLflow.  
- [ ] Save (register) the trained model artifact to MLflow.

---

## Phase 4: Daily Inference Pipeline

**Goal:** Automate the generation of today's prediction — the main **production** pipeline.

- [ ] Write `src/pipeline/run_inference_pipeline.py`.

### This script should:
- [ ] Run the **Ingestion** scripts (Phase 1) to get today’s data.  
- [ ] Run the **ETL** script (Phase 2) to process only today’s data.  
- [ ] Load the **latest production model** from the MLflow Model Registry.  
- [ ] Get the last **30 days** of features from the feature store.  
- [ ] Run `model.predict()` on this data.  
- [ ] **Store Prediction:** Save the output Store in PostgreSQL or a simple predictions.csv (e.g.):
  ```json
  {
    "stock": "TSLA",
    "date": "2025-10-27",
    "prediction": 0.85
  }

## Phase 5: Orchestration & Monitoring

**Goal:** Schedule everything to run automatically and monitor its health.

---

### 🕹️ Orchestration (Apache Airflow)

**DAG 1:** `daily_inference_dag`  
**Schedule:** `@daily` (e.g., 6:00 PM, after market close)  
**Tasks:**  `run_ingestion` >> `run_etl` >> `run_validation_checks` >> `run_inference` >> `save_prediction`

**DAG 2:** `monthly_retraining_dag`  
**Schedule:** `@monthly` (e.g., first Sunday of the month)  
**Tasks:**  run_full_training_pipeline # (Phase 3 script)

---

### 📊 Monitoring

- **Data Monitoring:**  
  Great Expectations checks in the ETL pipeline (Phase 2) should send alerts (email/Slack) on failure.

- **Model Drift:**  
  Write `scripts/monitoring/check_drift.py`.

  - Runs **weekly**.  
  - Loads the last **30 days** of predictions from the predictions DB.  
  - Fetches the actual outcomes (which are now known).  
  - Calculates the model’s **real-world accuracy**.  
  - If accuracy < **55%**, send an alert suggesting manual review or early retraining.


