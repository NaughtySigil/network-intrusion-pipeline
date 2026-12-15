import pandas as pd
import joblib 
import time

from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline 
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score
    
)

from prepare_ml import prepare_data
from preprocess import split_data, build_preprocessor
from logger import logger

def train_anomaly_model():
    
    start_time = time.perf_counter()
    logger.info("Anomaly detection started. ")
    
    X, y, record_ids = prepare_data()
    
    (
        X_train, X_test,
        y_train, y_test,
        train_ids, test_ids
    ) = split_data(X, y, record_ids)
    
    X_normal = X_train[y_train == 0]
    
    logger.info(
        f"Normal training records: {len(X_normal)}"
    )
    
    preprocessor = build_preprocessor(X_normal)
    
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42,
        n_jobs=-1
    )
    
    anomaly_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])
    
    logger.info("Training Iso Forest.")
    
    anomaly_pipeline.fit(X_normal)
    
    logger.info("Model training completed")
    
    raw_predictions = anomaly_pipeline.predict(X_test)
    
    predictions = (raw_predictions == -1).astype(int)
    
    anomaly_scores = -anomaly_pipeline.decision_function(
        X_test
    )
    
    print("\nANOMALY DETECTION RESULTS")
    print("=" * 50)
    
    print("\nConfusion Metrix:")
    print(confusion_matrix(y_test, predictions, labels=[0,1]))
    
    print("\nClassification Report: ")
    print(classification_report(
        y_test,
        predictions,
        labels=[0,1],
        target_names=["Normal", "Malicious"],
        zero_division=0
    ))
    
    print("\nROC-AUC Score:")
    print(round(
        roc_auc_score(y_test, anomaly_scores), 4
    ))
    
    results = pd.DataFrame({
        "traffic_id": test_ids.to_numpy(),
        "actual_labels": y_test.to_numpy(),
        "is_anomaly": predictions,
        "anomaly_score": anomaly_scores
    })
    
    print("\nANOMALY DISTRIBUTION")
    print(results["is_anomaly"].value_counts())
    
    print("\nTOP 10 ANOMALOUS CONNECTIONS")
    print(
        results.sort_values(
            "anomaly_score",
            ascending=False
        ).head(10)
    )
    
    project_root = Path(__file__).resolve().parent.parent

    model_directory = project_root / "models"
    model_directory.mkdir(parents=True, exist_ok=True)

    
    joblib.dump(
        anomaly_pipeline,
        model_directory / "isolation_forest.joblib"
    )

    
    results.to_csv(
        project_root / "data/processed/anomaly_results.csv",
        index=False
    )

    elapsed_time = time.perf_counter() - start_time

    logger.info("Anomaly detection completed.")

    logger.info(
        f"Execution time: {elapsed_time:.2f} seconds."
    )

    return results


if __name__ == "__main__":

    train_anomaly_model()