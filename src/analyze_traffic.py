import pandas as pd
import matplotlib.pyplot as plt 
 
df = pd.read_csv("data/processed/network_sample.csv")

features = ["dur", "spkts", "dpkts", "sbytes", "dbytes"]

comparison = df.groupby("label")[features].median()

comparison.index = comparison.index.map({
    0: "Normal",
    1: "malicious"
})

print("Network traffic comparison")
print("=" *45)

print(comparison.round(2))

normal = df[df["label"] == 0]["spkts"]
malicious = df[df["label"] == 1]["spkts"]

plt.figure(figsize=(10,6))

plt.boxplot(
    [normal, malicious],
    tick_labels=["Normal", "Malicious"],
    showfliers=False
)

plt.title("Source Packet Distribution by Traffic Classification")
plt.xlabel("Traffic Classification")
plt.ylabel("Source Packet Count")

plt.tight_layout()



attack_analysis = df.groupby("attack_cat").agg(
    total_records=("spkts", "count"),
    avg_packets=("spkts", "mean"),
    median_packets=("spkts", "median"),
    max_packets=("spkts", "max")
)


attack_analysis = attack_analysis.sort_values(
    by="median_packets",
    ascending=False
)

print("\nPACKET ANALYSIS BY ATTACK CATEGORY")
print("=" * 50)

print(attack_analysis.round(2))

plt.figure(figsize=(11, 6))

plt.barh(
    attack_analysis.index,
    attack_analysis["median_packets"]
)

plt.title("Median Source Packets by Attack Category")
plt.xlabel("Median Source Packet Count")
plt.ylabel("Attack Category")

plt.gca().invert_yaxis()

plt.tight_layout()


duration_analysis = df.groupby("label")["dur"].agg(
    ["mean", "median", "min", "max"]
)

duration_analysis.index = ["Normal", "Malicious"]

print("\nConnection Duration Analysis")
print("=" * 45)

print(duration_analysis.round(4))

print("\nNETWORK PROTOCOL DISTRIBUTION")
print("=" * 45)

print(df["proto"].value_counts().head(10))

# Compare protocols and traffic classifications

protocol_analysis = pd.crosstab(
    df["proto"],
    df["label"]
)

protocol_analysis.columns = ["Normal", "Malicious"]

# Add total connections
protocol_analysis["Total"] = (
    protocol_analysis["Normal"] +
    protocol_analysis["Malicious"]
)

# Calculate malicious traffic percentage
protocol_analysis["Malicious_Percentage"] = (
    protocol_analysis["Malicious"] /
    protocol_analysis["Total"]
) * 100

# Sort by total connections
protocol_analysis = protocol_analysis.sort_values(
    by="Total",
    ascending=False
)

print("\nPROTOCOL SECURITY ANALYSIS")
print("=" * 45)

print(protocol_analysis.head(10).round(2))

top_protocols = protocol_analysis.head(5)

plt.figure(figsize=(10, 6))

plt.bar(
    top_protocols.index,
    top_protocols["Malicious_Percentage"]
)

plt.title("Malicious Traffic Percentage by Protocol")
plt.xlabel("Network Protocol")
plt.ylabel("Malicious Traffic (%)")

plt.ylim(0, 100)
plt.tight_layout()

plt.savefig(
    "reports/protocol_analysis.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nProtocol visualization saved successfully!")

plt.show()