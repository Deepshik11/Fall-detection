import cv2
import mediapipe as mp
from flask import Flask, jsonify
from flask_cors import CORS
import threading
import time

# Flask setup
app = Flask(__name__)
CORS(app)  # ✅ enable CORS
fall_detected = False
fall_confirmed = False
fall_start_time = None
last_fall_time = None

@app.route("/fall-status")
def status():
    global fall_detected, fall_confirmed, last_fall_time
    return jsonify({
        "fall": fall_detected,
        "emergency": fall_confirmed,
        "timestamp": last_fall_time if last_fall_time else None,
        "patient_id": "P001"  # Replace with dynamic if needed
    })

def run_flask():
    app.run(host="0.0.0.0", port=5000)

# Start Flask in background
threading.Thread(target=run_flask, daemon=True).start()

# Mediapipe setup
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]

        shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        hip_y = (left_hip.y + right_hip.y) / 2
        shoulder_x = (left_shoulder.x + right_shoulder.x) / 2
        hip_x = (right_hip.x + left_hip.x) / 2

        vertical_diff = abs(shoulder_y - hip_y)
        horizontal_diff = abs(shoulder_x - hip_x)

        if horizontal_diff > vertical_diff:  # posture horizontal
            if not fall_detected:
                fall_start_time = time.time()
            fall_detected = True

            if fall_start_time and time.time() - fall_start_time >= 2:
                fall_confirmed = True
                last_fall_time = time.strftime("%Y-%m-%d %H:%M:%S")
                cv2.putText(frame, "🚨 EMERGENCY CALL!", (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
            else:
                cv2.putText(frame, "FALL DETECTED", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        else:
            fall_detected = False
            fall_confirmed = False
            fall_start_time = None
            cv2.putText(frame, "Normal", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        mp.solutions.drawing_utils.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    cv2.imshow("Fall Detection", frame)

    if cv2.waitKey(2) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
