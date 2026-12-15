import pandas as pd
from sqlalchemy import text

from db_connection import engine
from logger import logger

def prepare_data():
    
    logger.info("Machine learning data preparation started.")
    
    query = text("""
                 SELECT *
                 FROM network_traffic
                 Order BY id;
                 """)
    
    with engine.connect() as connections:
        df = pd.read_sql(query, connections)
        
    logger.info(f"Records retrieved: {len(df)}")
    logger.info(f"Columns retrieved: {len(df.columns)}")
    
    record_ids = df["id"].copy()
    
    y = df["label"].copy()
    
    X = df.drop(columns=[
        "id",
        "label",
        "attack_cat",
        "traffic_type"
    ])
    
    numerical_features = X.select_dtypes(
        include="number"
    ).columns.tolist()
    
    categorical_features = X.select_dtypes(
        exclude="number"
    ).columns.tolist()    
    
    logger.info(f"Total features: {X.shape[1]}")
    logger.info(f"Numerical features: {len(numerical_features)}")
    logger.info(f"Categorical features: {len(categorical_features)}")
    
    logger.info(f"Machine learning data prep completed.")
    
    return X, y, record_ids

if __name__ == "__main__":

    X, y, record_ids = prepare_data()

    print("\nFEATURE DATASET")
    print("=" * 45)
    print(X.head())

    print("\nFEATURE DIMENSIONS")
    print(X.shape)

    print("\nTARGET DISTRIBUTION")
    print(y.value_counts())

    print("\nCATEGORICAL FEATURES")
    print(X.select_dtypes(exclude="number").columns.tolist())