import pandas as pd
import time

from pathlib import Path
from sqlalchemy import text

from db_connection import engine
from logger import logger

start_time = time.perf_counter()

logger.info("Prediction ingestion started.")

project_root = Path(__file__).resolve().parent.parent

processed_directory = project_root / "data/processed"

# This block retrives prediction datasets

anomaly = pd.read_csv(
    processed_directory / "anomaly_results.csv"
)

classifier = pd.read_csv(
    processed_directory / "classification_results.csv"
)

logger.info(f"Anomaly records received: {len(anomaly)}")

logger.info(
    f"Classification records received: {len(classifier)}"
)

print("\nANOMALY DATASET")
print("=" * 50)
print(anomaly.head())

print("\nCLASSIFICATION DATASET")
print("=" * 50)
print(classifier.head())

#Iso Forest table

create_anomaly_table = """
CREATE TABLE IF NOT EXISTS anomaly_predictions (

    traffic_id BIGINT PRIMARY KEY,

    is_anomaly SMALLINT NOT NULL
        CHECK (is_anomaly IN (0, 1)),

    anomaly_score DOUBLE PRECISION NOT NULL,

    FOREIGN KEY (traffic_id)
        REFERENCES network_traffic(id)

);
"""

#Random Forest table
create_classification_table = """
CREATE TABLE IF NOT EXISTS classification_predictions (

    traffic_id BIGINT PRIMARY KEY,

    predicted_label SMALLINT NOT NULL
        CHECK (predicted_label IN (0, 1)),

    malicious_probability DOUBLE PRECISION NOT NULL
        CHECK (malicious_probability BETWEEN 0 AND 1),

    FOREIGN KEY (traffic_id)
        REFERENCES network_traffic(id)

);
"""
#Table creation statements

with engine.begin() as connection:
    
    connection.execute(
        text(create_anomaly_table)
    )
    
    connection.execute(
        text(create_classification_table)
    )
    
logger.info("Prediction tables initialized successfully")    

anomaly_records = anomaly[
    [
        "traffic_id",
        "is_anomaly",
        "anomaly_score"
    ]
].to_dict(orient="records")

classification_records = classifier[
    [
        "traffic_id",
        "predicted_label",
        "malicious_probability"
    ]
].to_dict(orient="records")

logger.info("prediciton records prepared for ingestion.")

if anomaly["traffic_id"].duplicated().any():
    raise ValueError("Duplicate anomaly prediction IDs.")

if classifier["traffic_id"].duplicated().any():
    raise ValueError("Duplicate classification prediction IDs.")

if set(anomaly["traffic_id"]) != set(classifier["traffic_id"]):
    raise ValueError("Prediction datasets contain different traffic IDs.")

if anomaly.isna().any().any():
    raise ValueError("Missing anomaly prediction values.")

if classifier.isna().any().any():
    raise ValueError("Missing classification prediction values.")

logger.info("Prediction validation completed successfully.")

# Iso FOrest Prediction
anomaly_upsert = """
INSERT INTO anomaly_predictions (
    traffic_id,
    is_anomaly,
    anomaly_score
)
VALUES (
    :traffic_id,
    :is_anomaly,
    :anomaly_score
)
ON CONFLICT (traffic_id)
DO UPDATE SET
    is_anomaly = EXCLUDED.is_anomaly,
    anomaly_score = EXCLUDED.anomaly_score;
"""
#Random FOrest

classification_upsert = """
INSERT INTO classification_predictions (
    traffic_id,
    predicted_label,
    malicious_probability
)
VALUES (
    :traffic_id,
    :predicted_label,
    :malicious_probability
)
ON CONFLICT (traffic_id)
DO UPDATE SET
    predicted_label = EXCLUDED.predicted_label,
    malicious_probability = EXCLUDED.malicious_probability;
"""
#Prediction ingestion

try:

    with engine.begin() as connection:

        logger.info("Loading Isolation Forest predictions.")

        connection.execute(
            text(anomaly_upsert),
            anomaly_records
        )

        logger.info("Loading Random Forest predictions.")

        connection.execute(
            text(classification_upsert),
            classification_records
        )

    logger.info("Prediction ingestion committed successfully.")

except Exception:

    logger.exception("Prediction ingestion failed.")

    raise

# Verification

with engine.connect() as connection:

    anomaly_count = connection.execute(
        text("SELECT COUNT(*) FROM anomaly_predictions")
    ).scalar_one()

    classification_count = connection.execute(
        text("SELECT COUNT(*) FROM classification_predictions")
    ).scalar_one()

print("\nPREDICTION INGESTION RESULTS")
print("=" * 50)

print(f"Anomaly predictions stored: {anomaly_count}")
print(f"Classification predictions stored: {classification_count}")

logger.info(f"Anomaly predictions stored: {anomaly_count}")

logger.info(
    f"Classification predictions stored: {classification_count}"
)

elapsed_time = time.perf_counter() - start_time

logger.info("Prediction ingestion completed successfully.")

logger.info(
    f"Execution time: {elapsed_time:.2f} seconds."
)