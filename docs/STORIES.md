# STORIES.md – Drone Pathfinder

## Overview
**Product:** Drone Pathfinder  
**Goal:** Deliver a GPS‑independent navigation system that enables autonomous drones to operate reliably in GPS‑jammed or denied environments.  
**Target Users:** Drone operators, fleet managers, autonomous‑flight developers, safety officers.  
**MVP Scope:** Core indoor/outdoor SLAM, obstacle avoidance, mission planning, telemetry & health monitoring, and a lightweight SDK for integration.

---

## Epics & Backlog

| Epic | Description |
|------|-------------|
| **E1 – Core Localization & Mapping** | Provide robust, real‑time SLAM (Simultaneous Localization and Mapping) without GPS, using visual‑inertial odometry and optional lidar. |
| **E2 – Safe Path Planning & Obstacle Avoidance** | Generate collision‑free trajectories in dynamic environments and execute them safely. |
| **E3 – Mission Management & Telemetry** | Allow operators to define, upload, and monitor missions; stream health & position data. |
| **E4 – SDK & Integration** | Expose a clean C++/Python API and ROS2 nodes for easy embedding in existing drone stacks. |
| **E5 – Reliability & Validation** | Automated testing, fail‑safe behaviours, and compliance reporting for safety‑critical deployments. |

---

### Epic E1 – Core Localization & Mapping

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| **E1‑01** | **As a drone pilot, I want the drone to know its position indoors without GPS, so that I can fly safely in warehouses.** | 1. Visual‑Inertial Odometry (VIO) runs at ≥30 Hz on target hardware (e.g., Nvidia Jetson Nano).<br>2. Position error ≤0.15 m RMSE after 5 min of continuous flight in a 30 m × 30 m test arena.<br>3. System degrades gracefully (fallback to inertial dead‑reckoning) when visual data is lost for ≤2 s. |
| **E1‑02** | **As a system integrator, I need the mapper to build a 3‑D occupancy map in real time, so that the drone can understand its environment.** | 1. Generates a voxel‑grid map (0.2 m resolution) with ≤200 ms latency per update.<br>2. Map persists across flight sessions and can be exported in ROS `.pcd` format.<br>3. Memory usage ≤150 MiB on target platform. |
| **E1‑03** | **As a safety officer, I want the system to detect loss of localization confidence, so that the drone can trigger a safe‑land or hover mode.** | 1. Confidence metric (covariance) is exposed via telemetry.<br>2. If confidence falls below threshold for >1 s, the flight controller receives a “hold‑position” command.<br>3. Event is logged with timestamp and sensor snapshot. |

### Epic E2 – Safe Path Planning & Obstacle Avoidance

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| **E2‑01** | **As a mission planner, I want to upload a waypoint list and have the drone compute a collision‑free path, so that I don’t need to manually avoid obstacles.** | 1. Planner accepts up to 50 waypoints (x, y, z, yaw).<br>2. Uses A* on the occupancy grid and produces a smooth spline trajectory.<br>3. Planning time ≤500 ms for a 30 m × 30 m map. |
| **E2‑02** | **As a pilot, I need dynamic obstacle avoidance, so that the drone can react to moving people or other UAVs.** | 1. Detects moving obstacles via optical flow or lidar point‑cloud segmentation.<br>2. Re‑plans within 200 ms and issues a safe deviation command.<br>3. No collisions in 100 randomized dynamic‑obstacle test runs (minimum clearance 0.5 m). |
| **E2‑03** | **As a regulator, I require a “no‑fly‑zone” definition, so that the drone never enters restricted airspace.** | 1. Supports polygonal exclusion zones loaded at runtime.<br>2. Planner automatically rejects any path intersecting a zone and returns an error message.<br>3. Zones are visualised in the telemetry UI. |

### Epic E3 – Mission Management & Telemetry

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| **E3‑01** | **As a fleet manager, I want to schedule multiple missions and monitor their progress, so that I can oversee large operations.** | 1. Web UI lists missions with status (queued, running, completed, failed).<br>2. Real‑time telemetry (position, velocity, battery) streamed via MQTT at ≥10 Hz.<br>3. Ability to pause/resume or abort a mission from the UI. |
| **E3‑02** | **As a pilot, I need live video overlay of the generated map and current pose, so that I can verify navigation decisions.** | 1. UI shows camera feed with map overlay (pose arrow, planned path).<br>2. Latency ≤250 ms between camera capture and overlay update.<br>3. Toggle overlay on/off without restarting the session. |
| **E3‑03** | **As a maintenance engineer, I want health diagnostics (CPU, temperature, sensor status) sent with telemetry, so that I can predict failures.** | 1. Health packet emitted every second.<br>2. Alerts generated when any metric exceeds safe thresholds (e.g., CPU > 85 %).<br>3. Logs retained for at least 30 days on the onboard storage. |

### Epic E4 – SDK & Integration

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| **E4‑01** | **As a developer, I need a Python wrapper around the core library, so that I can prototype algorithms quickly.** | 1. `pip install drone-pathfinder` works on Linux x86_64 and ARM64.<br>2. Exposes classes: `Navigator`, `Map`, `Planner` with type‑hints.<br>3. Example notebooks run end‑to‑end on a simulated drone. |
| **E4‑02** | **As a ROS2 user, I want native nodes for localization, mapping, and planning, so that I can integrate with existing ROS ecosystems.** | 1. Nodes: `dp_localizer`, `dp_mapper`, `dp_planner` publish standard ROS messages (`nav_msgs/Odometry`, `sensor_msgs/PointCloud2`, `nav_msgs/Path`).<br>2. Parameters configurable via ROS2 launch files.<br>3. Compatibility with ROS 2 Foxy and Humble verified. |
| **E4‑03** | **As a hardware integrator, I need a C++ API that runs on embedded platforms, so that I can ship the software on custom drones.** | 1. Static library (`libdp.a`) compiled for `aarch64-linux-gnu` and `x86_64-linux-gnu`.<br>2. Documentation includes build scripts (CMake) and sample `main.cpp` that starts the navigation loop.<br>3. Binary size ≤8 MiB, runtime memory ≤200 MiB. |

### Epic E5 – Reliability & Validation

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| **E5‑01** | **As QA, I need an automated regression test suite that runs on CI, so that regressions are caught early.** | 1. Unit tests ≥90 % coverage (GoogleTest/Catch2).<br>2. End‑to‑end simulation tests (Gazebo) executed on every pull request.<br>3. CI pipeline fails if localization error >0.2 m on the baseline dataset. |
| **E5‑02** | **As a safety officer, I require a “fail‑safe” mode that lands the drone if core services crash, so that risk is minimized.** | 1. Watchdog monitors `dp_localizer`, `dp_planner`; on crash, publishes `LAND_NOW` to flight controller.<br>2. Verified in fault‑injection tests (SIGSEGV, out‑of‑memory).<br>3. Event logged with stack trace. |
| **E5‑03** | **As a product manager, I want a compliance report generator, so that we can certify the system for commercial use.** | 1. Generates PDF with test results, safety analysis, and version metadata.<br>2. Includes traceability matrix linking each requirement to test cases.<br>3. Exported automatically after each successful CI run. |

---

## Prioritisation for MVP (Sprint 1‑3)

1. **E1‑01**, **E1‑02**, **E2‑01**, **E3‑01**, **E4‑01**, **E5‑01** – foundational localisation, mapping, basic planning, mission UI, Python SDK, and CI tests.  
2. **E1‑03**, **E2‑02**, **E3‑02**, **E4‑02** – safety confidence, dynamic avoidance, video overlay, ROS2 nodes.  
3. **E2‑03**, **E3‑03**, **E4‑03**, **E5‑02**, **E5‑03** – advanced compliance, health diagnostics, embedded C++ API, fail‑safe, reporting.

Stories are ordered to deliver a shippable MVP that demonstrates GPS‑independent navigation in a controlled indoor environment, with a usable SDK and automated quality gates. Subsequent sprints will expand to outdoor robustness, lidar integration, and full regulatory certification.
