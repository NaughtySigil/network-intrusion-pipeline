import pandas as pd
import matplotlib.pyplot as plt
import time

from pathlib import Path
from sqlalchemy import text
from db_connection import engine
from logger import logger

start_time = time.perf_counter()

logger.info("Attack category analysis started.")

project_root = Path(__file__).resolve().parent.parent

processed_directory = project_root / "data/processed"
report_directory = project_root / "reports"

report_directory.mkdir(parents=True, exist_ok=True)

query = """
SELECT
    id AS traffic_id,
    attack_cat,
    label
FROM network_traffic;
"""

with engine.connect() as connections:
    traffic = pd.read_sql(text(query), connections)
    
logger.info(f"Traffic records retrieved: {len(traffic)}")

anomaly = pd.read_csv(
    processed_directory / "anomaly_results.csv"
)        

classifier = pd.read_csv(
    processed_directory / "classification_results.csv"
)

results = anomaly.merge(
    classifier,
    on="traffic_id",
    how="inner",
    suffixes=("_anomaly", "_classifier"),
    validate="one_to_one"
)

results = results.merge(
    traffic,
    on="traffic_id",
    how="left",
    validate="one_to_one"
)

if len(results) != len(anomaly) or len(results) != len(classifier):
    raise ValueError("Model predicition records do not match")

if results[["attack_cat", "label"]].isna().any().any():
    raise ValueError("Missing traffic information after merge")

if not (
    results["label"].eq(results["actual_labels_anomaly"])
    & results["label"].eq(results["actual_labels_classifier"])
).all():
    raise ValueError("Actual classification labels do not match")

print("\nCOMBINED ATTACK DATASET")
print("=" * 50)
print(results.head())

logger.info(f"Matched testing records: {len(results)}")

malicious = results.loc[
    results["label"] == 1
].copy()

print("\nMALICIOUS TESTING RECORDS")
print("=" * 50)
print(len(malicious))

attack_summary = malicious.groupby("attack_cat").agg(
    total_attacks=("label", "size"),
    isolation_detected=("is_anomaly", "sum"),
    random_forest_detected=("predicted_label", "sum"),
    avg_anomaly_score=("anomaly_score", "mean"),
    avg_malicious_probability=("malicious_probability", "mean")
    
)

attack_summary["isolation_missed"] = (
    attack_summary["total_attacks"]
    - attack_summary["isolation_detected"]
)

attack_summary["random_forest_missed"] = (
    attack_summary["total_attacks"]
    - attack_summary["random_forest_detected"]
)

attack_summary["isolation_detection_rate"] = (
    attack_summary["isolation_detected"]
    / attack_summary["total_attacks"] * 100
)

attack_summary["random_forest_detection_rate"] = (
    attack_summary["random_forest_detected"]
    / attack_summary["total_attacks"] * 100
)

attack_summary = attack_summary.sort_values(
    "total_attacks",
    ascending=False
)

print("\nATTACK CATEGORY PERFORMANCE")
print("=" * 60)
print(attack_summary.round(4).to_string())

attack_summary.to_csv(
    report_directory / "attack_category_analysis.csv"
)

# Visualizations
# Detection rate by category

attack_summary[
    [
        "isolation_detection_rate",
        "random_forest_detection_rate"
    ]
].rename(columns={
    "isolation_detection_rate": "Isolation Forest",
    "random_forest_detection_rate": "Random Forest"
}).plot(
    kind="bar",
    figsize=(12, 6),
    rot=45
)

plt.title("Detection Rate by Attack Category")
plt.xlabel("Attack Category")
plt.ylabel("Detection Rate (%)")
plt.ylim(0, 105)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    report_directory / "attack_detection_rates.png",
    dpi=300
)

plt.close()

# Viz 2, missed attacks

attack_summary[
    [
        "isolation_missed",
        "random_forest_missed"
    ]
].rename(columns={
    "isolation_missed": "Isolation Forest",
    "random_forest_missed": "Random Forest"
}).plot(
    kind="barh",
    figsize=(10, 7)
)

plt.title("Undetected Attacks by Category")
plt.xlabel("Number of Missed Attacks")
plt.ylabel("Attack Category")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(
    report_directory / "missed_attacks.png",
    dpi=300
)

plt.close()

# Viz 3, average anomaly score

anomaly_summary = attack_summary.sort_values(
    "avg_anomaly_score",
    ascending=False
)

plt.figure(figsize=(10, 6))

plt.barh(
    anomaly_summary.index,
    anomaly_summary["avg_anomaly_score"]
)

plt.axvline(
    x=0,
    linestyle="--",
    color="red",
    label="Anomaly Threshold"
)

plt.gca().invert_yaxis()

plt.title("Average Anomaly Score by Attack Category")
plt.xlabel("Average Anomaly Score")
plt.ylabel("Attack Category")
plt.legend()
plt.tight_layout()

plt.savefig(
    report_directory / "attack_anomaly_scores.png",
    dpi=300
)

plt.close()

elapsed_time = time.perf_counter() - start_time

logger.info("Attack category analysis completed successfully.")

logger.info(
    f"Execution time: {elapsed_time:.2f} seconds."
)