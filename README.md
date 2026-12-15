
# Data_collection_project_SIS2
# Technology Stocks ETL Pipeline (Airflow + Playwright + SQLite)

A simple end-to-end ETL pipeline that:
- Scrapes technology stock data from the Investing.com stock screener using **Playwright**
- Cleans and transforms the dataset with **Pandas**
- Loads the processed data into a **SQLite** database
- Runs the whole workflow daily with **Apache Airflow**

## 🔄 Pipeline

```
Investing.com stock screener
        ↓
scrape_data  (src/scraper.py)  → raw_data.csv
        ↓
clean_data   (src/cleaneer.py) → cleaned_data.csv
        ↓
load_data    (src/loader.py)   → data/output.db (table: stocks)
```

The Airflow DAG `tech_stocks_pipeline` (`tech_pipeline_dag.py`) runs these three tasks in order once a day (`@daily`), retrying a failed task up to 2 times, 5 minutes apart.

## 🧹 Cleaning steps
- Drop the Sector column (every row is Technology)
- Convert market cap text such as `$4.36T` or `$708.39B` into numbers
- Convert P/E and PEG ratios such as `44.6x` into numbers
- Convert prices such as `$553.73` into numbers

## 🗄 Database table: `stocks`

| Column | Type |
|---|---|
| Ticker | TEXT |
| Name | TEXT |
| Exchange | TEXT |
| Industry | TEXT |
| Market_Cap | REAL |
| MarketCap_Digit | REAL |
| PE_Ratio | REAL |
| PEG_Ratio | REAL |
| Price | REAL |

## 📦 Project Structure
```
project/
│ README.md
│ requirements.txt
│ tech_pipeline_dag.py
│
└── src/
    ├── scraper.py
    ├── cleaneer.py
    ├── loader.py
    └── data/
        └── output.db
```

## ▶️ How to Run

Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

Run the steps manually from the `src` folder:
```bash
cd src
python scraper.py
python cleaneer.py
python loader.py
```

Or copy `tech_pipeline_dag.py` into your Airflow `dags` folder and trigger the `tech_stocks_pipeline` DAG.

## 🛠️ Tech Stack
- Python
- Playwright
- Pandas
- SQLite
- Apache Airflow

## ✔️ Summary
This project demonstrates a real-world ETL pipeline with:
- Dynamic web scraping
- Data cleaning
- Database storage
- Workflow automation with Airflow

