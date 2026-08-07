from flask import Flask, jsonify, request
import threading
import cv2
import mediapipe as mp
import numpy as np
import time

from Core.drowsiness import DrowsinessDetector
from Core.accident_zone import AccidentZoneDetector

app = Flask(__name__)

data = {
    "driver": "NO_FACE",
    "zone": "SAFE",
    "final": "SAFE"
}

gps_data = {
    "lat": None,
    "lon": None
}

running = False

@app.route('/gps', methods=['GET', 'POST'])
def gps():
    global gps_data

    if request.method == 'POST':
        gps_data["lat"] = float(request.json["lat"])
        gps_data["lon"] = float(request.json["lon"])
        return "OK"

    return jsonify(gps_data)

@app.route('/gps_page')
def gps_page():
    return """
    <html>
    <body>
    <h2>GPS Sending...</h2>

    <script>
    function sendGPS(pos) {
        fetch('http://10.54.127.177:5000/gps', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                lat: pos.coords.latitude,
                lon: pos.coords.longitude
            })
        });
    }

    setInterval(() => {
        navigator.geolocation.getCurrentPosition(sendGPS);
    }, 2000);
    </script>

    </body>
    </html>
    """

@app.route('/start')
def start():
    global running
    running = True
    print("▶System STARTED")
    return "OK"


@app.route('/stop')
def stop():
    global running
    running = False
    print("⏹ System STOPPED")
    return "OK"


def detection_loop():
    global data, gps_data, running

    detector = DrowsinessDetector()
    zone_detector = AccidentZoneDetector()

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not opened")
        return

    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)

    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]
    MOUTH = [78, 13, 14, 308]

    base_path = [
        (8.490553, 76.981103),
        (8.491206, 76.980431),
        (8.492035, 76.980210),
        (8.492714, 76.979402),
        (8.492993, 76.979269),
        (8.492604, 76.978840),
        (8.492340, 76.978243),
        (8.492038, 76.977484),
        (8.491997, 76.976852),
        (8.491960,76.976448),
        (8.491895,76.976253),
        (8.492037,76.975993),
        (8.492714,76.975218),
        (8.492752,76.974783),
        (8.492060,76.974783),
        (8.492060,76.973767),
        (8.490888,76.973275),
        (8.491006,76.973077),
        (8.491328,76.972415),
        (8.491396,76.972119),
        (8.490975,76.971668),
        (8.490718,76.971910),
        (8.491276,76.972128),
        (8.491501,76.972030),
        (8.492419,76.971076),
        (8.492419,76.971144),
        (8.493080,76.970723),
        (8.492769,76.969940),
        (8.493123,76.969178),
        (8.493123,76.968701),
        (8.493295,76.968187),
        (8.493154,76.967795),
        (8.493367,76.967405),
        (8.493725,76.966619),
        (8.494196,76.965722),
    ]

    simulation_path = []
    index = 0
    last_move_time = time.time()
    path_initialized = False

    print("Backend ready (waiting for start)")

    while True:

        if not running:
            time.sleep(0.1)
            continue

        ret, frame = cap.read()
        if not ret:
            continue

        if gps_data["lat"] is not None and not path_initialized:

            start_lat = gps_data["lat"]
            start_lon = gps_data["lon"]

            base_start_lat, base_start_lon = base_path[0]

            simulation_path = []

            for lat, lon in base_path:
                new_lat = start_lat + (lat - base_start_lat)
                new_lon = start_lon + (lon - base_start_lon)
                simulation_path.append((new_lat, new_lon))

            path_initialized = True
            print("Using GPS-based simulation")

        if gps_data["lat"] is not None:

            if path_initialized:
                if time.time() - last_move_time > 1:
                    index += 1
                    if index >= len(simulation_path):
                        index = 0
                    last_move_time = time.time()

                current_lat, current_lon = simulation_path[index]
            else:
                current_lat, current_lon = base_path[0]

        else:
            if time.time() - last_move_time > 1:
                index += 1
                if index >= len(base_path):
                    index = 0
                last_move_time = time.time()

            current_lat, current_lon = base_path[index]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        driver_state = "NO_FACE"

        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]

            h, w, _ = frame.shape
            mesh_points = np.array([
                [int(p.x * w), int(p.y * h)]
                for p in face_landmarks.landmark
            ])

            left_eye = mesh_points[LEFT_EYE]
            right_eye = mesh_points[RIGHT_EYE]
            mouth = mesh_points[MOUTH]

            EAR = (detector.calculate_EAR(left_eye) +
                   detector.calculate_EAR(right_eye)) / 2.0

            MAR = detector.calculate_MAR(mouth)

            driver_state = detector.update(EAR, MAR)

        else:
            detector.reset()

        zone_state = zone_detector.check_zone(current_lat, current_lon)

        if driver_state in ["DROWSY", "HIGH_FATIGUE"]:
            final_state = "ALERT"
        elif zone_state == "WARNING_AHEAD":
            final_state = "ZONE_WARNING"
        elif driver_state == "NO_FACE":
            final_state = "NO_FACE"
        else:
            final_state = "SAFE"

        data["driver"] = driver_state
        data["zone"] = zone_state
        data["final"] = final_state

        print("📍", current_lat, current_lon, data)

        cv2.imshow("Driver Monitor", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.03)

    cap.release()
    cv2.destroyAllWindows()


@app.route('/status')
def status():
    return jsonify(data)


if __name__ == "__main__":
    threading.Thread(target=detection_loop, daemon=True).start()
    app.run(host='0.0.0.0', port=5000)
