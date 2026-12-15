import pandas as pd
import numpy as np
from pathlib import Path 

input_path = Path("data/processed/network_sample.csv")
output_path = Path("data/processed/network_transformed.csv")

df = pd.read_csv(input_path)

print("Data transformation Pipeline")
print("=" * 45)

print(f"Original shape: {df.shape}")

required_columns = ["dur", "proto", "service", "state",
                    "spkts", "dpkts", "sbytes", "dbytes", "attack_cat", "label"]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

print("Required columns validated.")

categorical_columns = ["proto", "service", "state", "attack_cat"]

for col in categorical_columns:
    df[col] = df[col].astype(str).str.strip()
    
print("Categorical values standardized.")

numeric_columns = ["dur", "spkts", "dpkts", "sbytes", "dbytes"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors = "raise")
    
    if (df[col] < 0).any():
        raise ValueError(f"Negative values detected in {col}")
    
print("Numerical measurements validated.")

df["total_packets"] = df["spkts"] + df["dpkts"]

df["total_bytes"] = df["sbytes"] + df["dbytes"]

df["log_total_bytes"] = np.log1p(df["total_bytes"])

df["log_total_packets"] = np.log1p(df["total_packets"])

df["traffic_type"] = df["label"].map({
    0: "Normal",
    1: "Malicious"
})

output_path.parent.mkdir(
    parents=True,
    exist_ok=True
    
)

df.to_csv(output_path, index=False)

print("\nTRANSFORMATION COMPLETE")
print("=" * 45)

print(f"Transformed shape: {df.shape}")
print(f"Output saved to: {output_path}")

print("\nNew Features: ")
print(
    df[
        [ 
         "total_packets",
         "total_bytes",
         "log_total_bytes",
         "log_total_packets",
         "traffic_type"
         ]
    ].head()
)
   
   