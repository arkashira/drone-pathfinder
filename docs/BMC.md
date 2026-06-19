# Business Model Canvas – drone‑pathfinder  

| **Key Partners** | **Key Activities** | **Key Resources** |
|------------------|--------------------|-------------------|
| • Drone manufacturers (e.g., DJI, Parrot, Skydio)  <br>• Satellite‑navigation‑jamming detection firms  <br>• Edge‑AI hardware vendors (NVIDIA Jetson, Qualcomm Snapdragon)  <br>• Open‑source robotics communities (ROS, PX4)  <br>• Regulatory bodies (FAA, EASA) | • Core algorithm research (sensor‑fusion, SLAM, visual‑inertial odometry)  <br>• Integration with flight‑control stacks (PX4, ArduPilot)  <br>• Continuous training of the navigation model on AxentX’s massive paired‑data corpus  <br>• Field testing in RF‑jammed zones (urban canyons, military ranges)  <br>• Documentation, SDK release, and developer support | • Proprietary navigation model (trained on 18 M+ paired sensor logs)  <br>• High‑performance inference engine (vLLM)  <br>• Edge‑deployment framework (SGLang)  <br>• Cloud‑hosted model‑update pipeline (AxentX BRAIN)  <br>• Test fleet of drones with multi‑modal sensors (LiDAR, stereo‑camera, IMU, barometer) |

| **Value Proposition** | **Customer Segments** |
|-----------------------|-----------------------|
| • **GPS‑independent navigation** – reliable path planning when GNSS is denied, jammed, or spoofed.  <br>• **Real‑time edge inference** – sub‑50 ms latency on Jetson‑class hardware, no cloud dependency.  <br>• **Plug‑and‑play SDK** – drop‑in library for PX4/ArduPilot with minimal code changes.  <br>• **Safety‑critical compliance** – deterministic behavior, formal verification hooks, and audit logs for regulatory approval.  <br>• **Continuous improvement** – over‑the‑air model updates powered by AxentX’s BRAIN, leveraging 144 M new training pairs weekly. | • **Enterprise drone operators** (inspection, agriculture, logistics) operating in RF‑hostile environments.  <br>• **Defense & security agencies** requiring anti‑jamming capabilities for ISR and tactical UAVs.  <br>• **Research labs & universities** building autonomous aerial platforms.  <br>• **OEMs** integrating navigation stacks into next‑gen consumer drones. |

| **Channels** | **Customer Relationships** |
|--------------|----------------------------|
| • Direct sales force (AxentX BD) targeting OEM contracts.  <br>• Partner‑embedded licensing through drone manufacturers.  <br>• Developer portal with SDK download, API docs, and sample missions.  <br>• Technical webinars & hack‑athons (ROSCon, Dronecode).  <br>• Marketplace listings on PX4 and ROS package registries. | • **Dedicated technical account managers** for OEMs and defense contracts.  <br>• **Developer support tier** (Slack/Discord, ticketing, SLA).  <br>• **Annual maintenance & update subscription** guaranteeing OTA model refreshes.  <br>• **Community‑driven forum** for open‑source contributors (bug reports, feature requests).  <br>• **Compliance assistance** (documentation packages for FAA/EASA certification). |

| **Revenue Streams** | **Cost Structure** |
|---------------------|--------------------|
| • **License‑per‑drone** – one‑time fee (USD 150) for SDK integration.  <br>• **Subscription‑based OTA updates** – USD 30 / drone / year (includes model improvements, security patches).  <br>• **Enterprise OEM contracts** – volume‑discounted bulk licensing (e.g., 10 k drones → USD 1 M).  <br>• **Professional services** – custom integration, certification support, on‑site training (hourly rate).  <br>• **Data‑exchange partnership** – revenue share for anonymized sensor data contributed back to AxentX’s training pool. | • **R&D** – salaries for algorithm scientists, data engineers, and embedded developers.  <br>• **Compute** – cloud GPU cycles for model training (leveraging existing AxentX infrastructure).  <br>• **Edge hardware procurement** for test fleet and validation labs.  <br>• **Compliance & certification** costs (testing labs, documentation).  <br>• **Partner program incentives** (revenue share, joint‑marketing).  <br>• **Operational overhead** – hosting the BRAIN vector store, CI/CD pipelines, and support platforms. |

---  

*Prepared by the Senior Product/Engineering Lead, AxentX – drone‑pathfinder (2026‑06‑19)*
