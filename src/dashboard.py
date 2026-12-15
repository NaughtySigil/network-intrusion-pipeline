import streamlit as st 
import pandas as pd
import plotly.express as px

from sqlalchemy import text
from db_connection import engine
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

st.set_page_config(
    page_title="Network Security Intelligence",
    page_icon="🛡️",
    layout="wide"
)

st.title("Network Security Intelligence Dashboard")

st.markdown(
    "Network intrusion detection, anomaly analysis "
    "and machine learning performance monitoring."
)

st.divider()

# Data retrieval function

@st.cache_data(ttl=60)
def load_data(query):
    
    with engine.connect() as connection:
        
        return pd.read_sql(
            text(query),
            connection
        )
        
# Retrieve datasets

security_data = load_data(
    "SELECT * FROM vw_security_intelligence"
)

attack_data = load_data(
    "SELECT * FROM vw_attack_performance"
)

protocol_data = load_data(
    "SELECT * FROM vw_protocol_security"
)

threat_data = load_data(
    "SELECT * FROM vw_threat_assessment"
)

disagreement_data = load_data(
    "SELECT * FROM vw_model_disagreement"
)        

traffic_count = load_data(
    "SELECT COUNT(*) AS total FROM network_traffic"
)

#KPI calculations

total_traffic = int(traffic_count["total"].iloc[0])

evaluated_connections = len(security_data)

actual_attacks = int(
    security_data["actual_label"].sum()
)

detected_attacks = int(
    (
        (security_data["actual_label"] == 1) &
        (security_data["predicted_label"] == 1)
    ).sum()
)

accuracy = (
    security_data["actual_label"] ==
    security_data["predicted_label"]
).mean() * 100

detection_rate = (
    detected_attacks / actual_attacks * 100
    if actual_attacks else 0
)

#KPI Display

st.subheader("Network Security Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Network Records",
    f"{total_traffic:,}"
)

col2.metric(
    "Evaluated Connections",
    f"{evaluated_connections:,}"
)

col3.metric(
    "Attacks Detected",
    f"{detected_attacks:,}"
)

col4.metric(
    "Model Accuracy",
    f"{accuracy:.2f}%"
)

col5.metric(
    "Attack Detection Rate",
    f"{detection_rate:.2f}%"
)

st.divider()

#1st Visualization

st.subheader("Threat Level Distribution")

threat_summary = (
    threat_data["threat_level"]
    .value_counts()
    .reset_index()
)

threat_summary.columns = [
    "threat_level",
    "total_connections"
]

fig = px.pie(
    threat_summary,
    names="threat_level",
    values="total_connections",
    hole=0.45,
    color="threat_level",
    color_discrete_map={
        "Critical": "#DC2626",
        "High": "#F97316",
        "Medium": "#EAB308",
        "Low": "#22C55E"
    }
)

fig.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Machine Learning Model Performance")

actual = security_data["actual_label"]

models = {
    "Isolation Forest": (
        security_data["is_anomaly"],
        security_data["anomaly_score"]
    ),
    "Random Forest": (
        security_data["predicted_label"],
        security_data["malicious_probability"]
    )
}

performance_records = []

for model_name, (predictions, scores) in models.items():

    performance_records.append({
        "Model": model_name,
        "Accuracy": accuracy_score(actual, predictions),
        "Precision": precision_score(actual, predictions),
        "Recall": recall_score(actual, predictions),
        "F1 Score": f1_score(actual, predictions),
        "ROC-AUC": roc_auc_score(actual, scores)
    })

performance_df = pd.DataFrame(performance_records)

#Model Performance viz

performance_long = performance_df.melt(
    id_vars="Model",
    var_name="Metric",
    value_name="Score"
)

fig = px.bar(
    performance_long,
    x="Metric",
    y="Score",
    color="Model",
    barmode="group",
    title="Isolation Forest vs. Random Forest",
    text_auto=".3f"
)

fig.update_yaxes(range=[0, 1.1])

st.plotly_chart(fig, use_container_width=True)

#Attack category detection rate

st.divider()

st.subheader("Attack Category Detection Performance")

attack_long = attack_data.melt(
    id_vars="attack_cat",
    value_vars=[
        "isolation_detection_rate",
        "random_forest_detection_rate"
    ],
    var_name="Model",
    value_name="Detection Rate"
)

attack_long["Model"] = attack_long["Model"].replace({
    "isolation_detection_rate": "Isolation Forest",
    "random_forest_detection_rate": "Random Forest"
})

fig = px.bar(
    attack_long,
    x="attack_cat",
    y="Detection Rate",
    color="Model",
    barmode="group",
    title="Detection Rate by Attack Category",
    labels={"attack_cat": "Attack Category"},
    text_auto=".1f"
)

fig.update_yaxes(range=[0, 110])

st.plotly_chart(fig, use_container_width=True)

#Protocol analysis

st.divider()

st.subheader("Network Protocol Security Analysis")

protocol_filtered = protocol_data[
    protocol_data["total_connections"] >= 20
].copy()

fig = px.scatter(
    protocol_filtered,
    x="total_connections",
    y="malicious_percentage",
    size="actual_malicious",
    color="proto",
    hover_name="proto",
    hover_data=[
        "predicted_malicious",
        "anomalous_connections",
        "avg_malicious_probability"
    ],
    title="Malicious Traffic Concentration by Protocol",
    labels={
        "total_connections": "Total Connections",
        "malicious_percentage": "Malicious Traffic (%)",
        "proto": "Protocol"
    },
    log_x=True,
    size_max=55
)

st.plotly_chart(fig, use_container_width=True)

#Model agreement


st.divider()

st.subheader("Model Agreement Analysis")

agreement_summary = (
    disagreement_data
    .groupby(["detection_status", "actual_label"])
    .size()
    .reset_index(name="total_connections")
)

agreement_summary["traffic_type"] = (
    agreement_summary["actual_label"].map({
        0: "Normal",
        1: "Malicious"
    })
)

fig = px.bar(
    agreement_summary,
    x="total_connections",
    y="detection_status",
    color="traffic_type",
    orientation="h",
    barmode="stack",
    title="Model Agreement by Actual Traffic Type",
    labels={
        "total_connections": "Total Connections",
        "detection_status": "Detection Status",
        "traffic_type": "Actual Traffic Type"
    },
    color_discrete_map={
        "Normal": "#22C55E",
        "Malicious": "#DC2626"
    },
    text_auto=True
)

st.plotly_chart(fig, use_container_width=True)

#Sidebar for dashboard

st.sidebar.header("Security Investigation")

st.sidebar.markdown(
    "Filter network connections to investigate "
    "potential security threats."
)

selected_protocols = st.sidebar.multiselect(
    "Network Protocol",
    options=sorted(threat_data["proto"].unique())
)

selected_attacks = st.sidebar.multiselect(
    "Actual Attack Category",
    options=sorted(threat_data["attack_cat"].unique())
)

selected_threats = st.sidebar.multiselect(
    "Threat Level",
    options=["Critical", "High", "Medium", "Low"]
)

minimum_probability = st.sidebar.slider(
    "Minimum Malicious Probability",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.05
)

#Applying filters

filtered_data = threat_data.copy()

if selected_protocols:
    filtered_data = filtered_data[
        filtered_data["proto"].isin(selected_protocols)
    ]

if selected_attacks:
    filtered_data = filtered_data[
        filtered_data["attack_cat"].isin(selected_attacks)
    ]

if selected_threats:
    filtered_data = filtered_data[
        filtered_data["threat_level"].isin(selected_threats)
    ]

filtered_data = filtered_data[
    filtered_data["malicious_probability"]
    >= minimum_probability
]

#Investigative KPIs

st.divider()

st.header("Threat Investigation")

filtered_connections = len(filtered_data)

critical_connections = (
    filtered_data["threat_level"] == "Critical"
).sum()

predicted_malicious = (
    filtered_data["predicted_label"] == 1
).sum()

anomalous_connections = (
    filtered_data["is_anomaly"] == 1
).sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Matching Connections",
    f"{filtered_connections:,}"
)

col2.metric(
    "Critical Connections",
    f"{critical_connections:,}"
)

col3.metric(
    "Predicted Malicious",
    f"{predicted_malicious:,}"
)

col4.metric(
    "Anomalous Connections",
    f"{anomalous_connections:,}"
)

#Searchable threat table

st.subheader("Network Connection Investigation")

search_id = st.text_input(
    "Search by Traffic ID",
    placeholder="Enter a traffic ID"
)

investigation_data = filtered_data.copy()

if search_id.strip():

    investigation_data = investigation_data[
        investigation_data["traffic_id"]
        .astype(str)
        .str.contains(search_id.strip(), regex=False)
    ]

investigation_data = investigation_data.sort_values(
    by="malicious_probability",
    ascending=False
)

#Display table  

display_columns = [
    "traffic_id",
    "proto",
    "service",
    "attack_cat",
    "actual_label",
    "predicted_label",
    "malicious_probability",
    "is_anomaly",
    "anomaly_score",
    "threat_level"
]

st.dataframe(
    investigation_data[display_columns],
    hide_index=True,
    height=500,

    column_config={

        "traffic_id": "Traffic ID",

        "proto": "Protocol",

        "service": "Service",

        "attack_cat": "Actual Attack Category",

        "actual_label": "Actual Label",

        "predicted_label": "Predicted Label",

        "malicious_probability":
            st.column_config.ProgressColumn(
                "Malicious Probability",
                min_value=0.0,
                max_value=1.0,
                format="%.3f"
            ),

        "is_anomaly": "Anomaly Flag",

        "anomaly_score":
            st.column_config.NumberColumn(
                "Anomaly Score",
                format="%.4f"
            ),

        "threat_level": "Threat Level"
    }
)

#Export function

csv_data = investigation_data[
    display_columns
].to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Investigation Results",
    data=csv_data,
    file_name="security_investigation.csv",
    mime="text/csv"
)