from flask import Flask, jsonify, request
from flask_cors import CORS, cross_origin
import random, time, threading, datetime

app = Flask(__name__)

# Allow all origins + support OPTIONS automatically
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# In-memory patient DB
patients = []
alerts = []
acknowledged_alerts = []  # stores acknowledged history

# =============================
# Patient Management Endpoints
# =============================

@app.route("/patients", methods=["GET"])
@cross_origin()
def get_patients():
    return jsonify(patients)

@app.route("/patients", methods=["POST", "OPTIONS"])
@cross_origin()
def add_patient():
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()
    data = request.json
    patients.append({
        "name": data["name"],
        "bed": data["bed"],
        "ring_id": data["ring_id"]
    })
    return jsonify({"message": "Patient added"}), 201

@app.route("/patients/<ring_id>", methods=["DELETE", "OPTIONS"])
@cross_origin()
def delete_patient(ring_id):
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()
    global patients
    patients = [p for p in patients if p["ring_id"] != ring_id]
    return jsonify({"message": "Patient deleted"})

# =============================
# Health Alerts Endpoints
# =============================

@app.route("/health-status", methods=["GET"])
@cross_origin()
def health_status():
    return jsonify(alerts)

@app.route("/acknowledge", methods=["POST", "OPTIONS"])
@cross_origin()
def acknowledge_alert():
    """
    Frontend sends: { "name": "Patient Name", "bed": "Bed No.", "ack_by": "Doctor/Nurse name" }
    """
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()

    data = request.get_json()
    name = data.get("name")
    bed = data.get("bed")
    ack_by = data.get("ack_by", "Unknown")

    # Find matching alert
    matching_alert = next((a for a in alerts if a["name"] == name and a["bed"] == bed), None)

    if matching_alert:
        # Move to acknowledged list with timestamp
        acknowledged_alerts.append({
            **matching_alert,
            "ack_by": ack_by,
            "ack_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        # Remove from active alerts
        alerts.remove(matching_alert)
        return jsonify({"status": "acknowledged"}), 200
    else:
        return jsonify({"status": "not found"}), 404

@app.route("/acknowledged-history", methods=["GET"])
@cross_origin()
def get_acknowledged_history():
    """Returns list of previously acknowledged alerts with timestamps"""
    return jsonify(acknowledged_alerts)

# =============================
# Background Health Data Simulation
# =============================

def generate_fake_health_data():
    global alerts
    while True:
        new_alerts = []
        for p in patients:
            bp = random.randint(90, 180)  # simulate blood pressure
            hr = random.randint(50, 140)  # simulate heart rate

            if bp > 140 or hr > 120:  # abnormal condition
                # only add new alert if not already acknowledged
                already_ack = any(a["name"] == p["name"] and a["bed"] == p["bed"] for a in acknowledged_alerts)
                if not already_ack:
                    new_alerts.append({
                        "name": p["name"],
                        "bed": p["bed"],
                        "bp": bp,
                        "hr": hr,
                        "problem": "High BP" if bp > 140 else "High Heart Rate"
                    })
        alerts[:] = new_alerts
        time.sleep(5)

# =============================
# Helpers
# =============================

def _build_cors_preflight_response():
    """Builds a proper preflight (OPTIONS) CORS response."""
    response = jsonify({'status': 'OK'})
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type")
    response.headers.add("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
    return response, 200

# Start background thread
threading.Thread(target=generate_fake_health_data, daemon=True).start()

if __name__ == "__main__":
    # debug=True for development only
    app.run(port=5001, debug=True)
