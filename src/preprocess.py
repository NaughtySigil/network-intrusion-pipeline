import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

from prepare_ml import prepare_data
from logger import logger

def split_data(X, y, record_ids):
    
    logger.info("Dataset partitioning started.")
    
    groups = pd.util.hash_pandas_object(
        X,
        index=False   
    )
    
    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.2,
        random_state=42
        
    )
    
    train_index, test_index = next(
        splitter.split(X, y, groups=groups)
    )
    
    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]
    
    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]
    
    train_ids = record_ids.iloc[train_index]
    test_ids = record_ids.iloc[test_index]
    
    overlap = set(groups.iloc[train_index]).intersection(groups.iloc[test_index]
                                                         )
    
    if overlap:
        raise ValueError("Feature pattern overlap detected")
    
    logger.info(f"Training records: {len(X_train)}")
    logger.info(f"Testing records: {len(X_test)}")
    logger.info(f"Overlapping feature groups: {len(overlap)}")

    return (
        X_train, X_test,
        y_train, y_test,
        train_ids, test_ids
    )

def build_preprocessor(X):

    numerical_features = X.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_features = X.select_dtypes(
        exclude="number"
    ).columns.tolist()

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features
            ),
            (
                "numerical",
                "passthrough",
                numerical_features
            )
        ]
    )

    return preprocessor


if __name__ == "__main__":

    X, y, record_ids = prepare_data()

    (
        X_train, X_test,
        y_train, y_test,
        train_ids, test_ids
    ) = split_data(X, y, record_ids)

    preprocessor = build_preprocessor(X_train)

    X_train_encoded = preprocessor.fit_transform(X_train)
    X_test_encoded = preprocessor.transform(X_test)

    print("\nENCODED DATASET DIMENSIONS")
    print("=" * 45)

    print("Training:", X_train_encoded.shape)
    print("Testing:", X_test_encoded.shape)

    print("\nTRAINING CLASS DISTRIBUTION")
    print(y_train.value_counts(normalize=True) * 100)

    print("\nTESTING CLASS DISTRIBUTION")
    print(y_test.value_counts(normalize=True) * 100)

    print("\nENCODED FEATURE NAMES")
    print(preprocessor.get_feature_names_out()[:20])

    logger.info("Feature preprocessing completed.")