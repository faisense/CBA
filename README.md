# Customer Behavior Analytics Platform

A modular, multi-camera Computer Vision platform designed to process RTSP video streams, execute configurable AI use cases, and provide real-time analytics and system monitoring.

## Overview

Retail environments rely on physical spaces and customer interactions, but extracting meaningful insights from these environments is challenging.

This project aims to build a reusable Computer Vision platform that connects multiple RTSP cameras with vision models to detect, track, count, and analyze customer behavior.

The platform provides configurable AI use cases, centralized camera management, and a dashboard for monitoring operational insights and system performance.

## Core Capabilities

### 1. Multi-Camera Management
- Connect and manage multiple RTSP camera streams.
- Handle different camera resolutions and frame rates.
- Monitor stream health and connection status.
- Centralized frame scheduling and processing.
- Optimize GPU utilization through batch inference.

### 2. Configurable AI Use Cases

A simple interface to configure and activate different Computer Vision applications.

Initial use cases:

- **People Counting:** Count people entering and exiting defined regions.
- **Object Tracking:** Track detected objects across video frames.
- **Restricted Area Detection:** Detect objects entering predefined restricted regions.
- **Density Heatmaps:** Visualize customer distribution and identify highly occupied areas.

### 3. Analytics & Dashboard

Monitor operational insights through a centralized dashboard:

- Current number of people.
- Entry and exit counts.
- People distribution across predefined regions.
- Most crowded areas.
- Historical analytics and trends.
- Camera and processing status.

### 4. System Monitoring

Monitor the performance and health of the platform:

- FPS per camera.
- Processing latency.
- GPU utilization.
- CPU and memory utilization.
- Dropped frames.
- Stream connection status.

## Architecture

The system is organized into three main layers:

```mermaid
flowchart LR
    cams[/"IP Cameras (RTSP)"/]
    config["Configuration"]

    subgraph CM["Camera Management"]
        ingest["Stream Ingestion<br/>& Frame Buffer"]
    end

    subgraph VP["Vision Processing"]
        detect["Object Detection"] --> track["Object Tracking"] --> usecases["AI Use Cases"]
    end

    subgraph MA["Monitoring & Analytics"]
        events[("Events")] --> dashboard["Analytics Dashboard"]
        metrics[("Metrics")] --> health["Health Monitoring"]
    end

    cams --> ingest --> detect
    usecases --> events
    ingest & detect -.-> metrics
    config -.-> CM & VP
```

Solid arrows carry video and analytics results; dotted arrows carry configuration and performance metrics. See [System Architecture](docs/02-system-architecture.md) for the detailed design.

### Camera Management Layer
Responsible for:
- RTSP ingestion.
- Stream lifecycle management.
- Frame extraction and scheduling.
- Frame buffering and distribution.
- Camera health monitoring.

### Vision Processing Layer
Responsible for:
- Object detection.
- Object tracking.
- Region-based analytics.
- Configurable AI use cases.
- Event generation.

### Monitoring & Analytics Layer
Responsible for:
- Event storage.
- Metrics aggregation.
- Historical analytics.
- Dashboard visualization.
- Infrastructure monitoring.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Video Streaming | [faistream](https://github.com/faisense/faistream): decodes each camera once and shares frames over shared memory |
| Object Detection | Any detector exported to ONNX (YOLO first) |
| Model Inference | Inference engine running ONNX models |
| Object Tracking | ByteTrack / BoT-SORT |
| API | FastAPI |
| Configuration Management | Hydra |
| Database | PostgreSQL |
| Metrics Collection | Prometheus |
| Monitoring & Visualization | Grafana |
| Dashboard | Streamlit |
| Containerization | Docker |
| Orchestration | Docker Compose |
| RTSP Test Server | mediamtx |
| CI | Jenkins, run locally with [jenkins-local](https://github.com/faisense/jenkins-local) |

## Project Deliverables

- Modular and reusable Computer Vision architecture.
- Multi-camera RTSP management system.
- Object detection and tracking pipeline.
- Configurable AI use-case execution.
- Region-based analytics.
- Event storage and retrieval.
- Interactive monitoring dashboard.
- Dockerized deployment.
- Hydra-based configuration management.
- Prometheus and Grafana integration.
- Architecture documentation:
  - UML diagrams.
  - System architecture diagrams.
  - Data flow diagrams.
  - Processing flowcharts.

## Potential Engineering Challenges

1. **Multi-Camera Processing:** Managing multiple RTSP streams with different frame rates, resolutions, and connection conditions.
2. **GPU Resource Optimization:** Scheduling inference workloads and implementing batch processing to maximize GPU utilization.
3. **Real-Time Processing:** Balancing throughput, processing latency, and frame dropping.
4. **Stream Reliability:** Handling disconnections, reconnections, and unstable camera streams.
5. **Extensibility:** Supporting new AI use cases without modifying the underlying camera management infrastructure.
6. **Cross-Camera Tracking:** Handling overlapping camera views and avoiding duplicate counting when applicable.

## Initial Scope

The first implementation will focus on:

1. Multi-camera RTSP ingestion.
2. Centralized frame scheduling.
3. Object detection and tracking.
4. People counting.
5. Restricted area detection.
6. Density heatmaps.
7. Basic dashboard.
8. Performance monitoring.

Additional use cases and advanced GPU optimization techniques will be introduced incrementally.

## Project Philosophy

Build a reusable Computer Vision platform rather than a collection of independent AI scripts.

The primary focus is on system architecture, efficient video processing, resource management, and extensibility.

## Contributing

See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) for how issues are written, started and closed.