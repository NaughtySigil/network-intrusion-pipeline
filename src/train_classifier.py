import pandas as pd 
import joblib
import time

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    accuracy_score
)

from prepare_ml import prepare_data
from preprocess import split_data, build_preprocessor
from logger import logger

def train_classifier():
    
    start_time = time.perf_counter()
    
    logger.info("Random Forest Classification Started.")
    
    X, y, record_ids = prepare_data()
    
    (
        X_train, X_test,
        y_train, y_test,
        train_ids, test_ids
    ) = split_data(X, y, record_ids)
    
    preprocessor = build_preprocessor(X_train)
    
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
    
    classifier_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("models", model)
    ])
    
    logger.info("Training Random FOrest.")
    
    classifier_pipeline.fit(X_train, y_train)
    
    logger.info("Model training completed.")
    
    
    predictions = classifier_pipeline.predict(X_test)
    
    probabilities = classifier_pipeline.predict_proba(
        X_test
    )[:, 1]
    
    print("\nRANDOM FOREST CLASSIFICATION RESULTS")
    print("=" * 50)
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=[0,1]
    ))
    
    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=[0,1],
        target_names=["Normal", "Malicious"],
        zero_division=0
    ))
    
    print("\nAccuracy:")
    print(round(accuracy_score(y_test, predictions),4
    ))
    
    print("\nROC-AUC Score:")
    print(round(
        roc_auc_score(y_test, probabilities), 4
    ))
    
    results = pd.DataFrame({
        "traffic_id": test_ids.to_numpy(),
        "actual_labels": y_test.to_numpy(),
        "predicted_label": predictions,
        "malicious_probability": probabilities
    })
    
    print("\nPREDICITION DISTRIBUTION")
    print(results["predicted_label"].value_counts())
    
    print("\nTOP 10 HIGHEST MALICIOUS PROBABILITIES")
    print(
        results.sort_values(
            "malicious_probability",
            ascending=False
        ).head(10)
    )
    
    project_root = Path(__file__).resolve().parent.parent
    
    model_directory = project_root / "models"
    model_directory.mkdir(parents=True, exist_ok=True)
    
    joblib.dump(
        classifier_pipeline,
        model_directory / "random_forest.joblib"
    )
    
    results.to_csv(
        project_root /"data/processed/classification_results.csv",
        index=False
    )
    
    elapsed_time = time.perf_counter() - start_time
    
    logger.info("Random Forest classification completed.")
    
    logger.info(
        f"Execution time: {elapsed_time:.2f} seconds."
    )
    
    return results

if __name__ == "__main__":
    train_classifier()