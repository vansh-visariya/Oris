# 🧠 Oris: End-to-End Stock Prediction with Sentiment Analysis

**Oris** is a fully automated MLOps pipeline that predicts stock price movements by combining traditional financial data with real-time social media sentiment and market psychology indicators.

The goal of this project is not just to build a model — but to create a resilient, **end-to-end system** that automatically ingests new data, processes it, makes daily predictions, monitors performance, and **re-trains itself** when necessary.

---

## 🚀 Core Features

### 📊 Multi-Modal Data Ingestion
- Automatically collects **daily stock price data** from `yfinance`.
- Gathers **social media sentiment** (Tweets, Reddit posts) using `snscrape`.

### 🧩 Advanced Feature Engineering
- **Sentiment Analysis:**  
  Uses a pre-trained **FinBERT** model to extract financial sentiment from text data.
- **Psychological Indicators:**  
  Computes **RSI**, **MACD**, and **Volume Changes** as proxies for market psychology (fear and greed).

### ⚙️ Automated Training Pipeline
- Scheduled workflow (using **Apache Airflow** or `cron`).
- Preprocesses historical data, trains model (**LSTM**, **GRU**, or **Transformer**), and versions it via a model registry.

### 📈 Daily Inference Pipeline
- Fetches only **the latest data** each day.
- Runs ETL, loads the most recent trained model, and **predicts the next trading day’s** price movement.

### 🔍 Continuous Monitoring
- Performs **data validation** on incoming data using **Great Expectations**.
- Monitors **model drift** and performance metrics over time.

### 🔁 Automated Retraining
- Periodically triggers full retraining (e.g., monthly).
- Incorporates **new data** to keep the model accurate and adaptive.

---

## 🧰 Tech Stack

| **Component**        | **Tool(s)**                               | **Purpose** |
|----------------------|-------------------------------------------|--------------|
| **Data Ingestion**   | `yfinance`, `snscrape`                    | Collect stock prices, Tweets, Reddit posts |
| **ETL & Processing** | `pandas`, `pandas-ta`                     | Clean, transform, and align data |
| **Sentiment Analysis** | `transformers` (Hugging Face)           | FinBERT-based sentiment scoring |
| **Modeling**         |  `PyTorch`           | Build LSTM / Transformer predictive models |
| **Orchestration**    | `Apache Airflow`                  | Schedule and execute all pipelines |
| **Experiment Tracking** | `MLflow`                              | Track metrics, manage model versions |
| **Data Storage**     | `PostgreSQL`, `AWS S3`                    | Store raw data, processed features, and predictions |
| **Data Validation**  | `Great Expectations`                      | Ensure data quality and integrity |

---

## 🧱 Project Structure

```bash
oris/
│
├── README.md
├── requirements.txt
├── setup.py
├── .env.example
├── .gitignore
│
├── config/
│   ├── config.yaml                  # Global configs (paths, DB, APIs, etc.)
│   ├── airflow_dag_config.yaml      # Airflow DAG-specific settings
│   └── model_params.yaml            # Model hyperparameters
│
├── dags/
│   ├── oris_training_dag.py         # Airflow DAG for scheduled training
│   ├── oris_inference_dag.py        # Airflow DAG for daily predictions
│   └── oris_monitoring_dag.py       # Airflow DAG for drift/metric monitoring
│
├── data/
│   ├── raw/                         # Unprocessed downloaded data
│   ├── interim/                     # Cleaned but not yet feature-engineered
│   ├── processed/                   # Final training-ready datasets
│   └── external/                    # External datasets (e.g. sentiment lexicons)
│
├── src/
│   ├── __init__.py
│   │
│   ├── data/
│   │   ├── __init__.py
│   │   ├── fetch_prices.py          # yfinance data ingestion
│   │   ├── fetch_sentiment.py       # snscrape to collect Tweets, Reddit posts
│   │   └── combine_sources.py       # Merge financial + sentiment data
│   │
│   ├── features/
│   │   ├── __init__.py
│   │   ├── sentiment_analysis.py    # FinBERT-based sentiment extraction
│   │   ├── technical_indicators.py  # RSI, MACD, volume features, etc.
│   │   └── feature_engineering.py   # Final feature preprocessing and merging
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── lstm_model.py            # LSTM model definition
│   │   ├── transformer_model.py     # Transformer variant
│   │   ├── train_model.py           # Training pipeline
│   │   ├── evaluate_model.py        # Backtesting & performance evaluation
│   │   └── predict.py               # Inference for daily predictions
│   │
│   ├── monitoring/
│   │   ├── __init__.py
│   │   ├── data_validation.py       # Great Expectations validations
│   │   ├── model_drift.py           # Drift detection logic
│   │   └── performance_monitor.py   # Track prediction accuracy over time
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py                # Centralized logging
│   │   ├── io_utils.py              # Read/write from PostgreSQL, S3, etc.
│   │   ├── config_loader.py         # Parse YAML config files
│   │   └── mlflow_utils.py          # Model registry helpers
│   │
│   └── retraining/
│       ├── __init__.py
│       ├── retrain_trigger.py       # Check drift → decide if retraining
│       └── retrain_pipeline.py      # Full retraining workflow
│
├── notebooks/
│   ├── EDA.ipynb                    # Exploratory data analysis
│   ├── Model_Prototype.ipynb        # Initial model development
│   └── Sentiment_Analysis_Test.ipynb# FinBERT sentiment validation
│
├── tests/
│   ├── test_data_ingestion.py
│   ├── test_feature_engineering.py
│   ├── test_models.py
│   ├── test_monitoring.py
│   └── conftest.py
│
└── scripts/
    ├── run_daily_inference.sh       # Cron job / manual run script
    ├── run_training_pipeline.sh
    └── init_airflow.sh              # Airflow setup automation

```

## ⚠️ Disclaimer

> This project is for **educational and research purposes only**.  
> Stock market prediction is **highly complex and uncertain**.  
> The models and outputs here **do not constitute financial advice**.  
> Do **not use** this project for real-world trading or investment decisions.