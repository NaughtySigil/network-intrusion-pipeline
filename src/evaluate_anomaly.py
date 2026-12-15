import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    confusion_matrix,
    roc_curve,
    roc_auc_score
)

from logger import logger

# Locate project directories
project_root = Path(__file__).resolve().parent.parent

file_path = (
    project_root / "data/processed/anomaly_results.csv"
)

report_directory = project_root / "reports"

report_directory.mkdir(parents=True, exist_ok=True)

# Load anomaly detection results
df = pd.read_csv(file_path)

logger.info("Anomaly model evaluation started.")

# Define actual and predicted values
y_true = df["actual_labels"]
y_pred = df["is_anomaly"]
scores = df["anomaly_score"]

# Generate confusion matrix
cm = confusion_matrix(y_true, y_pred, labels=[0, 1])

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Normal", "Malicious"]
)

display.plot(cmap="Blues")

plt.title("Isolation Forest Confusion Matrix")
plt.tight_layout()

plt.savefig(
    report_directory / "anomaly_confusion_matrix.png",
    dpi=300
)

plt.close()

# Calculate ROC curve
fpr, tpr, thresholds = roc_curve(y_true, scores)

auc_score = roc_auc_score(y_true, scores)

plt.figure(figsize=(8, 6))

plt.plot(
    fpr,
    tpr,
    label=f"Isolation Forest (AUC = {auc_score:.4f})"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Classifier"
)

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("Isolation Forest ROC Curve")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    report_directory / "anomaly_roc_curve.png",
    dpi=300
)

plt.close()

# Separate scores by actual classification
normal_scores = df.loc[
    y_true == 0, "anomaly_score"
]

malicious_scores = df.loc[
    y_true == 1, "anomaly_score"
]

plt.figure(figsize=(10, 6))

plt.hist(
    normal_scores,
    bins=50,
    alpha=0.6,
    density=True,
    label="Normal Traffic"
)

plt.hist(
    malicious_scores,
    bins=50,
    alpha=0.6,
    density=True,
    label="Malicious Traffic"
)

plt.axvline(
    x=0,
    linestyle="--",
    label="Anomaly Threshold"
)

plt.xlabel("Anomaly Score")
plt.ylabel("Probability Density")
plt.title("Anomaly Score Distribution by Traffic Type")

plt.legend()
plt.tight_layout()

plt.savefig(
    report_directory / "anomaly_score_distribution.png",
    dpi=300
)

plt.close()

logger.info("Anomaly model evaluation completed.")