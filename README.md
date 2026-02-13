# Distributed Vision-Control System (Y3B_GRP2)

## Architecture
- PC Vision Node → MQTT (vision/y3b_grp2/movement) → ESP8266 Servo
- Backend relays MQTT → WebSocket (port 9002) → Browser Dashboard

## Setup
### Option A: Local-only (no VPS)
1) Install Mosquitto on Windows
   - Download from https://mosquitto.org/download/
   - Run `mosquitto.exe -v` in a terminal
2) Start local backend
   - pip install paho-mqtt websockets
   - python backend/backend.py
3) PC Vision Node
   - pip install -r requirements.txt
   - python vision-node/vision_node.py
4) ESP8266
   - Flash esp8266/main.py
   - Connect servo signal to D1 (GPIO5)
5) Dashboard
   - Open dashboard/index.html (connects to ws://127.0.0.1:9002)

### Option B: VPS Deployment (157.173.101.159)
1) VPS Backend
   - Install Mosquitto + Python deps
   - Place files in ~/vision-backend/: mosquitto.conf, ws_relay.py, vision-backend.service
   - Enable and start the backend service
2) PC Vision Node
   - pip install -r requirements.txt
   - Change BROKER_IP in vision-node/vision_node.py to "157.173.101.159"
   - python vision-node/vision_node.py
3) ESP8266
   - Flash esp8266/main.py
   - Connect servo signal to D1 (GPIO5)
4) Dashboard
   - Open dashboard/index.html (connects to ws://157.173.101.159:9002)

## Dependencies
- Python: opencv-python numpy onnxruntime mediapipe==0.10.21 paho-mqtt
- ESP8266: MicroPython + umqtt.simple
- VPS: mosquitto python3-pip paho-mqtt websockets

## Project Structure
```
distributed-vision-control/
├── vision-node/
│   └── vision_node.py
├── backend/
│   └── backend.py
├── esp8266/
│   └── main.py
└── dashboard/
    └── index.html
```

## Usage Notes
- Move your face left/right to see MOVE_LEFT/MOVE_RIGHT in the dashboard.
- ESP8266 drives servo: 60° (left), 90° (center), 120° (right).
- Local test: run Mosquitto, backend, vision node, and open dashboard.
- VPS deployment: switch IPs in vision-node/vision_node.py and dashboard/index.html to 157.173.101.159.

## Roadmap
- Integrate real face recognition (ArcFace ONNX + 5-point alignment).
- Add blink/smile action detection.
- Phase 2: Closed-loop tracking with camera mounted on servo.
