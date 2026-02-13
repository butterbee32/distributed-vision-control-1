import machine
import time
import network
import ujson
from umqtt.simple import MQTTClient

TEAM_ID = "y3b_grp2"
# Replace with your PC's local IP (e.g., 192.168.1.100)
BROKER = "192.168.1.100"
TOPIC = f"vision/{TEAM_ID}/movement"

# Servo setup
servo = machine.PWM(machine.Pin(5), freq=50)
servo.duty(77)  # neutral

def set_angle(deg):
    duty = int(77 + (deg - 90) * 0.55)
    servo.duty(max(0, min(1023, duty)))

def mqtt_callback(topic, msg):
    try:
        data = ujson.loads(msg)
        status = data.get("status")
        print("[MQTT] Received:", status)
        if status == "MOVE_LEFT":
            set_angle(60)
        elif status == "MOVE_RIGHT":
            set_angle(120)
        else:
            set_angle(90)
    except Exception as e:
        print("[Error]", e)

def connect_mqtt():
    client = MQTTClient(client_id=b"esp8266_y3b_grp2", server=BROKER, port=1883)
    client.set_callback(mqtt_callback)
    client.connect()
    client.subscribe(TOPIC)
    print("[MQTT] Connected and subscribed")
    return client

client = connect_mqtt()

while True:
    try:
        client.check_msg()
    except:
        print("[Reconnect]")
        client = connect_mqtt()
    time.sleep(0.1)
