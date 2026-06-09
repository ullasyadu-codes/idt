"""
ThermoSense — Flask Backend
============================
Real-Time Temperature Monitoring System
Backend API with Cloud Database integration placeholders.

Run:
    pip install flask flask-cors
    python app.py

API endpoints are consumed by the frontend via fetch() calls.
All cloud/database imports are clearly marked with:
    # REFERENCE CODE - TO BE UPDATED LATER
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
import random
import time
import threading

# ============================================================
# REFERENCE CODE - TO BE UPDATED LATER
# Cloud Database Imports
# Uncomment and configure whichever cloud provider you use.
# ============================================================

# ---- Option A: Firebase (Firestore) ----
# from firebase_admin import credentials, firestore, initialize_app
# cred = credentials.Certificate("path/to/your-firebase-serviceAccountKey.json")
# firebase_app = initialize_app(cred)
# db = firestore.client()

# ---- Option B: AWS DynamoDB ----
# import boto3
# dynamodb = boto3.resource(
#     'dynamodb',
#     region_name='us-east-1',
#     aws_access_key_id='YOUR_ACCESS_KEY',       # REFERENCE CODE - TO BE UPDATED LATER
#     aws_secret_access_key='YOUR_SECRET_KEY'    # REFERENCE CODE - TO BE UPDATED LATER
# )
# table = dynamodb.Table('ThermoSenseReadings')

# ---- Option C: AWS IoT + TimeStream ----
# import boto3
# timestream = boto3.client('timestream-query', region_name='us-east-1')

# ============================================================
# END REFERENCE CODE
# ============================================================


app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from the frontend


# ============================================================
# IN-MEMORY DATA STORE
# (Replace with cloud DB calls when credentials are ready)
# ============================================================

sensor_readings = []       # Live ring buffer of last 500 readings
alert_log = []             # All triggered alerts
total_reading_count = 0    # Global reading counter
current_state = {
    "temperature": 27.4,
    "condition": "Normal",
    "bluetooth_active": True,
    "setpoint": 25.0,
    "override_mode": "Heat",
    "last_updated": datetime.now().isoformat(),
    "node_id": "A1",
    "node_status": "Online",
}

# Device settings (in-memory; persist to DB later)
device_settings = {
    "max_temp_threshold": 34.0,
    "min_temp_threshold": 16.0,
    "spike_rate_threshold": 3.0,
    "polling_interval_s": 5,
    "email_alerts": True,
    "sound_alarm": False,
    "auto_calibration": True,
    "bt_auto_connect": True,
    "temp_unit": "Celsius",
    "cloud_sync": True,
    "sync_interval_s": 60,
    "log_retention_days": 30,
}


# ============================================================
# CLOUD DATABASE HELPER FUNCTIONS
# These are stubs. Replace body with real DB calls later.
# ============================================================

def fetch_latest_reading_from_cloud():
    """
    Fetch the most recent sensor reading from Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # doc = db.collection('readings').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(1).get()
    # return doc[0].to_dict() if doc else None

    # AWS DynamoDB example:
    # response = table.query(
    #     KeyConditionExpression=Key('node_id').eq('A1'),
    #     ScanIndexForward=False,
    #     Limit=1
    # )
    # return response['Items'][0] if response['Items'] else None
    """
    # ---- SIMULATION (remove when cloud is connected) ----
    if not sensor_readings:
        return None
    return sensor_readings[-1]


def fetch_readings_range_from_cloud(hours: int = 12):
    """
    Fetch all readings within the past N hours from Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # cutoff = datetime.now() - timedelta(hours=hours)
    # docs = db.collection('readings') \
    #          .where('timestamp', '>=', cutoff.isoformat()) \
    #          .order_by('timestamp').get()
    # return [d.to_dict() for d in docs]

    # AWS DynamoDB (TimeStream) example:
    # query_str = f'''
    #   SELECT time, measure_value::double AS temperature
    #   FROM "ThermoSenseDB"."readings"
    #   WHERE node_id = 'A1'
    #     AND time > ago({hours}h)
    #   ORDER BY time ASC
    # '''
    # result = timestream.query(QueryString=query_str)
    # return result['Rows']
    """
    # ---- SIMULATION ----
    cutoff = datetime.now() - timedelta(hours=hours)
    return [r for r in sensor_readings if datetime.fromisoformat(r["timestamp"]) >= cutoff]


def push_reading_to_cloud(reading: dict):
    """
    Write a new reading to the Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # db.collection('readings').add(reading)

    # AWS DynamoDB example:
    # table.put_item(Item=reading)
    """
    # ---- SIMULATION (store in memory only) ----
    sensor_readings.append(reading)
    if len(sensor_readings) > 500:
        sensor_readings.pop(0)


def push_alert_to_cloud(alert: dict):
    """
    Write a new alert event to the Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # db.collection('alerts').add(alert)

    # AWS DynamoDB example:
    # alerts_table.put_item(Item=alert)
    """
    # ---- SIMULATION ----
    alert_log.append(alert)


def fetch_alerts_from_cloud(limit: int = 50):
    """
    Retrieve recent alerts from Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # docs = db.collection('alerts') \
    #          .order_by('timestamp', direction=firestore.Query.DESCENDING) \
    #          .limit(limit).get()
    # return [d.to_dict() for d in docs]

    # AWS DynamoDB example:
    # response = table.query(
    #     Limit=limit,
    #     ScanIndexForward=False
    # )
    # return response['Items']
    """
    # ---- SIMULATION ----
    return list(reversed(alert_log[-limit:]))


def save_settings_to_cloud(settings: dict):
    """
    Persist device settings to Cloud DB.

    # REFERENCE CODE - TO BE UPDATED LATER
    # Firebase Firestore example:
    # db.collection('config').document('device_settings').set(settings)

    # AWS DynamoDB example:
    # settings_table.put_item(Item={'device_id': 'A1', **settings})
    """
    # ---- SIMULATION ----
    device_settings.update(settings)


# ============================================================
# SENSOR SIMULATION BACKGROUND THREAD
# Replace with real hardware polling (MQTT, serial, etc.)
# ============================================================

def sensor_simulation_loop():
    """
    Simulates a sensor polling loop.
    In production: connect to real hardware, MQTT broker,
    or trigger cloud function to push data via webhook.
    """
    global total_reading_count
    prev_temp = current_state["temperature"]

    while True:
        # Simulate temperature drift
        delta = (random.random() - 0.5) * 0.9
        new_temp = round(max(10.0, min(42.0, current_state["temperature"] + delta)), 1)
        now_iso  = datetime.now().isoformat()
        total_reading_count += 1

        # Determine condition
        settings = device_settings
        if new_temp > settings["max_temp_threshold"]:
            condition = "Too Hot"
        elif new_temp < settings["min_temp_threshold"]:
            condition = "Too Chill"
        else:
            condition = "Normal"

        # Build reading payload
        reading = {
            "id":            total_reading_count,
            "node_id":       current_state["node_id"],
            "temperature":   new_temp,
            "condition":     condition,
            "timestamp":     now_iso,
            "unit":          "Celsius",
        }
        push_reading_to_cloud(reading)

        # Update shared state
        current_state["temperature"]  = new_temp
        current_state["condition"]    = condition
        current_state["last_updated"] = now_iso

        # Spike detection alert
        spike = abs(new_temp - prev_temp)
        if spike >= settings["spike_rate_threshold"]:
            push_alert_to_cloud({
                "id":        len(alert_log) + 1,
                "category":  "Uneven Change",
                "message":   f"Spike of {spike:.1f}°C detected",
                "value":     f"{new_temp}°C",
                "severity":  "warning",
                "timestamp": now_iso,
            })

        # High temp alert
        if condition == "Too Hot":
            push_alert_to_cloud({
                "id":        len(alert_log) + 1,
                "category":  "High Temperature",
                "message":   f"Temperature exceeded threshold: {new_temp}°C",
                "value":     f"{new_temp}°C",
                "severity":  "critical",
                "timestamp": now_iso,
            })

        # Too chill alert
        if condition == "Too Chill":
            push_alert_to_cloud({
                "id":        len(alert_log) + 1,
                "category":  "Too Chill",
                "message":   f"Temperature below threshold: {new_temp}°C",
                "value":     f"{new_temp}°C",
                "severity":  "info",
                "timestamp": now_iso,
            })

        prev_temp = new_temp
        time.sleep(device_settings["polling_interval_s"])


# ============================================================
# API ROUTES
# ============================================================

@app.route("/api/health", methods=["GET"])
def health_check():
    """System health endpoint."""
    return jsonify({"status": "ok", "node": current_state["node_id"], "timestamp": datetime.now().isoformat()})


@app.route("/api/reading/current", methods=["GET"])
def get_current_reading():
    """Return the latest sensor reading."""
    reading = fetch_latest_reading_from_cloud()
    if not reading:
        return jsonify({"error": "No readings available yet"}), 503
    return jsonify({
        **reading,
        "total_readings": total_reading_count,
        "bluetooth_active": current_state["bluetooth_active"],
    })


@app.route("/api/readings", methods=["GET"])
def get_readings_history():
    """Return historical readings for chart rendering."""
    hours  = request.args.get("hours", default=12, type=int)
    limit  = request.args.get("limit", default=200, type=int)
    data   = fetch_readings_range_from_cloud(hours=hours)
    return jsonify({
        "count":    len(data),
        "hours":    hours,
        "readings": data[-limit:],
    })


@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    """Return recent alert events."""
    limit = request.args.get("limit", default=50, type=int)
    return jsonify({
        "count":  len(alert_log),
        "alerts": fetch_alerts_from_cloud(limit=limit),
    })


@app.route("/api/alerts", methods=["DELETE"])
def clear_alerts():
    """Clear the alert log."""
    alert_log.clear()
    return jsonify({"status": "cleared"})


@app.route("/api/settings", methods=["GET"])
def get_settings():
    """Return current device settings."""
    return jsonify(device_settings)


@app.route("/api/settings", methods=["POST"])
def update_settings():
    """Update device settings and persist to cloud."""
    payload = request.get_json()
    if not payload:
        return jsonify({"error": "No data provided"}), 400
    save_settings_to_cloud(payload)
    return jsonify({"status": "saved", "settings": device_settings})


@app.route("/api/bluetooth", methods=["GET"])
def get_bluetooth_status():
    """Return current Bluetooth override status."""
    return jsonify({
        "active":     current_state["bluetooth_active"],
        "device":     "TS-Controller-01" if current_state["bluetooth_active"] else None,
        "rssi_dbm":   -48 if current_state["bluetooth_active"] else None,
        "setpoint":   current_state["setpoint"],
        "mode":       current_state["override_mode"],
    })


@app.route("/api/bluetooth/toggle", methods=["POST"])
def toggle_bluetooth():
    """Toggle Bluetooth override on/off."""
    current_state["bluetooth_active"] = not current_state["bluetooth_active"]
    return jsonify({"bluetooth_active": current_state["bluetooth_active"]})


@app.route("/api/bluetooth/setpoint", methods=["POST"])
def set_setpoint():
    """Adjust manual override setpoint temperature."""
    payload = request.get_json()
    value   = payload.get("setpoint")
    if value is None:
        return jsonify({"error": "Missing 'setpoint' field"}), 400
    current_state["setpoint"] = round(max(10.0, min(50.0, float(value))), 1)
    return jsonify({"setpoint": current_state["setpoint"]})


@app.route("/api/bluetooth/mode", methods=["POST"])
def set_override_mode():
    """Set override mode: Heat, Cool, Auto."""
    payload = request.get_json()
    mode    = payload.get("mode", "").capitalize()
    if mode not in ("Heat", "Cool", "Auto"):
        return jsonify({"error": "Invalid mode. Use Heat, Cool, or Auto."}), 400
    current_state["override_mode"] = mode
    return jsonify({"mode": mode})


@app.route("/api/status", methods=["GET"])
def full_status():
    """Comprehensive system status snapshot for dashboard load."""
    reading = fetch_latest_reading_from_cloud()
    return jsonify({
        "current_reading":  reading,
        "total_readings":   total_reading_count,
        "bluetooth":        {
            "active":   current_state["bluetooth_active"],
            "setpoint": current_state["setpoint"],
            "mode":     current_state["override_mode"],
        },
        "recent_alerts":    fetch_alerts_from_cloud(limit=10),
        "node": {
            "id":     current_state["node_id"],
            "status": current_state["node_status"],
        },
        "settings":         device_settings,
        "server_time":      datetime.now().isoformat(),
    })


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    # Seed a few initial simulated readings so the frontend
    # has data immediately on first load.
    base_temp = 26.0
    for i in range(30):
        base_temp = round(max(16, min(34, base_temp + (random.random() - 0.5) * 0.7)), 1)
        ts = (datetime.now() - timedelta(seconds=(30 - i) * 5)).isoformat()
        sensor_readings.append({
            "id":          i + 1,
            "node_id":     "A1",
            "temperature": base_temp,
            "condition":   "Normal",
            "timestamp":   ts,
            "unit":        "Celsius",
        })
    total_reading_count = 30

    # Pre-populate a few sample alerts
    sample_alerts = [
        {"id": 1, "category": "High Temperature", "message": "Peak reading: 36.7°C",         "value": "36.7°C", "severity": "critical", "timestamp": (datetime.now() - timedelta(hours=4, minutes=51)).isoformat()},
        {"id": 2, "category": "Uneven Change",    "message": "Spike +4.2°C in 30s window",   "value": "+4.2°C", "severity": "warning",  "timestamp": (datetime.now() - timedelta(hours=6, minutes=15)).isoformat()},
        {"id": 3, "category": "Too Chill",        "message": "Below minimum: 14.1°C",        "value": "14.1°C", "severity": "info",     "timestamp": (datetime.now() - timedelta(hours=10, minutes=5)).isoformat()},
        {"id": 4, "category": "Hardware Issue",   "message": "Node A1 watchdog restart",     "value": "—",      "severity": "critical", "timestamp": (datetime.now() - timedelta(hours=12, minutes=2)).isoformat()},
    ]
    alert_log.extend(sample_alerts)

    # Start background sensor simulation thread
    sim_thread = threading.Thread(target=sensor_simulation_loop, daemon=True)
    sim_thread.start()

    print("=" * 55)
    print("  ThermoSense Backend  —  Flask API Server")
    print("=" * 55)
    print(f"  Running on: http://127.0.0.1:5000")
    print(f"  Endpoints:  /api/status  /api/reading/current")
    print(f"              /api/readings  /api/alerts")
    print(f"              /api/bluetooth  /api/settings")
    print("=" * 55)

    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
