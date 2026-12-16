Network Intrusion Detection and Security Intelligence Pipeline

## Project Overview

This project implements an automated, end-to-end data engineering pipeline designed to process, analyze, and classify network traffic for cybersecurity applications. Using the UNSW-NB15 dataset, the system transforms raw network traffic records into structured, actionable security intelligence through data engineering, relational database management, machine learning, and interactive visualization.

The pipeline integrates supervised and unsupervised machine learning techniques to evaluate malicious network activity, compare detection capabilities, and identify potential weaknesses in intrusion detection methodologies.

## Problem Statement

Modern network environments generate substantial volumes of data, making manual identification of malicious activity increasingly impractical. Raw network traffic data must be validated, transformed, organized, and analyzed before it can support meaningful security decisions.

This project addresses that challenge by developing a repeatable data processing architecture that converts raw network traffic into structured analytical outputs while maintaining data integrity, operational reliability, and model reproducibility.

## Project Objectives

- Develop an automated extract, transform, and load (ETL) pipeline.
- Implement data validation and feature engineering procedures.
- Establish a containerized PostgreSQL database.
- Apply supervised and unsupervised machine learning techniques.
- Evaluate intrusion detection performance across multiple attack categories.
- Develop an interactive security intelligence dashboard.
- Implement logging, error handling, and quality assurance procedures.

## System Architecture

![System Architecture](documentation/system_architecture.png)

*Figure 1. End-to-end network intrusion detection and security intelligence architecture.*

Centralized logging, exception handling, and automated orchestration support the pipeline throughout its execution.

## Technology Stack

| Technology | Application |
|---|---|
| Python 3.12 | Pipeline development and automation |
| Pandas | Data manipulation and transformation |
| NumPy | Numerical computation and feature engineering |
| Scikit-learn | Machine learning and model evaluation |
| PostgreSQL 17 | Relational database management |
| SQLAlchemy | Python database integration |
| Docker | Containerized database infrastructure |
| Docker Compose | Infrastructure configuration |
| Matplotlib | Analytical visualization |
| Streamlit | Interactive security dashboard |
| Joblib | Machine learning model persistence |
| Git | Version control |
| WSL2 | Supporting Docker infrastructure |
| Visual Studio Code | Development environment |

## Dataset

The project utilizes the UNSW-NB15 network intrusion detection dataset, which contains labeled normal and malicious network traffic representing multiple categories of cyberattacks.

### Dataset Characteristics

| Metric | Value |
|---|---:|
| Processed network connections | 30,000 |
| Normal connections | 9,581 |
| Malicious connections | 20,419 |
| Malicious traffic percentage | 68.06% |
| Transformed columns | 50 |
| Machine learning input features | 46 |
| Numerical features | 43 |
| Categorical features | 3 |
| Encoded features | 194 |
| Training records | 24,046 |
| Testing records | 5,954 |
| Attack categories | 9 |

The original datasets are not distributed within this repository. Users must obtain the UNSW-NB15 dataset separately and comply with its applicable usage requirements.

## Data Engineering Pipeline

### Data Extraction

A reproducible sample of 30,000 network traffic records is extracted from the source dataset.

### Data Validation

Records are evaluated for structural consistency and data quality before proceeding to transformation.

### Data Transformation

Feature engineering procedures generate additional analytical attributes, including:

- Total network packets
- Total transferred bytes
- Log-transformed packet counts
- Log-transformed byte counts
- Human-readable traffic classifications

### Data Ingestion

Validated and transformed records are loaded into PostgreSQL. Database constraints and duplicate prevention mechanisms support data integrity and repeatable execution.

### Pipeline Orchestration

Individual processing scripts are coordinated through a centralized orchestration script that records execution times, monitors stage completion, and terminates execution when critical errors occur.

#### Successful Pipeline Execution

![Pipeline Execution](documentation/pipeline_execution.png)

*Figure 3. Successful execution of the automated data engineering and machine learning pipeline.*

## Database Architecture

The PostgreSQL database contains three primary tables:

| Table | Purpose |
|---|---|
| network_traffic | Stores transformed network traffic |
| anomaly_predictions | Stores Isolation Forest predictions |
| classification_predictions | Stores Random Forest predictions |

Five analytical views support security intelligence and dashboard functionality:

| View | Purpose |
|---|---|
| vw_security_intelligence | Consolidated network and prediction information |
| vw_attack_performance | Detection performance by attack category |
| vw_protocol_security | Network protocol security analysis |
| vw_threat_assessment | Threat severity classification |
| vw_model_disagreement | Comparison of model detection decisions |

## Machine Learning

### Isolation Forest

Isolation Forest is implemented as an anomaly detection model trained on normal network traffic. Its purpose is to identify connections exhibiting behavior that differs from established normal patterns.

### Random Forest

Random Forest is implemented as a supervised classification model trained to distinguish between normal and malicious network connections using labeled historical data.

### Feature Preprocessing

Categorical features are encoded, and numerical features are processed through a consistent preprocessing architecture. Group-aware dataset partitioning prevents identical feature groups from appearing across training and testing datasets.

## Model Performance

Both models were evaluated against the same 5,954 testing records.

| Evaluation Metric | Isolation Forest | Random Forest |
|---|---:|---:|
| Accuracy | 55.44% | 94.41% |
| Precision | 94.01% | 97.04% |
| Recall | 36.81% | 94.66% |
| F1 Score | 52.90% | 95.84% |
| ROC-AUC | 0.8428 | 0.9903 |
| False Positive Rate | 4.98% | 6.14% |
| False Negative Rate | 63.19% | 5.34% |

### Model Performance Comparison

![Model Performance Comparison](reports/model_performance_comparison.png)

### ROC Curve Comparison

![ROC Curve Comparison](reports/model_roc_comparison.png)

### Random Forest Feature Importance

![Feature Importance](reports/random_forest_feature_importance.png)

## Security Intelligence Findings

### Dashboard Preview

![Security Intelligence Dashboard](documentation/dashboard_screenshot.png)

*Figure 2. Interactive Streamlit dashboard displaying network traffic analysis and security intelligence.*

Random Forest demonstrated substantially stronger overall intrusion detection performance, correctly identifying 3,832 of the 4,048 malicious testing connections.

Isolation Forest maintained a comparatively low false positive rate but struggled to identify several categories of malicious traffic.

Combining alerts from both models identified 3,846 malicious connections, representing 95.01% of malicious testing records. This approach detected 14 additional malicious connections compared with Random Forest alone, while increasing false positive alerts.

Attack category analysis identified Fuzzers as a significant weakness in Random Forest classification, with a detection rate of approximately 68.97%.

These findings demonstrate the importance of evaluating intrusion detection systems beyond overall classification accuracy.

### Detection Rates by Attack Category

![Attack Detection Rates](reports/attack_detection_rates.png)

### Undetected Attacks

![Missed Attacks](reports/missed_attacks.png)

## Security Intelligence Dashboard

An interactive Streamlit dashboard provides access to network traffic statistics, intrusion detection results, model comparisons, and threat assessment information

### Dataset Attribution

This project utilizes the UNSW-NB15 network intrusion
detection dataset developed by researchers at the
Australian Centre for Cyber Security (ACCS) at the
University of New South Wales (UNSW).

The original dataset is not distributed with this
repository. Users must obtain the dataset separately
and comply with its applicable usage requirements.

Dataset information:
https://research.unsw.edu.au/projects/unsw-nb15-dataset

## License

The original source code developed for this project is
licensed under the MIT License. See the [LICENSE](LICENSE)
file for details.

The UNSW-NB15 dataset and third-party dependencies remain
subject to their respective licenses and usage requirements.
