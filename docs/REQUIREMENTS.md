# Requirements Document  
**Project:** drone‑pathfinder  
**Owner:** AxentX – Autonomous AI‑Workforce  
**Version:** 1.0 – 2026‑06‑19  

---  

## 1. Overview  

The **drone‑pathfinder** product delivers a **GPS‑independent navigation system** for autonomous drones operating in environments where GNSS signals are jammed, spoofed, or unavailable. The system fuses on‑board sensors (IMU, visual, LiDAR) to provide real‑time localization, map building, and safe path planning. It must run on embedded compute (e.g., ARM‑Cortex‑A72 / Nvidia Jetson family), integrate with AxentX’s existing IPC layer (iceoryx2), and expose a secure telemetry API for ground‑station monitoring and mission control.

---  

## 2. Functional Requirements  

| ID | Requirement | Description |
|----|-------------|-------------|
| **FR‑1** | **Sensor Ingestion** | The system shall acquire raw data from supported sensors (IMU, monocular/stereo camera, LiDAR, barometer) at their native rates and timestamp each sample with nanosecond precision. |
| **FR‑2** | **Sensor Fusion & State Estimation** | Fuse sensor streams using a Visual‑Inertial Odometry (VIO) pipeline (e.g., VINS‑Fusion) to produce a 6‑DOF pose estimate at ≥ 30 Hz with ≤ 0.5 m position error in typical outdoor/indoor environments. |
| **FR‑3** | **SLAM / Map Building** | Incrementally build a sparse 3‑D map (pose‑graph) that can be persisted locally and streamed to the ground station. The map must support loop‑closure detection. |
| **FR‑4** | **Path Planning** | Compute collision‑free trajectories from the current pose to a user‑defined waypoint set using a real‑time planner (e.g., RRT* or A* on a voxel grid). The planner shall respect dynamic obstacle updates. |
| **FR‑5** | **Obstacle Detection & Avoidance** | Detect static and dynamic obstacles within a 30 m radius using LiDAR and/or depth from stereo vision. The system shall re‑plan within 100 ms of a new obstacle detection. |
| **FR‑6** | **Mission Management** | Provide a JSON‑based API for uploading, editing, and aborting missions (waypoints, loiter times, actions). The API must be usable from the ground‑station UI and from onboard scripts. |
| **FR‑7** | **Telemetry & Control Interface** | Stream pose, velocity, map status, and health metrics to a ground‑station over a secure (TLS) UDP/TCP channel at ≤ 10 Hz. Accept remote commands (e.g., “return‑to‑home”, “hover”). |
| **FR‑8** | **Fail‑Safe Behaviour** | If pose confidence drops below a configurable threshold for > 2 s, automatically transition to a safe hover or return‑to‑home mode using the last known safe trajectory. |
| **FR‑9** | **Logging & Diagnostics** | Persist raw sensor data, fused state, planner decisions, and system health logs to an on‑board circular buffer (minimum 2 GB) and optionally upload to the cloud when connectivity is restored. |
| **FR‑10** | **Inter‑Process Communication** | All internal modules (sensor driver, fusion, SLAM, planner, telemetry) shall communicate via **iceoryx2** topics, enabling zero‑copy data exchange and future scalability to multi‑process deployments. |
| **FR‑11** | **Model Inference (optional)** | When a compatible accelerator is present, run a lightweight neural‑network based depth estimator (served by **vLLM**) to augment visual odometry in low‑texture scenes. |
| **FR‑12** | **Configuration Management** | All tunable parameters (e.g., sensor noise models, planner weights) must be loadable from a single YAML file and reload
