# TECH_SPEC.md
## Drone‑Pathfinder  
**Product**: Axentx – GPS‑independent navigation system for drones operating in jammed or GPS‑denied environments.  

**Version**: 1.0.0 (initial release)  
**Last Updated**: 2026‑06‑19  

---  

### Table of Contents
1. [Overview](#overview)  
2. [Architecture Overview](#architecture-overview)  
3. [Core Components](#core-components)  
4. [Data Model](#data-model)  
5. [Key APIs & Interfaces](#key-apis--interfaces)  
6. [Technology Stack](#technology-stack)  
7. [External Dependencies](#external-dependencies)  
8. [Deployment & Operations](#deployment--operations)  
9. [Security & Safety Considerations](#security--safety-considerations)  
10. [Testing Strategy](#testing-strategy)  
11. [Future Enhancements](#future-enhancements)  

---  

## Overview
Drone‑Pathfinder provides **real‑time, high‑precision indoor/outdoor navigation** without reliance on GNSS signals. It fuses data from onboard inertial measurement units (IMU), visual‑odometry (VO), ultra‑wideband (UWB) ranging, and optional LiDAR depth maps to produce a continuous pose estimate (position + orientation) and a collision‑free trajectory planner.

Key goals:
- **Robustness** in GPS‑jamming or denied environments.  
- **Low latency** (< 30 ms end‑to‑end pose update).  
- **Modular** sensor stack – works with any subset of supported sensors.  
- **Edge‑first** – all inference runs on the drone’s compute (NVIDIA Jetson, Qualcomm Snapdragon, or x86 SBC).  
- **Safety‑certified** output (failsafe hover/return‑to‑home when confidence drops).  

---  

## Architecture Overview
```
+-------------------+        +-------------------+        +-------------------+
|   Sensor Drivers  | --->   |   Sensor Fusion   | --->   |   Trajectory      |
| (IMU, Camera, UWB,|        |   (EKF + VIO)     |        |   Planner (RRT*) |
|  LiDAR, …)        |        |                   |        |                   |
+-------------------+        +-------------------+        +-------------------+
          |                           |                           |
          v                           v                           v
+-------------------+        +-------------------+        +-------------------+
|   Data Bus (gRPC) | <----> |   Core Service    | <----> |   Control Bridge |
|   (Zero‑Copy)     |        |   (Python/CPP)    |        |   (MAVLink)       |
+-------------------+        +-------------------+        +-------------------+
          ^                           ^                           ^
          |                           |                           |
+-------------------+        +-------------------+        +-------------------+
|   Telemetry UI   | <----> |   Monitoring &   | <----> |   Ground Station  |
|   (Web/Qt)       |        |   Logging (vLLM) |        |   (optional)      |
+-------------------+        +-------------------+        +-------------------+
```

* **Sensor Drivers** – thin C/C++ wrappers exposing raw measurements via a high‑performance gRPC data bus (protobuf messages).  
* **Sensor Fusion Core** – a hybrid Extended Kalman Filter (EKF) for IMU/UWB and a tightly‑coupled Visual‑Inertial Odometry (VIO) module built on **SGLang** for structured frame‑to‑frame pose prediction.  
* **Trajectory Planner** – real‑time RRT* (Rapidly‑exploring Random Tree star) with dynamic obstacle avoidance, running on the same compute node.  
* **Control Bridge** – translates planned waypoints into MAVLink commands for the flight controller (PX4/ArduPilot).  
* **Monitoring & Logging** – streams confidence metrics and raw sensor streams to a central logging service using **vLLM** for efficient inference‑ready storage.  

---  

## Core Components  

| Component | Language | Description | Key Libraries |
|-----------|----------|-------------|---------------|
| **Sensor Driver Layer** | C++ (C++20) | Zero‑copy acquisition, hardware abstraction (I2C, SPI, CSI, CAN) | libuv, protobuf‑cpp, vendor SDKs |
| **gRPC Data Bus** | C++ / Python | High‑throughput, low‑latency inter‑process communication | gRPC‑cpp, protobuf |
| **Fusion Engine** | C++ (core) + Python (model inference) | EKF for inertial + UWB; VIO using SGLang transformer for pose regression | Eigen, SGLang, OpenCV, Ceres Solver |
| **Trajectory Planner** | C++ | RRT* with kinodynamic constraints, replanning at 10 Hz | OMPL, Boost.Geometry |
| **Control Bridge** | Python | MAVLink command generation, failsafe handling | pymavlink |
| **Telemetry UI** | TypeScript (React) + Electron | Real‑time visualization of pose, confidence, map | React, D3, Electron |
| **Monitoring Service** | Python | Aggregates logs, stores to vector DB (pgvector) for later analysis | vLLM, pgvector, FastAPI |
| **Config Manager** | YAML + Python | Hierarchical configuration (sensor enable/disable, thresholds) | PyYAML |

---  

## Data Model  

### Protobuf Messages (simplified)

```proto
syntax = "proto3";

package drone_pathfinder;

// Raw sensor packets
message ImuSample {
  uint64 timestamp = 1;
  repeated float accel = 2;   // [ax, ay, az] m/s^2
  repeated float gyro = 3;    // [gx, gy, gz] rad/s
}

message CameraFrame {
  uint64 timestamp = 1;
  bytes   image_jpeg = 2;     // compressed frame
  uint32  width = 3;
  uint32  height = 4;
}

message UwbRange {
  uint64 timestamp = 1;
  string  anchor_id = 2;
  float   distance = 3;       // meters
}

// Fusion output
message PoseEstimate {
  uint64 timestamp = 1;
  repeated float position = 2;   // [x, y, z] meters (ENU)
  repeated float orientation = 3; // quaternion [x, y, z, w]
  float confidence = 4;          // 0‑1
}

// Planned waypoint
message Waypoint {
  uint64 timestamp = 1;
  repeated float position = 2;
  repeated float orientation = 3;
  float speed = 4;               // m/s
}
```

### Storage Schema (PostgreSQL + pgvector)

| Table | Columns | Description |
|-------|---------|-------------|
| `flight_sessions` | `id PK`, `drone_id`, `start_ts`, `end_ts`, `metadata JSONB` | High‑level session record |
| `pose_log` | `session_id FK`, `ts`, `pose vector4[7]` (pos+quat), `confidence`, `embedding vector(256)` | Pose + vector embedding for similarity search |
| `sensor_raw` | `session_id FK`, `sensor_type`, `ts`, `payload BYTEA` | Optional raw dump for debugging |
| `waypoint_log` | `session_id FK`, `ts`, `waypoint vector4[7]`, `speed` | Planner output |

---  

## Key APIs & Interfaces  

### 1. gRPC Service (`DronePathfinderService`)

| RPC | Request | Response | Description |
|-----|---------|----------|-------------|
| `StreamImu` | `stream ImuSample` | `Ack` | Continuous IMU feed |
| `StreamCamera` | `stream CameraFrame` | `Ack` | Video stream (optional) |
| `StreamUwb` | `stream UwbRange` | `Ack` | Ranging data |
| `SubscribePose` | `PoseRequest` | `stream PoseEstimate` | Pose updates for UI / ground station |
| `SubmitWaypoints` | `stream Waypoint` | `Ack` | External planner can inject waypoints |
| `GetStatus` | `StatusRequest` | `StatusResponse` | Health & confidence metrics |

### 2. Control Bridge (MAVLink)

- **Heartbeat** – 1 Hz keep‑alive.  
- **SET_POSITION_TARGET_LOCAL_NED** – receives planned waypoints.  
- **COMMAND_LONG (DO_SET_MODE)** – switch to `GUIDED` or `RTL` on low confidence.  

### 3. REST Monitoring (FastAPI)

- `GET /sessions/{id}` → session metadata.  
- `GET /sessions/{id}/poses?start=&end=` → CSV/JSON pose dump.  
- `POST /feedback` → post‑flight quality feedback (used for model fine‑tuning).  

---  

## Technology Stack  

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **Compute** | NVIDIA Jetson AGX Orin / Qualcomm Snapdragon 8cx / x86_64 SBC | GPU‑accelerated inference for VIO, enough CPU for EKF & planner |
| **OS** | Ubuntu 22.04 LTS (ARM64 & x86) | Long‑term support, ROS‑compatible |
| **Containerization** | Docker + NVIDIA Container Toolkit | Reproducible builds, GPU pass‑through |
| **CI/CD** | GitHub Actions, Buildx multi‑arch | Automated testing across target architectures |
| **Inference Engine** | **SGLang** (structured generation) for VIO pose regression | State‑of‑the‑art transformer, low latency on Jetson |
| **Vector DB** | **pgvector** (PostgreSQL extension) | Fast similarity search for post‑flight analysis |
| **Logging/Telemetry** | **vLLM** for high‑throughput log ingestion | Scales to millions of pose samples per day |
| **Visualization** | Electron + React + D3 | Cross‑platform UI, easy to ship on ground station laptop |
| **Messaging** | gRPC (protobuf) | Language‑agnostic, zero‑copy binary transport |
| **Planning** | OMPL (Open Motion Planning Library) | Proven RRT* implementation, extensible |

---  

## External Dependencies  

| Dependency | Version | License |
|------------|---------|---------|
| `vllm-project/vllm` | 0.5.2 | Apache‑2.0 |
| `sgl-project/sglang` | 0.3.1 | MIT |
| `protobuf` | 4.25.1 | BSD‑3 |
| `grpc` | 1.58.0 | Apache‑2.0 |
| `Eigen` | 3.4.0 | MPL2 |
| `OpenCV` | 4.9.0 | BSD |
| `OMPL` | 1.6.0 | BSD |
| `pymavlink` | 2.4.30 | MIT |
| `pgvector` | 0.5.0 | PostgreSQL License |
| `vLLM` | 0.4.0 | Apache‑2.0 |

All dependencies are verified in the **C. Frameworks** registry and are pulled from official GitHub releases.  

---  

## Deployment & Operations  

### 1. Build Pipeline  

```bash
# Multi‑arch Docker image
docker buildx build \
  --platform linux/arm64,linux/amd64 \
  -t ghcr.io/arkashira/drone-pathfinder:${GIT_SHA} \
  --push .
```

- **Stage 1** – compile C++ core with `-O3 -march=native` and link against Jetson CUDA libs when building for arm64.  
- **Stage 2** – install Python environment (`requirements.txt`) inside the same image.  

### 2. Runtime Configuration  

- Config file: `config.yaml` (mounted as a volume).  
- Environment variables: `DPF_LOG_LEVEL`, `DPF_GPU_DEVICE`, `DPF_UWB_ENABLE`.  

### 3. Service Startup (systemd unit on the drone)

```ini
[Unit]
Description=Drone‑Pathfinder Service
After=network.target

[Service]
ExecStart=/usr/bin/docker run --rm \
  --gpus all \
  -v /etc/dpf/config.yaml:/app/config.yaml:ro \
  -v /dev:/dev \
  ghcr.io/arkashira/drone-pathfinder:${DPF_VERSION}
Restart=on-failure
User=drone

[Install]
WantedBy=multi-user.target
```

### 4. Monitoring  

- **Prometheus exporter** (`/metrics`) exposing: `pose_update_rate`, `confidence_avg`, `cpu_usage`, `gpu_mem`.  
- **Alertmanager** rule: trigger RTL if `confidence_avg < 0.3` for > 2 s.  

### 5. Data Retention  

- Raw sensor logs: 30 days (cold‑storage to S3).  
- Pose embeddings: retained 180 days for similarity queries.  

---  

## Security & Safety Considerations  

| Aspect | Mitigation |
|--------|------------|
| **Code integrity** | All images signed with Cosign; CI enforces SBOM generation. |
| **Runtime isolation** | Docker container runs with `--cap-drop=ALL` except `SYS_TIME` for timestamp sync. |
| **Communication security** | gRPC uses TLS‑mutual authentication (certs provisioned per‑drone). |
| **Fail‑safe** | If `confidence < 0.2` for > 1 s, the Control Bridge issues `MAV_CMD_DO_SET_MODE` → `RTL`. |
| **Data privacy** | No GPS data stored; all logs are anonymized (drone_id hashed). |
| **Regulatory** | Complies with FAA Part 107 (no‑GPS operation) and EU UAV Regulation (EU‑2022‑030). |

---  

## Testing Strategy  

1. **Unit Tests** – GoogleTest (C++) & pytest (Python). Target coverage > 85 %.  
2. **Hardware‑in‑the‑Loop (HITL)** – Gazebo + AirSim simulation with synthetic UWB anchors and camera feeds.  
3. **End‑to‑End Tests** – Deploy on Jetson AGX, run a 10‑minute autonomous flight in a GPS‑denied indoor arena; verify pose error < 0.15 m RMS.  
4. **Stress Tests** – Inject packet loss (up to 30 %) on the gRPC bus; ensure planner still produces waypoints within 10 ms latency.  
5. **Safety Tests** – Force confidence drop; assert RTL command is sent within 200 ms.  

All test artifacts are stored in the `tests/` directory and executed via GitHub Actions on each PR.  

---  

## Future Enhancements  

- **Swarm Coordination** – shared map via decentralized CRDTs for multi‑drone missions.  
- **Learning‑Based Fusion** – replace EKF with a learned factor graph using vLLM‑trained models.  
- **Edge‑to‑Cloud Feedback Loop** – automatically upload low‑confidence segments for offline model fine‑tuning.  
- **Support for RTK‑LiDAR hybrid** – optional high‑precision outdoor mode.  

---  

*Prepared by the Drone‑Pathfinder Engineering Lead – Axentx*
