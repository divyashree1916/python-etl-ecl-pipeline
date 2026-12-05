# Python ETL Pipeline for Banking ECL Processing

## 1. Project Overview

This project demonstrates the development of an end-to-end Python ETL pipeline for processing banking loan portfolio data and calculating Expected Credit Loss (ECL).

The pipeline extracts loan records from PostgreSQL, performs data validation and cleansing, applies ECL calculations, and loads validated results into a reporting table.

It also demonstrates incremental data extraction using timestamps, watermark management and database upsert operations.

## 2. Business Objective

Banking institutions process large volumes of loan portfolio data for credit risk analysis and IFRS 9 regulatory reporting.

This project demonstrates how Python and SQL can automate key data engineering activities:

- Extract loan portfolio records from a relational database.
- Validate mandatory fields and business rules.
- Identify invalid records for further investigation.
- Calculate ECL using EAD, PD and LGD.
- Load processed records into PostgreSQL.
- Process only changed records using incremental extraction.
- Maintain data consistency through upsert operations.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| Pandas | Data transformation and validation |
| PostgreSQL | Source and target database |
| SQLAlchemy | Python database connectivity |
| SQL | Extraction, validation and loading |
| Git and GitHub | Version control and project documentation |

## 4. ETL Architecture

```text
PostgreSQL Source
       |
       v
Data Extraction
       |
       v
Data Validation
       |
       +------> Invalid Records
       |
       v
ECL Transformation
       |
       v
PostgreSQL Target
       |
       v
Reconciliation
```

## 5. ECL Calculation

The project uses the simplified ECL calculation:

**ECL = EAD × PD × LGD**

Where:

- EAD: Exposure at Default
- PD: Probability of Default
- LGD: Loss Given Default

The example is intended for learning and does not represent a complete production IFRS 9 impairment model.

## 6. Data Validation

The validation process checks:

- Missing EAD, PD and LGD values.
- Non-positive EAD values.
- Invalid PD values outside the permitted range.
- Missing stage information.
- Invalid records separated from valid records.

## 7. Incremental ETL and CDC Concepts

The incremental pipeline demonstrates:

- Timestamp-based extraction.
- Watermark management.
- Extraction of records changed after the previous successful run.
- Upsert operations using PostgreSQL conflict handling.
- Idempotent processing.
- Source-to-target reconciliation.

## 8. Database Design

The implementation uses PostgreSQL tables for:

- Loan master data.
- ECL reporting results.
- ETL watermark management.

The target loading logic uses `INSERT ... ON CONFLICT DO UPDATE` to handle existing loan records.

## 9. Project Structure

The repository will progressively include:

```text
python-etl-ecl-pipeline/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── config/
├── data/
│   └── sample/
│
├── src/
│   ├── extract/
│   ├── transform/
│   ├── validate/
│   ├── load/
│   └── database.py
│
├── sql/
├── tests/
└── docs/
```

## 10. Learning Outcomes

Through this project, the following Data Engineering concepts are demonstrated:

- Python-based ETL development.
- Relational database connectivity.
- Data quality validation.
- Incremental data processing.
- Watermark-based extraction.
- Database upsert operations.
- ETL idempotency.
- Data reconciliation.
- Banking and IFRS 9 ECL fundamentals.

## 11. Future Enhancements

Planned improvements include:

- REST API-based data ingestion.
- Configuration-driven ETL pipelines.
- Structured logging and exception handling.
- Automated testing using pytest.
- Large-file processing using generators and chunking.
- Pipeline orchestration using Apache Airflow.
- PySpark-based distributed processing.
- Snowflake-based data warehouse implementation.

---

**Project Status:** Learning and implementation in progress.

**Author:** Divyashree
