import os
import time
import subprocess
import json
import paho.mqtt.client as mqtt

# Load configuration options from container environment blocks
MQTT_HOST = os.getenv("MQTT_HOST", "192.168.1.50")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_USER = os.getenv("MQTT_USER", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "home/ups/apc350")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 10))

def get_ups_data():
    try:
        # Query local upsc daemon for status values
        output = subprocess.check_output(["upsc", "apc-ups@localhost"], stderr=subprocess.STDOUT).decode('utf-8')
        data = {}
        for line in output.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()
        return data
    except Exception as e:
        print(f"Error fetching data from upsc: {e}")
        return None

def main():
    client = mqtt.Client()
    
    if MQTT_USER and MQTT_PASSWORD:
        client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
        
    print(f"Connecting to MQTT Broker at {MQTT_HOST}:{MQTT_PORT}...")
    try:
        client.connect(MQTT_HOST, MQTT_PORT, 60)
    except Exception as e:
        print(f"Failed to connect to MQTT Broker: {e}. Exiting...")
        return

    client.loop_start()

    print("MQTT Loop started successfully. Publishing stats...")
    while True:
        ups_data = get_ups_data()
        if ups_data:
            # Publish individual values for lightweight monitoring matrices
            for key, val in ups_data.items():
                sub_topic = f"{MQTT_TOPIC}/{key.replace('.', '_')}"
                client.publish(sub_topic, val, retain=True)
            
            # Also publish a unified JSON payload summary block
            client.publish(f"{MQTT_TOPIC}/status_json", json.dumps(ups_data), retain=True)
            
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
