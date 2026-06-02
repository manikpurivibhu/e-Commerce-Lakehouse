# E-Commerce Lakehouse

A Data Engineering project implementing a complete Lakehouse architecture—from REST API ingestion to analytics-ready dimensional models—using PySpark, Delta Lake, Apache Airflow, and Docker.

The solution follows the Medallion Architecture (Bronze, Silver, Gold) to progressively refine raw operational data into trusted, business-ready datasets. It demonstrates modern data engineering practices including incremental processing, Delta Lake merge operations, workflow orchestration, dimensional modeling, and containerized deployment.

---

## Architecture

<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/031bc80c-e919-4c4d-941d-4e810afdf3b4" />

---

## Project Objectives

This project was built to demonstrate practical data engineering patterns commonly used in modern data platforms:

- REST API data ingestion
- Lakehouse architecture using Delta Lake
- Medallion data modeling (Bronze, Silver, Gold)
- Incremental ETL processing
- Merge/upsert strategies
- Dimensional modeling
- Workflow orchestration with Apache Airflow
- Containerized execution using Docker

---

## Technology Stack

| Category | Technology |
|-----------|------------|
| Programming | Python 3.11 |
| Distributed Processing | PySpark 3.5 |
| Storage Layer | Delta Lake |
| Workflow Orchestration | Apache Airflow |
| Development Environment | Jupyter Notebook |
| Containerization | Docker, Docker Compose |

---

## End-to-End Pipeline Flow

                           REST API
                               │
                               ▼
                       Raw JSON Extraction
                               │
                               ▼
                       Bronze Delta Tables
                               │
                               ▼
                      Silver Delta Tables
                               │
                               ▼
                Gold Delta Tables (Dim & Fact model)
              
The pipeline ingests data from multiple e-commerce domains including customers, orders, products, sellers, payments, reviews, and geolocation data.

---

## Data Architecture

### Bronze Layer

The Bronze layer stores raw source data in its original form, providing a reliable foundation for downstream processing.

Responsibilities:

- Preserve source fidelity
- Enforce schemas
- Capture ingestion metadata
- Maintain historical traceability

Metadata captured:

- _ingested_at 
- _source_endpoint 

Write Pattern: Append

---

### Silver Layer

The Silver layer standardizes and refines source data into trusted datasets.

Responsibilities:

- Data standardization
- Type normalization
- Grain enforcement
- Incremental merge processing
- Business rule application

Write Pattern: Merge / Upsert 

---

### Gold Layer

The Gold layer exposes analytics-ready entities designed for reporting and downstream consumption.

Implemented Model:

#### Dimension Tables

- dim_customers
- dim_products
- dim_sellers

#### Fact Tables

- fact_order_items

This layer follows dimensional modeling principles to support efficient analytical workloads.

---

## Delta Lake Implementation

Delta Lake is used as the storage foundation across all layers.

| Layer | Strategy |
|---------|----------|
| Bronze | Append |
| Silver | Merge |
| Gold | Merge |

Benefits:

- ACID transactions
- Incremental processing
- Idempotent execution
- Duplicate prevention
- Reliable reruns
- Data versioning

---

## Surrogate Key Design

Gold-layer entities use deterministic surrogate keys.

Advantages:

- Deterministic key generation
- Reproducible results across reruns
- Supports efficient incremental merge operations
- Enables consistent entity identification across pipeline runs

---

## Workflow Orchestration

Apache Airflow orchestrates the complete ETL workflow and manages execution dependencies across pipeline stages.

### DAG Flow
                                                                  
                                                        Ingest Data
                                                             │
                                                             ▼
                                                        Load Bronze
                                                             │
                                                             ▼
                                                        Load Silver
                                                             │
                                                             ▼
                                                      Build Gold Layer

Airflow provides:

- Automated execution
- Dependency management
- Retry handling
- Centralized monitoring
- Workflow observability

<img width="1915" height="872" alt="image" src="https://github.com/user-attachments/assets/1524ef48-9e28-4a47-be2e-07128db34b81" />


---

## Key Engineering Concepts Demonstrated

- Distributed data processing with PySpark
- Delta Lake transactional storage
- Medallion Architecture
- Incremental ETL design
- Merge/upsert implementation
- Dimensional modeling
- Apache Airflow orchestration
- Docker-based platform setup
- Reproducible data pipelines

---

## Data Source

This project uses the e-commerce challenge dataset provided by:

https://github.com/TheBlueOwls/challenge-azure-data-engineer-take-home

