import sqlite3
import pandas as pd
from sklearn.ensemble import IsolationForest


# ==========================================
# LOAD SCAN HISTORY
# ==========================================

def load_scan_data():

    connection = sqlite3.connect("chainguard.db")

    query = """
    SELECT
        product_id,
        scan_time,
        scan_result
    FROM Scan_History
    """

    df = pd.read_sql_query(query, connection)

    connection.close()

    return df


# ==========================================
# ML-BASED ANOMALY DETECTION
# ==========================================

def detect_anomalies():

    df = load_scan_data()

    if len(df) < 5:
        return {
            "message": "Insufficient scan data. At least 5 records are required.",
            "results": []
        }

    # Convert scan time into datetime
    df["scan_time"] = pd.to_datetime(df["scan_time"])

    # Extract ML features
    df["scan_hour"] = df["scan_time"].dt.hour

    df["product_scan_count"] = df.groupby(
        "product_id"
    )["product_id"].transform("count")

    df["scan_result_encoded"] = df["scan_result"].map({
        "Verified": 0,
        "Expired": 1,
        "Suspicious": 2,
        "Unverified": 3,
        "Inactive": 4,
        "Not Registered": 5
    }).fillna(6)

    features = df[[
        "scan_hour",
        "product_scan_count",
        "scan_result_encoded"
    ]]

    # Train Isolation Forest
    model = IsolationForest(
        contamination=0.2,
        random_state=42
    )

    df["anomaly"] = model.fit_predict(features)

    # Convert predictions
    df["Detection Status"] = df["anomaly"].map({
        1: "Normal",
        -1: "Anomaly"
    })

    return {
        "message": "Anomaly detection completed successfully.",
        "results": df[[
            "product_id",
            "scan_time",
            "scan_result",
            "Detection Status"
        ]].to_dict(orient="records")
    }