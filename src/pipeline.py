import subprocess
import sys
import time
import os
from pathlib import Path
from logger import logger

project_root = Path(__file__).resolve().parent.parent
src_directory = project_root /"src"

def run_stage(stage_name, script_name):
    logger.info(f"Starting stage: {stage_name}")
    
    start_time = time.perf_counter()
    
    subprocess.run(
        [sys.executable, str(src_directory / script_name)],
        cwd=project_root,
        check=True,
        env={
            **os.environ,
            "MPLBACKEND": "Agg"
        }
    )
    
    elapsed_time = time.perf_counter() - start_time
    
    logger.info(
        f"Completed stage: {stage_name} "
        f"in {elapsed_time:.2f} seconds."
    )
    
def run_pipeline():
    
    pipeline_start = time.perf_counter()
    
    logger.info("=" * 50)
    logger.info("NETWORK INTRUSION PIPELINE STARTED")
    logger.info("=" * 50)
    
    try:
        
        # for data engineering
        run_stage("Data Extraction", "sample_data.py")
        run_stage("Data Validation", "validate_data.py")
        run_stage("Data Transformation", "transform.py")
        run_stage("Data Initialization", "init_db.py")
        run_stage("Data Ingestion", "load.py")
        
        #for ML
        run_stage("Anomaly Detection", "anomaly_detection.py")
        run_stage("Anomaly Evaluation", "evaluate_anomaly.py")
        run_stage("Predictive Classification", "train_classifier.py")
        
        #For Analytics
        run_stage("Model Comparison", "compare_models.py")
        run_stage("Attack Category Analysis", "analyze_attacks.py")
        
        #Storage
        
        run_stage("Prediction Ingestion", "load_predictions.py")
        run_stage("Analytical View Creation", "create_view.py")
        
        
        elapsed_time = time.perf_counter() - pipeline_start
        
        logger.info("=" * 50)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info(f"Total Execution time: {elapsed_time:.2f} seconds")
        
    except Exception:
        
        logger.exception("PIPELINE EXECUTION FAILED")
        
        raise

if __name__ == "__main__":
    
    run_pipeline()        
            