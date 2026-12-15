import pandas as pd 

df = pd.read_csv("data/raw/UNSW_NB15_training-set.csv")

print("dataset shape:")
print(df.shape)

print("\nFirst five records:")
print(df.head())

print("\nDataset information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nTraffic classification:")
print(df["label"].value_counts())

print("\nAttack categories:")
print(df["attack_cat"].value_counts())

