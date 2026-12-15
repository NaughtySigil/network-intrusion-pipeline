import pandas as pd
import matplotlib.pyplot as plt
import joblib

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    roc_curve
)

from logger import logger

project_root = Path(__file__).resolve().parent.parent

processed_directory = project_root/ "data/processed"
report_directory = project_root/ "reports"
model_directory = project_root/ "models"

report_directory.mkdir(parents=True, exist_ok=True)

anomaly = pd.read_csv(
    processed_directory/ "anomaly_results.csv"
    
)

classifier = pd.read_csv(
    processed_directory/ "classification_results.csv"
)

results = anomaly.merge(
    classifier,
    on="traffic_id",
    how="inner",
    suffixes=("_anomaly", "_classifier"),
    validate="one_to_one"
)

if len(results) != len(anomaly) or len(results) != len(classifier):
    raise ValueError("Model results contain mismatched traffic IDs")

if not results["actual_labels_anomaly"].equals(
    results["actual_labels_classifier"]
):
    raise ValueError("Actaul classification labels do not match.")

results["actual_label"] = results["actual_labels_anomaly"]

print("\nCOMBINED MODEL RESULTS")
print("=" * 50)
print(results.head())

logger.info(f"matched records: {len(results)}")

def calculate_metrics(y_true, y_pred, scores):
    
    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0,1]
    ).ravel()
    
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred),
        "Recall": recall_score(y_true, y_pred),
        "F1 Score": f1_score(y_true, y_pred),
        "ROC-AUC": roc_auc_score(y_true, scores),
        "False Positive Rate": fp/(fp + tn),
        "False Negative Rate": fn/(fn + tp)
    }
    
y_true = results["actual_label"]

anomaly_metrics = calculate_metrics(
    y_true,
    results["is_anomaly"],
    results["anomaly_score"]
)

classifier_metrics = calculate_metrics(
    y_true,
    results["predicted_label"],
    results["malicious_probability"]
)

comparison = pd.DataFrame({
    "Isolation Forest": anomaly_metrics,
    "Random Forest": classifier_metrics
})

print("\nMODEL PERFORMANCE COMPARISON")
print("=" * 50)
print(comparison.round(4))

comparison.to_csv(
    report_directory / "model_comparison.csv"
)    

performance_metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1 Score",
    "ROC-AUC"
]

# Visual 1
comparison.loc[performance_metrics].plot(
    kind="bar",
    figsize=(10, 6),
    rot=0
)

plt.title("Network Intrusion Model Performance")
plt.ylabel("Performance Score")
plt.ylim(0, 1.1)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    report_directory / "model_performance_comparison.png",
    dpi=300
)

plt.close()

# Visual 2
anomaly_fpr, anomaly_tpr, _ = roc_curve(
    y_true,
    results["anomaly_score"]
)

classifier_fpr, classifier_tpr, _ = roc_curve(
    y_true,
    results["malicious_probability"]
)

plt.figure(figsize=(9, 6))

plt.plot(
    anomaly_fpr,
    anomaly_tpr,
    label=f"Isolation Forest ({anomaly_metrics['ROC-AUC']:.4f})"
)

plt.plot(
    classifier_fpr,
    classifier_tpr,
    label=f"Random Forest ({classifier_metrics['ROC-AUC']:.4f})"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Classifier"
)

plt.title("Network Intrusion ROC Comparison")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    report_directory / "model_roc_comparison.png",
    dpi=300
)

plt.close()

# Visual 3

classifier_pipeline = joblib.load(
    model_directory / "random_forest.joblib"
)

print(classifier_pipeline.named_steps.keys())

preprocessor = classifier_pipeline.named_steps["preprocessor"]

model = classifier_pipeline.steps[-1][1]


feature_names = preprocessor.get_feature_names_out()


importance_scores = model.feature_importances_


feature_importance = pd.DataFrame({
    "feature": feature_names,
    "importance": importance_scores
})

feature_importance = feature_importance.sort_values(
    "importance",
    ascending=False
)

print("\nTOP 15 MOST IMPORTANT FEATURES")
print("=" * 50)
print(feature_importance.head(15))

feature_importance.to_csv(
    report_directory / "feature_importance.csv",
    index=False
)

top_features = feature_importance.head(15)

plt.figure(figsize=(11, 8))

plt.barh(
    top_features["feature"],
    top_features["importance"]
)

plt.gca().invert_yaxis()

plt.title("Top 15 Network Intrusion Features")
plt.xlabel("Feature Importance")
plt.ylabel("Network Feature")
plt.tight_layout()

plt.savefig(
    report_directory / "random_forest_feature_importance.png",
    dpi=300
)

plt.close()

logger.info("Model comparison completed successfully.")