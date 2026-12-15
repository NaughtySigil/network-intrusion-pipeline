import time

from sqlalchemy import text
from db_connection import engine
from logger import logger

start_time = time.perf_counter()

logger.info("Analytical view creation started")

#1st View

security_intelligence_view = """
CREATE OR REPLACE VIEW vw_security_intelligence AS

SELECT
    n.id AS traffic_id,
    n.proto,
    n.service,
    n.state,
    n.dur,
    n.spkts,
    n.dpkts,
    n.total_packets,
    n.total_bytes,
    n.attack_cat,
    n.label AS actual_label,
    n.traffic_type,
    a.is_anomaly,
    a.anomaly_score,
    c.predicted_label,
    c.malicious_probability

FROM network_traffic n

INNER JOIN anomaly_predictions a
    ON n.id = a.traffic_id

INNER JOIN classification_predictions c
    ON n.id = c.traffic_id;
"""
#2nd view - attack performance

attack_performance_view = """
CREATE OR REPLACE VIEW vw_attack_performance AS

SELECT
    attack_cat,

    COUNT(*) AS total_attacks,

    SUM(is_anomaly) AS isolation_detected,

    SUM(predicted_label) AS random_forest_detected,

    COUNT(*) - SUM(is_anomaly)
        AS isolation_missed,

    COUNT(*) - SUM(predicted_label)
        AS random_forest_missed,

    ROUND(AVG(is_anomaly) * 100, 2)
        AS isolation_detection_rate,

    ROUND(AVG(predicted_label) * 100, 2)
        AS random_forest_detection_rate

FROM vw_security_intelligence

WHERE actual_label = 1

GROUP BY attack_cat;
"""

# View 3 - Protocol security

protocol_security_view = """
CREATE OR REPLACE VIEW vw_protocol_security AS

SELECT
    proto,

    COUNT(*) AS total_connections,

    SUM(actual_label) AS actual_malicious,

    SUM(predicted_label) AS predicted_malicious,

    SUM(is_anomaly) AS anomalous_connections,

    ROUND(AVG(actual_label) * 100, 2)
        AS malicious_percentage,

    ROUND(
        AVG(malicious_probability)::numeric,
        4
    ) AS avg_malicious_probability

FROM vw_security_intelligence

GROUP BY proto;
"""

# View 4 - Threat assessment 

threat_assessment_view = """
CREATE OR REPLACE VIEW vw_threat_assessment AS

SELECT
    traffic_id,
    proto,
    service,
    actual_label,
    attack_cat,
    is_anomaly,
    anomaly_score,
    predicted_label,
    malicious_probability,

    CASE

        WHEN malicious_probability >= 0.90
            AND is_anomaly = 1
            THEN 'Critical'

        WHEN malicious_probability >= 0.75
            THEN 'High'

        WHEN malicious_probability >= 0.50
            OR is_anomaly = 1
            THEN 'Medium'

        ELSE 'Low'

    END AS threat_level

FROM vw_security_intelligence;
"""

# View 5 - Model disagreement

model_disagreement_view = """
CREATE OR REPLACE VIEW vw_model_disagreement AS

SELECT
    traffic_id,
    proto,
    service,
    attack_cat,
    actual_label,
    is_anomaly,
    anomaly_score,
    predicted_label,
    malicious_probability,

    CASE

        WHEN is_anomaly = 1
            AND predicted_label = 1
            THEN 'Both Detected'

        WHEN is_anomaly = 1
            AND predicted_label = 0
            THEN 'Isolation Forest Only'

        WHEN is_anomaly = 0
            AND predicted_label = 1
            THEN 'Random Forest Only'

        ELSE 'Neither Detected'

    END AS detection_status

FROM vw_security_intelligence;
"""

views = {
    "Security Intelligence": security_intelligence_view,
    "Attack Performance": attack_performance_view,
    "Protocol Security": protocol_security_view,
    "Threat Assessment": threat_assessment_view,
    "Model Disagreement": model_disagreement_view
}

try:

    with engine.begin() as connection:

        for view_name, query in views.items():

            logger.info(f"Creating view: {view_name}")

            connection.execute(text(query))

            logger.info(
                f"View created successfully: {view_name}"
            )

    logger.info("All analytical views created successfully.")

except Exception:

    logger.exception("Analytical view creation failed.")

    raise

elapsed_time = time.perf_counter() - start_time

logger.info(
    f"Execution time: {elapsed_time:.2f} seconds."
)