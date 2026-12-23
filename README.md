# Banking Fraud Analysis (MySQL + Pandas + NumPy)

A beginner-to-intermediate data analysis project exploring banking transaction fraud using **MySQL**, **Python (Pandas & NumPy)**, and **Excel**.

No overcomplicated ML jargon — this project focuses on clean SQL fundamentals, exploratory data analysis, and clear business insights that are easy to follow and explain.

![Fraud Analysis Summary](docs/fraud_summary.png)

## Tools Used

- **MySQL 8.0** — schema design, `JOIN`, `GROUP BY`, `HAVING`, `CASE WHEN`, CTEs, and one intro `LAG()` query
- **Python (Pandas & NumPy)** — data checks, merging tables, summary statistics, and channel/city aggregations
- **Matplotlib** — visual summary chart
- **Excel** — `data/*.csv` files are included so you can open, filter, and build PivotTables directly

## Dataset Summary (Synthetic Practice Data)

The dataset is deterministically generated (`analysis/generate_data.py`) so it stays clean, reproducible, and free of any private banking data.

| Metric | Value |
| :--- | ---: |
| Customers | 40 |
| Merchants (incl. 3 high-risk) | 15 |
| Total Transactions | 500 |
| Fraud Transactions | 35 (7.00%) |
| Total Volume | PKR 14,966,462.79 |
| Fraud Volume | PKR 6,626,596.61 (44.28% of total value) |
| Avg Normal vs. Fraud Amount | PKR 17,935.20 vs. PKR 189,331.33 |

## Key Findings

- **Web channel is highest risk:** 27 of the 35 fraud transactions happened on the `web` channel (**28.42%** fraud rate), compared to **3.77%** for `card_present` and **1.13%** for `mobile_app`.
- **High value concentration:** Just **7.0%** of transactions account for **44.28%** of total PKR value lost to fraud.
- **Large amount gap:** The median fraud transaction (**PKR 146,085.65**) is roughly **10× higher** than a normal transaction (**PKR 14,305.42**).
## Database Schema (ERD)

```mermaid
erDiagram
    CUSTOMERS ||--o{ TRANSACTIONS : makes
    MERCHANTS ||--o{ TRANSACTIONS : receives

    CUSTOMERS {
        int customer_id PK
        varchar full_name
        varchar city
        varchar account_type
        decimal monthly_income
    }
    MERCHANTS {
        int merchant_id PK
        varchar merchant_name
        varchar category
        varchar country
        tinyint is_high_risk
    }
    TRANSACTIONS {
        int txn_id PK
        int customer_id FK
        int merchant_id FK
        datetime txn_date
        decimal amount
        varchar channel
        varchar city
        varchar country
        varchar status
        tinyint is_fraud
    }
    ```
    
## Project Structure

```text
banking-fraud-analysis-mysql/
├── data/
│   ├── customers.csv
│   ├── merchants.csv
│   └── transactions.csv               # Open directly in Excel for PivotTables
├── sql/
│   ├── 01_schema.sql                  # 3-table MySQL schema
│   ├── 02_insert_data.sql             # Insert scripts matching CSVs
│   └── 03_fraud_analysis_queries.sql  # 9 clear SQL analysis queries
├── analysis/
│   ├── generate_data.py               # Synthetic data generator
│   └── fraud_eda_pandas.py            # Pandas + NumPy + Matplotlib EDA
├── docs/
│   └── fraud_summary.png
└── README.md
```

## How to Run

1. **MySQL Workbench / CLI:** Run `sql/01_schema.sql`, then `sql/02_insert_data.sql`, then explore `sql/03_fraud_analysis_queries.sql`.
2. **Python EDA:**
   ```bash
   python analysis/fraud_eda_pandas.py
   ```
3. **Excel:** Open `data/transactions.csv` to build quick PivotTables by `channel`, `city`, and `status`.

## Author

**Syed Shees Kalam** — Software Engineering Student & Aspiring Data Analyst / Data Scientist
