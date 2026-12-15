import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/raw/UNSW_NB15_training-set.csv")

sample_df, remaining_df = train_test_split(df, train_size =30000,
    stratify=df["attack_cat"],
    random_state=42 )

sample_df.to_csv("data/processed/network_sample.csv",
                 index=False)

print("Original dataset:", df.shape)
print("Sample dataset:", sample_df.shape)

print("\nAttack Categories:")
print(sample_df["attack_cat"].value_counts())

print("\nTraffic Classification:")
print(sample_df["label"].value_counts())