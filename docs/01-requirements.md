# 01 — Requirements

### 1. Purpose: What problem is this platform solving?

Retail environments rely on physical spaces and customer interactions, but extracting meaningful insights from these environments is challenging.

The platform is a reusable Computer Vision system, not a collection of independent AI scripts. It connects multiple RTSP cameras to vision models to detect, track, count, and analyze customer behavior.

### 2. Operator: Who operates the system, and what responsibilities do they have?

- **Admin (company operator / setup team)** is responsible for:
  - Managing cameras: adding RTSP streams and monitoring their status.
  - Configuring models and activating AI use cases.
  - Defining the regions each use case works on: zones, counting lines, and restricted areas.
- **Dashboard users (store staff)** monitor live counts, crowded areas, alerts, and historical trends.

### 3. Capabilities: What must the system do?

- **Multi-camera management**
  - Connect and manage multiple RTSP streams with different resolutions and frame rates.
  - Monitor stream health and connection status.
  - Schedule frames centrally and batch inference to use the GPU efficiently.
- **Configurable AI use cases**, activated through a simple configuration interface:
  - People counting: people entering and exiting defined regions.
  - Object tracking: detected objects tracked across frames.
  - Restricted area detection: objects entering predefined restricted regions.
  - Density heatmaps: customer distribution and highly occupied areas.
- **Analytics and dashboard**
  - Current number of people, and entry/exit counts.
  - People distribution across regions, and the most crowded areas.
  - Historical analytics and trends.
  - Camera and processing status.
- **System monitoring**
  - FPS per camera, processing latency, and dropped frames.
  - GPU, CPU, and memory utilization.
  - Stream connection status.

### 4. Constraints: What limits the design?

- **Multiple cameras** with different frame rates, resolutions, and connection conditions.
- **Limited GPU resources:** inference must be scheduled and batched.
- **Real-time processing:** balance throughput, latency, and frame dropping.
- **Unreliable streams:** handle disconnections and reconnections.
- **Extensibility:** adding a use case must not require changes to camera management.
- **Overlapping camera views:** avoid counting the same person twice, where applicable.

### 5. Scope: What does the first implementation cover?

1. Multi-camera RTSP ingestion.
2. Centralized frame scheduling.
3. Object detection and tracking.
4. People counting.
5. Restricted area detection.
6. Density heatmaps.
7. Basic dashboard.
8. Performance monitoring.

Stream ingestion and camera settings reuse [faistream](https://github.com/faisense/faistream).

**Deferred to later increments:**

- Additional use cases, such as male/female counting, empty shelf detection, inventory counting, queue waiting times, and employee workload balance.
- Advanced GPU optimization techniques.
