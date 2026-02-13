#!/usr/bin/env python3
import asyncio
import json
import time
import websockets
import paho.mqtt.client as mqtt

TEAM_ID = "y3b_grp2"
MQTT_BROKER = "127.0.0.1"
MQTT_PORT = 1883
WS_PORT = 9002
MQTT_TOPIC = f"vision/{TEAM_ID}/movement"

connected_ws = set()

def on_mqtt_connect(client, userdata, flags, rc):
    print(f"[MQTT] Connected with result {rc}")
    client.subscribe(MQTT_TOPIC)

def on_mqtt_message(client, userdata, msg):
    payload = msg.payload.decode()
    print(f"[MQTT] Received: {payload}")
    asyncio.run(broadcast(payload))

async def broadcast(message):
    if connected_ws:
        await asyncio.gather(*(ws.send(message) for ws in connected_ws), return_exceptions=True)

async def handler(websocket, path):
    print(f"[WS] Connected")
    connected_ws.add(websocket)
    try:
        await websocket.wait_closed()
    finally:
        connected_ws.remove(websocket)
        print(f"[WS] Disconnected")

async def main():
    mqtt_client = mqtt.Client()
    mqtt_client.on_connect = on_mqtt_connect
    mqtt_client.on_message = on_mqtt_message
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()

    async with websockets.serve(handler, "0.0.0.0", WS_PORT):
        print(f"[WS] Listening on port {WS_PORT}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
