
# Data Pipeline

**SINGULARITY — Quantitative Trading & Simulated Exchange System**

The Data Pipeline is the foundational data engineering layer of SINGULARITY. It is responsible for acquiring, organizing, validating, transforming, and delivering reliable market data to downstream quantitative research and backtesting components.

## 1. Objectives

- Acquire and maintain reliable historical market data.
- Ensure data accuracy, consistency, and completeness.
- Clean and standardize raw market data.
- Provide structured datasets for research and backtesting.
- Maintain reproducible and traceable data workflows.

## 2. System Architecture

The pipeline follows a modular, sequential data processing architecture.

### High-Level Workflow

```text
          Market Data Sources
                   |
                   v
            Data Acquisition
                   |
                   v
             Raw Data Layer
                   |
                   v
            Data Validation
                   |
                   v
         Data Cleaning & Processing
                   |
                   v
          Processed Data Layer
                   |
                   v
          Data Delivery Interface
                   |
             +-----+-----+
             |           |
             v           v
        Research &    Backtesting
          Alpha         Engine
```

## 3. Data Scope

The pipeline is intended to support historical equity market data, primarily for NSE-listed instruments, subject to the final competition specifications.

### Core Market Data Fields

| Field | Description |
|---|---|
| `timestamp` | Date and time associated with the observation |
| `symbol` | Unique instrument identifier |
| `open` | Opening price |
| `high` | Highest recorded price |
| `low` | Lowest recorded price |
| `close` | Closing price |
| `volume` | Traded volume |

### Data Quality
- Missing values
- Duplicate records
- Invalid entries

### Output
Clean, structured, and analysis-ready datasets.

*Final data sources, coverage, and frequency will follow the competition specifications.*

## 4. Proposed Directory Structure

```text
data/
│
├── README.md
│
├── raw/
│   └── .gitkeep
│
├── processed/
│   └── .gitkeep
│
├── metadata/
│   └── .gitkeep
│
├── scripts/
│   └── .gitkeep
│
└── tests/
    └── .gitkeep
```

| Directory | Responsibility |
|---|---|
| `raw/` | Original acquired market datasets |
| `processed/` | Cleaned and standardized datasets |
| `metadata/` | Dataset information, source details, and processing records |
| `scripts/` | Ingestion, validation, and transformation scripts |
| `tests/` | Data quality and pipeline test cases |

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and automation |
| Pandas | Data manipulation and cleaning |
| NumPy | Numerical operations |
| PyArrow / Parquet | Efficient data storage |
| Git & GitHub | Version control and collaboration |

## 6. Ownership & Collaboration

| Responsibility | Owner |
|---|---|
| Data Pipeline | Bharat Lal Pal |
| Integration & Review | Team SINGULARITY |
| Downstream Consumers | Research & Alpha, Backtesting Engine |

All changes must follow the project's Git workflow, validation standards, and pull request review process.
```
