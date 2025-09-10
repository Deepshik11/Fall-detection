from flask import Flask, jsonify
from flask_cors import CORS
import random, time, threading

app = Flask(__name__)
CORS(app)

patients = [
    {"id": 1, "name": "John Doe", "bed": "A1"},
    {"id": 2, "name": "Mary Smith", "bed": "A2"},
    {"id": 3, "name": "Rahul Kumar", "bed": "B1"}
]

alerts = []

def generate_fake_health_data():
    global alerts
    while True:
        alerts = []  # reset alerts
        for p in patients:
            bp = random.randint(90, 180)  # simulate blood pressure
            hr = random.randint(50, 140) # simulate heart rate

            if bp > 140 or hr > 120:
                alerts.append({
                    "name": p["name"],
                    "bed": p["bed"],
                    "bp": bp,
                    "hr": hr,
                    "problem": "High BP" if bp > 140 else "High Heart Rate"
                })

        time.sleep(5)  # every 5 sec new data

@app.route("/health-status")
def health_status():
    return jsonify(alerts)

threading.Thread(target=generate_fake_health_data, daemon=True).start()

if __name__ == "__main__":
    app.run(port=5001)
