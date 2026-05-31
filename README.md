# E-Commerce Lakehouse

End-to-end Data Engineering project built using **Python, PySpark, Delta
Lake and Jupyter Notebook**.

This project ingests e-commerce data from a mock REST API, lands it into
a **Medallion Architecture (Bronze → Silver → Gold)** lakehouse, and
transforms it into analytics-ready dimension and fact tables.

Built as a portfolio project focused on practical data engineering
patterns: - API ingestion - schema enforcement - Delta Lake incremental
loads - merge/upsert strategy - medallion architecture - dimensional
modeling with surrogate keys

------------------------------------------------------------------------

## Project Overview

Source dataset is provided through a mock API from:

https://github.com/TheBlueOwls/challenge-azure-data-engineer-take-home

Data is pulled from multiple e-commerce endpoints and stored as JSON.

Pipeline flow:

``` text
API
↓
JSON files
↓
Bronze
↓
Silver
↓
Gold
```

------------------------------------------------------------------------

## Tech Stack

-   Python 3.11
-   PySpark 3.5
-   Delta Lake
-   Jupyter Notebook
-   Docker / Docker Compose

Planned next: - Apache Airflow orchestration

------------------------------------------------------------------------

## Project Structure

``` text
.
├── mock-api/
├── submission/
│   ├── notebooks/
│   ├── output/
│   │   ├── ingestion/
│   │   ├── bronze/
│   │   ├── silver/
│   │   └── gold/
├── docker-compose.yml
├── GETTING_STARTED.md
└── README.md
```

------------------------------------------------------------------------

## Ingestion

Raw data is fetched from the mock API and stored under:

``` text
output/ingestion/<endpoint>/*.json
```

Endpoints: - customers - orders - order_items - payments - products -
reviews - sellers - geolocation

------------------------------------------------------------------------

## Medallion Architecture

### Bronze

Purpose: - preserve raw source data - schema enforcement - ingestion
metadata

Write mode:

``` text
append
```

Metadata: - `_ingested_at` - `_source_endpoint`

------------------------------------------------------------------------

### Silver

Purpose: - data type casting - standardization - grain enforcement -
Delta merge logic

Write mode:

``` text
merge
```

------------------------------------------------------------------------

### Gold

Analytics-ready dimensional model.

Tables: - `dim_customers` - `dim_products` - `dim_sellers` -
`fact_order_items`

------------------------------------------------------------------------

## Surrogate Keys

Gold tables use deterministic surrogate keys:

``` python
xxhash64(customer_unique_id)
xxhash64(product_id)
xxhash64(seller_id)
xxhash64(order_id, order_item_id)
```

Benefits: - deterministic - merge-friendly - reproducible across reruns

------------------------------------------------------------------------

## Delta Lake Strategy

Bronze:

``` text
append
```

Silver:

``` text
merge
```

Gold:

``` text
merge
```

Benefits: - incremental processing - rerunnable notebooks - duplicate
prevention - production-friendly pipeline design

------------------------------------------------------------------------

## Validation

Validated during development using:

-   row count checks
-   uniqueness / grain validation
-   schema verification
-   transformation spot checks
-   end-to-end reconciliation

------------------------------------------------------------------------

## Key Learnings

-   PySpark transformations
-   Delta Lake merge strategy
-   medallion architecture
-   dimensional modeling
-   deterministic surrogate keys
-   local Spark + Delta debugging

------------------------------------------------------------------------

## Future Enhancements

-   Apache Airflow orchestration
-   automated data quality checks
-   dashboard / reporting layer

------------------------------------------------------------------------

## Why this project

Built to demonstrate practical data engineering skills using a realistic
lakehouse pipeline with PySpark + Delta Lake, following maintainable and
production-style design patterns.
