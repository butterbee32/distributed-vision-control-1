import cv2
import json
import time
import paho.mqtt.client as mqtt

TEAM_ID = "y3b_grp2"
BROKER_IP = "127.0.0.1"
MQTT_TOPIC = f"vision/{TEAM_ID}/movement"

client = mqtt.Client()
client.connect(BROKER_IP, 1883, 60)
client.loop_start()

# Simple face detection using Haar
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cap = cv2.VideoCapture(0)

prev_cx = None
MOVE_THRESHOLD = 30

def publish_movement(status, confidence=1.0):
    payload = {
        "status": status,
        "confidence": confidence,
        "timestamp": int(time.time())
    }
    client.publish(MQTT_TOPIC, json.dumps(payload))
    print(f"[Published] {payload}")

print("Vision node running. Press 'q' to quit.")

while True:
    ok, frame = cap.read()
    if not ok:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

    if len(faces) > 0:
        (x, y, w, h) = faces[0]
        cx = x + w // 2
        if prev_cx is not None:
            if cx < prev_cx - MOVE_THRESHOLD:
                publish_movement("MOVE_LEFT", 0.9)
            elif cx > prev_cx + MOVE_THRESHOLD:
                publish_movement("MOVE_RIGHT", 0.9)
            else:
                publish_movement("CENTERED", 0.8)
        prev_cx = cx
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    else:
        publish_movement("NO_FACE", 0.2)
        prev_cx = None

    cv2.imshow("Vision Node", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
client.loop_stop()
