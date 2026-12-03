#!/usr/bin/env python3
# https://gemini.google.com/app/7b4bb8bc938fdf22
import os
import time
import subprocess
import json
import paho.mqtt.client as mqtt

# Load Environment Variables
SYNOLOGY_IP = os.getenv("SYNOLOGY_IP", "127.0.0.1")
NUT_USER = os.getenv("NUT_USER", "monuser")
NUT_PASSWORD = os.getenv("NUT_PASSWORD", "secret")
MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_USER = os.getenv("MQTT_USER", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "home/ups")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 10))
RECONNECT_DELAY = int(os.getenv("RECONNECT_DELAY", 5))

# Configure MQTT Client (supports both paho-mqtt v1.x and v2.x)
if hasattr(mqtt, "CallbackAPIVersion"):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
else:
    client = mqtt.Client()

if MQTT_USER and MQTT_PASSWORD:
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

# Automatically handle exponential backoff if the broker drops mid-run
client.reconnect_delay_set(min_delay=1, max_delay=60)

def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print(f"Connected to MQTT Broker at {MQTT_HOST}:{MQTT_PORT}")
    else:
        print(f"MQTT connection failed with code: {reason_code}")

def on_disconnect(client, userdata, flags, reason_code, properties=None):
    print(f"Disconnected from MQTT Broker (code: {reason_code}). Reconnecting automatically...")

client.on_connect = on_connect
client.on_disconnect = on_disconnect

# Retry initial connection indefinitely until the broker comes online
while True:
    try:
        print(f"Attempting connection to MQTT Broker at {MQTT_HOST}:{MQTT_PORT}...")
        client.connect(MQTT_HOST, MQTT_PORT, 60)
        client.loop_start()
        break
    except Exception as e:
        print(f"Could not connect to MQTT Broker ({e}). Retrying in {RECONNECT_DELAY}s...")
        time.sleep(RECONNECT_DELAY)

print(f"Bridge started. Querying Synology NUT server at {SYNOLOGY_IP}...")

while True:
    try:
        # Avoid shell=True and add a timeout so a hung Synology host won't freeze the script
        cmd = ["upsc", f"ups@{SYNOLOGY_IP}"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            ups_data = {}
            for line in result.stdout.strip().split('\n'):
                if ":" in line:
                    key, val = line.split(":", 1)
                    clean_key = key.strip().replace(".", "_")
                    clean_val = val.strip()
                    ups_data[clean_key] = clean_val
                    
                    if client.is_connected():
                        client.publish(f"{MQTT_TOPIC}/{clean_key}", clean_val)
            
            if client.is_connected():
                client.publish(f"{MQTT_TOPIC}/status_json", json.dumps(ups_data))
                print(f"Sent update: Battery at {ups_data.get('battery_charge', 'Unknown')}% - Status: {ups_data.get('ups_status', 'Unknown')}")
            else:
                print("MQTT Broker offline; skipping publish until reconnected.")
        else:
            print(f"Error querying Synology NUT server: {result.stderr.strip()}")
            
    except subprocess.TimeoutExpired:
        print(f"Timed out waiting for Synology NUT server at {SYNOLOGY_IP}")
    except FileNotFoundError:
        print("Error: 'upsc' command not found in container. Ensure nut-client is installed.")
    except Exception as e:
        print(f"Bridge loop exception occurred: {e}")
        
    time.sleep(POLL_INTERVAL)
