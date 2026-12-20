# Marketplace Data Engineering & Analytics Platform

## 1. Project Overview

This project implements a batch-based data engineering and analytics platform using the public Retailrocket e-commerce dataset.

The platform ingests, validates, transforms, stores and delivers marketplace interaction data for analytical purposes.

The dataset contains approximately 2.75 million timestamped user events, including product views, add-to-cart activities and transactions, alongside product properties and category information.

This is an independent academic project and does not use any company's internal or proprietary data.

## 2. Project Objectives

- Build a reproducible batch data processing pipeline.
- Process large-scale e-commerce interaction data.
- Perform data cleaning, validation and transformation.
- Integrate product metadata and category information.
- Store processed datasets in Parquet format.
- Load analytical datasets into PostgreSQL.
- Deliver insights through an interactive dashboard.
- Implement automated pipeline execution and logging.
- Apply containerization, version control, security and data governance practices.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Distributed Data Processing | PySpark |
| Data Manipulation | Pandas |
| Data Storage | Parquet |
| Analytical Database | PostgreSQL 16 |
| Dashboard | Streamlit |
| Database Connectivity | SQLAlchemy, psycopg2 |
| Containerization | Docker, Docker Compose |
| Operating Environment | WSL2 Ubuntu 24.04 |
| Version Control | Git and GitHub |
| Scheduling | Windows Task Scheduler |
| Testing | Python-based data quality tests |

## 4. Dataset

**Source:** Retailrocket E-commerce Dataset

https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset

The dataset includes:

- `events.csv` – User interaction events.
- `item_properties_part1.csv` – Product properties.
- `item_properties_part2.csv` – Additional product properties.
- `category_tree.csv` – Product category relationships.

### Initial data exploration

- Original event records: 2,756,101.
- Exact duplicate event records: 460.
- Unique products in event data: 235,061.
- Products matched with available category metadata: 185,246.

The event processing pipeline removes exact duplicate records while preserving the original source files.

Product metadata is integrated using a LEFT JOIN to preserve events even when product category information is unavailable.

### Processed event statistics

| Event type | Records |
|---|---:|
| Product views | 2,664,218 |
| Add-to-cart events | 68,966 |
| Transaction events | 22,457 |
| Total cleaned events | 2,755,641 |

Transaction events represent product-level event records, not unique orders.

## 5. System Architecture

The platform follows a modular batch-processing architecture.

### Processing workflow

1. **Data ingestion:** Load and validate the original Retailrocket CSV datasets.
2. **Event processing:** Clean event records, remove exact duplicates and convert timestamps using PySpark.
3. **Metadata processing:** Combine product property datasets, preserve historical records and generate the latest product-property snapshot.
4. **Data integration:** Join cleaned events with product category information while retaining unmatched records.
5. **Aggregation:** Generate daily, product-level and category-level analytical datasets.
6. **Data storage:** Store processed datasets in Parquet format.
7. **Database loading:** Load analytical tables into PostgreSQL.
8. **Analytics delivery:** Present marketplace activity and performance indicators through Streamlit.
9. **Orchestration:** Execute the complete pipeline using a central Python runner and automate daily execution through Windows Task Scheduler.
10. **Deployment:** Use Docker Compose to coordinate PostgreSQL and the Streamlit dashboard.

### Analytical datasets

- `daily_analytics`
- `product_analytics`
- `category_analytics`

## 6. Project Structure

```text
marketplace-data-platform/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
│
├── ingestion/
│   └── explore_data.py
│
├── processing/
│   ├── clean_events.py
│   ├── clean_events_spark.py
│   ├── clean_product_metadata.py
│   ├── join_events_categories.py
│   ├── create_aggregations.py
│   └── validate_aggregations.py
│
├── database/
│   └── load_analytics.py
│
├── dashboard/
│   ├── app.py
│   └── pages/
│
├── tests/
│   └── test_data_quality.py
│
├── docs/
│
├── run_pipeline.py
├── run_pipeline.sh
├── requirements.txt
├── requirements-dashboard.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
└── README.md
```

## 7. Data Quality and Validation

The project implements automated checks to ensure data consistency and reliability.

The implemented checks include:

- Required event fields must not contain missing values.
- Only valid event types are accepted.
- Exact duplicate event records are removed.
- Cleaned event records are checked for duplicates.
- Daily aggregation totals are reconciled with cleaned event totals.
- Product and category aggregation totals are reconciled with the original cleaned event counts.
- PostgreSQL analytical tables are checked for successful loading and non-empty records.

All implemented data quality tests passed during the latest full pipeline execution.

## 8. Database and Dashboard

PostgreSQL stores the aggregated analytical datasets.

The Streamlit dashboard provides:

- Total product views.
- Add-to-cart events.
- Transaction event counts.
- Product-level analytics.
- Category-level analytics.
- Daily marketplace activity trends.

The dashboard connects to PostgreSQL using environment-based database credentials.

Docker Compose runs two services:

- PostgreSQL database.
- Streamlit analytics dashboard.

The services communicate through the internal Docker network. Their published ports are bound to localhost for local access.

## 9. Pipeline Orchestration and Automation

The complete batch pipeline is coordinated through:

```bash
python run_pipeline.py
```

For execution through WSL:

```bash
./run_pipeline.sh
```

The pipeline includes:

1. Clean events.
2. Process product metadata.
3. Join events and categories.
4. Create analytical aggregations.
5. Load analytics into PostgreSQL.
6. Execute data quality tests.

Execution logging records pipeline stages, timestamps, durations and failures.

Windows Task Scheduler invokes the WSL pipeline automatically according to the configured daily schedule.

## 10. Security and Data Governance

The implementation follows these practices:

- Database credentials are stored in `.env`, outside version control.
- `.gitignore` excludes environment files, datasets and log files.
- `.dockerignore` excludes unnecessary project files from the Docker build context.
- Database ports are bound to localhost rather than exposed publicly.
- Raw datasets are preserved separately from processed datasets.
- Unmatched metadata records are retained and represented as Unknown in category analytics.
- Source dataset provenance is documented.
- Processing stages and data quality checks support traceability.

## 11. Current Implementation Status

- [x] Dataset acquisition and exploration
- [x] Initial data quality assessment
- [x] Event cleaning using PySpark
- [x] Product metadata processing
- [x] Event and category integration
- [x] Daily, product and category aggregations
- [x] Parquet data storage
- [x] PostgreSQL analytical storage
- [x] Streamlit dashboard
- [x] Docker-based database and dashboard deployment
- [x] Centralised pipeline execution
- [x] Pipeline logging
- [x] Automated data quality tests
- [x] Windows Task Scheduler integration
- [x] GitHub version control

## 12. Limitations and Future Improvements

The current implementation focuses on batch processing as the primary architecture.

The platform uses a local WSL2 environment and Docker containers. It does not currently implement a distributed multi-node production deployment.

Additional improvements could include:

- Introducing Apache Kafka and Spark Structured Streaming as a separate real-time processing pipeline.
- Implementing more advanced monitoring and alerting.
- Improving dashboard filtering and analytical visualisations.
- Adding richer product category descriptions.
- Introducing more comprehensive database access controls.
- Exploring cloud-based deployment and scalable storage.

## 13. Academic Context

Developed as part of the Data Engineering coursework at IU International University of Applied Sciences.

**Project:** Marketplace Data Engineering & Analytics Platform  
**Processing approach:** Batch Processing  
**Dataset:** Public Retailrocket E-commerce Dataset  
**GitHub Repository:**