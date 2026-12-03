#!/bin/sh

echo "Starting NUT Driver..."
/lib/nut/usbhid-ups -u root -a apc-ups -F &
DRIVER_PID=$!

# Give the driver a brief moment to hook into the USB subsystem
sleep 3

echo "Starting NUT Data Daemon (upsd)..."
upsd -u root

echo "Starting NUT Monitor (upsmon)..."
upsmon

echo "Starting MQTT Status Publisher..."
python3 /usr/local/bin/mqtt-publisher.py &
PUBLISHER_PID=$!

# Keep container alive and track the native process
wait $DRIVER_PID
