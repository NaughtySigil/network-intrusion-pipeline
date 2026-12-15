import pandas as pd

df = pd.read_csv("data/processed/network_sample.csv")

print("Network traffic data validation")
print("=" * 45)

print("\nDataset Shape:")
print(df.shape)

print("\nTotal Missing Values:")
print(df.isnull().sum().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nDuplicates Excluding ID:")
print(df.drop(columns=["id"]).duplicated().sum())

print("\nData types:")
print(df.dtypes.value_counts())

print("\nNumerical Summary:")
print(df[["dur", "spkts", "dpkts", "sbytes", "dbytes"]].describe())

print("\nTraffic Classification (%):")
print(
    df["label"].value_counts(normalize=True) * 100)