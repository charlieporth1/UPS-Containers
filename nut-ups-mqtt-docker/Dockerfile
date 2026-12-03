FROM python:3.11-slim-bookworm

# Install nut-client to get the 'upsc' utility
RUN apt-get update && apt-get install -y nut-client && rm -rf /var/lib/apt/lists/*

# Install python MQTT client
RUN pip install --no-cache-dir paho-mqtt

WORKDIR /app
COPY bridge.py .

CMD ["python", "-u", "bridge.py"]
