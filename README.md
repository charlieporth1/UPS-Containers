# UPS Monitoring & MQTT Bridges

A collection of Docker Compose stacks, Network UPS Tools (NUT) configurations, and Python MQTT bridge scripts for monitoring UPS units (CyberPower, APC, Synology NAS UPS) and publishing metrics to an MQTT broker (e.g., for Home Assistant).

## Directory Overview

| Directory | Description |
| :--- | :--- |
| [`3DPrinter/`](./3DPrinter) | Docker stack for a **CyberPower 3D Printer UPS** (`nut-upsd` + Python `ups-mqtt-bridge` publishing to `homeassistant/nut/cyberpower/3dprinter`). |
| [`Rack1UPS/`](./Rack1UPS) | Docker stack for the **Main Rack 1 CyberPower UPS** (`nut-upsd`, `ups-mqtt-bridge`, `nutify`, and `nut-web-ui` publishing to `homeassistant/nut/cyberpower-rack1`). |
| [`SynologyUPS/`](./SynologyUPS) | Docker stack using `smartnut` (`ghcr.io/aquette/smartnut`) to expose an APC UPS attached to a Synology NAS directly to MQTT, plus a USB kernel module helper script (`pre-start.sh`). |
| [`SynologyUPS-MQTT-Forward/`](./SynologyUPS-MQTT-Forward) | Lightweight Python MQTT bridge container (`bridge.py`) that polls an existing Synology NUT server via `upsc` and forwards metrics to `homeassistant/nut/apc350`. |
| [`nut-ups-mqtt-docker/`](./nut-ups-mqtt-docker) | All-in-one custom Docker setup combining NUT (`usbhid-ups`, `upsd`, `upsmon`), config files (`config/`), and MQTT publisher scripts (`mqtt-publisher.py`, `bridge.py`), along with an alternative `smartnut` compose file. |

## Project Details

### 1. `3DPrinter/`
Monitors the 3D Printer UPS via USB HID (`usbhid-ups`) and bridges metrics to MQTT.
- **Services**:
  - `nut-upsd` (`instantlinux/nut-upsd:latest`): Exposes NUT on port `3493`.
  - `ups-mqtt-bridge`: Built from local `Dockerfile` + `bridge.py`; polls `upsc` and publishes individual topics + a `status_json` payload.
- **Key Files**: `docker-compose.yaml`, `Dockerfile`, `bridge.py`

### 2. `Rack1UPS/`
Full monitoring stack for the main rack UPS with web dashboards and notifications.
- **Services**:
  - `nut-upsd`: NUT server for `Rack1UPS` on port `3493`.
  - `ups-mqtt-bridge`: Publishes UPS metrics to `homeassistant/nut/cyberpower-rack1`.
  - `nutify` (`dartsteven/nutify`): Web UI & notification service (ports `5050`, `4440`, `3494`).
  - `nut-web-ui` (`ghcr.io/instantlinux/nut-web-ui`): Dedicated web dashboard on port `8080`.
- **Key Files**: `docker-compose.yaml`, `Dockerfile`, `bridge.py`

### 3. `SynologyUPS/`
Runs `smartnut` in privileged mode with USB passthrough to publish APC UPS telemetry directly via `dstate-nut2mqtt`.
- **Key Files**:
  - `docker-compose.yaml`: Configures `smartnut` with custom entrypoint for `apc-ups`.
  - `pre-start.sh`: Loads `usbserial`, `ftdi_sio`, and `cdc-acm` kernel modules on the host.

### 4. `SynologyUPS-MQTT-Forward/`
Forwards metrics from a Synology NAS's built-in NUT server to an MQTT broker without running a separate NUT daemon.
- **Key Files**:
  - `docker-compose.yaml`: Runs `ups-mqtt-bridge` on `network_mode: host`.
  - `bridge.py` (and `bridge.py.v1` backup): Polls `upsc ups@<SYNOLOGY_IP>` and publishes to `homeassistant/nut/apc350`.
  - `Dockerfile`, `restart.sh`

### 5. `nut-ups-mqtt-docker/`
Custom container image and configuration files for running NUT and an MQTT publisher together.
- **Key Files**:
  - `docker-compose.yml`: Builds and runs the custom `nut-ups-mqtt` container (NUT + `mqtt-publisher.py`) with port `3494:3493`.
  - `docker-compose.yaml`: Alternative `smartnut` configuration.
  - `entrypoint.sh`: Starts `usbhid-ups`, `upsd`, `upsmon`, and `mqtt-publisher.py`.
  - `config/`: NUT configuration files (`ups.conf`, `upsd.conf`, `upsd.users`, `upsmon.conf`).
  - `mqtt-publisher.py`, `bridge.py`, `pre-start.sh`, `restart.sh`

## Usage

Navigate into any stack directory, review/update the environment variables in its `docker-compose.yaml` (such as `MQTT_HOST`, `MQTT_USER`, `MQTT_PASSWORD`, `SYNOLOGY_IP`, and `MQTT_TOPIC`), and start the stack:

```bash
cd <directory>
docker compose up -d --build
```

> **Note:** On Synology NAS hosts requiring USB serial/HID kernel modules, run `pre-start.sh` before starting the container.
