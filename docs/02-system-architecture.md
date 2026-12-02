# 02 — System Architecture

## Objective

Define the high-level architecture of the Customer Behavior Analytics Platform, identifying its major components, responsibilities, and dependencies.

The components are the processes and data stores of [DFD-refined.drawio](diagrams/DFD-refined.drawio), using the same numbers and names. If the architecture needs something the DFD doesn't have, the DFD is changed first. The classes are in [UML.drawio](diagrams/UML.drawio).

This is the **first version**. Following YAGNI, it covers what the initial scope in [01-requirements.md](01-requirements.md) needs, and nothing more. Ideas for later are listed in [Later](#later).

**Reused project:** [faistream](https://github.com/faisense/faistream) provides 1.0 Ingest Streams and D1 Frame Buffer. It runs as its own service (`faistream serve`), and CBS subscribes to each camera by name. faistream is developed independently in its own repo, and CBS uses a pinned version of it. CBS builds the rest.

## 1. System Components

**External entities:** IP Cameras, Admin (setup team), Store Employee.

### Processes (DFD Level 1)

| Process | Responsibility | Inputs | Outputs | Depends on |
|---|---|---|---|---|
| **1.0 Ingest Streams** (faistream) | Reads and decodes each camera once, in its own thread. Reconnects after failures and switches to a backup source while a camera is offline. Optional frame-rate cap and resize per camera. | RTSP streams from IP Cameras; camera settings from D2 | Frames + metadata to D1; frame rate, skipped frames, reconnects and stream status to D4 (Prometheus metrics, planned in faistream) | IP Cameras, D2 |
| **2.0 Detect Objects** | Subscribes to each camera by name through faistream. Each cycle, takes the newest frame of every camera that has a new one and runs the detection model on them as one batch. The model is an ONNX file run by an inference engine. | Latest frames from D1; model settings from D2 | Detections to 3.0; inference latency, GPU utilization, and frames skipped by 2.0 to D4 | D1, D2 |
| **3.0 Track Objects** | Links detections across frames and gives each object a track ID, separately for each camera. Resets a camera's tracker when its stream restarts. If tracking is off for a camera, passes the detections through without track IDs. | Detections from 2.0 | Tracked objects to 4.0 | 2.0 |
| **4.0 Run Use Cases** | Runs the use cases configured for each camera. See Level 2 below. | Tracked objects from 3.0; ROIs and rules from D2 | Events and aggregates to D3 | 3.0, D2 |
| **5.0 Manage Configuration** | Cameras are listed in faistream's config file: name, source, backup, and frame-rate cap. ROIs, use cases, and model settings are in CBS config files. Both are checked at startup. | Settings from Admin; snapshot frames from IP Cameras, through faistream | Validated config to D2 | — |
| **6.0 Present Analytics** | Shows analytics views and alerts. | Analytics data from D3 | Analytics views and alerts to Store Employee | D3 |
| **7.0 Monitor Health** | Shows camera and processing health from D4 as Grafana dashboards: stream metrics from faistream and inference metrics from CBS. | Metrics from D4 | Health dashboards to Admin | D4 |

### Processes inside 4.0 Run Use Cases (DFD Level 2)

| Process | Responsibility | Inputs | Outputs |
|---|---|---|---|
| **4.1 Map to Regions** | Places each object's foot position on the camera's regions. | Tracked objects from 3.0; ROI geometry (zones, lines) from D2 | Line crossings and zone occupancy to 4.2; foot positions to 4.3; zone membership and dwell time to 4.4 |
| **4.2 Count People** | Counts entries, exits, and current occupancy. | Line crossings and zone occupancy from 4.1 | Entry/exit events and occupancy counts to D3 |
| **4.3 Build Heatmap** | Accumulates foot positions into density heatmaps. | Foot positions from 4.1 | Heatmap snapshots to D3 |
| **4.4 Detect Intrusions** | Raises an event when an object enters or stays in a restricted region. | Zone membership and dwell time from 4.1; intrusion rules from D2 | Intrusion events to D3 |

### Data stores

| Store | Holds | Written by | Read by |
|---|---|---|---|
| **D1 Frame Buffer** (faistream) | A shared-memory ring for each camera. Subscribers always get the newest frame; older ones are skipped and counted | 1.0 | 2.0 |
| **D2 Configuration** | Cameras: faistream's config file. ROIs, use cases, and model settings: CBS config files. The two are linked by camera name | 5.0 | 1.0, 2.0, 4.0 |
| **D3 Events & Aggregates** | Use-case events and aggregates | 4.0 | 6.0 |
| **D4 Metrics** (Prometheus) | Stream metrics exported by faistream and inference metrics exported by CBS. Prometheus collects both from their `/metrics` endpoints | 1.0, 2.0 | 7.0 |

## 2. Component Relationships

- **Analytics path:** IP Cameras → 1.0 → D1 → 2.0 → 3.0 → 4.0 → D3 → 6.0 → Store Employee.
- **Configuration path:** Admin → 5.0 → D2. faistream reads the camera settings; 2.0 and 4.0 read the CBS config.
- **Monitoring path:** 1.0 and 2.0 → D4 → 7.0 → Admin.
- **Direct communication:** 2.0 → 3.0 → 4.0. Each passes its output straight to the next.
- **Separated by a data store:**
  - D1 separates 1.0 from 2.0. faistream runs as its own service, so a slow or broken camera does not block the others, and CBS can restart without dropping camera connections.
  - D3 and D4 separate the pipeline from 6.0 and 7.0, so the dashboards can stop without stopping the pipeline.
- **Data enters** at 1.0 (video) and 5.0 (config files, snapshots). **It leaves** at 6.0 (analytics) and 7.0 (health).

## 3. Architecture Diagram

The same processes as DFD Level 1, grouped into the three layers from the [README](../README.md). Configuration is used by all layers. Names in brackets are reused projects or tools.

```mermaid
flowchart LR
    cams[/"IP Cameras"/]
    admin(["Admin"])
    staff(["Store Employee"])

    subgraph CM["Camera Management Layer"]
        p1["1.0 Ingest Streams<br/>(faistream)"]
        d1[("D1 Frame Buffer<br/>(faistream)")]
    end

    subgraph VP["Vision Processing Layer"]
        p2["2.0 Detect Objects"]
        p3["3.0 Track Objects"]
        p4["4.0 Run Use Cases"]
    end

    subgraph MA["Monitoring & Analytics Layer"]
        d3[("D3 Events & Aggregates")]
        p6["6.0 Present Analytics"]
        d4[("D4 Metrics<br/>(Prometheus)")]
        p7["7.0 Monitor Health<br/>(Grafana)"]
    end

    subgraph CFG["Configuration"]
        p5["5.0 Manage Configuration"]
        d2[("D2 Configuration")]
    end

    cams -->|RTSP streams| p1 --> d1 --> p2 --> p3 --> p4 --> d3 --> p6 --> staff
    admin -->|settings| p5 --> d2
    cams -->|snapshot frames| p5
    d2 -.-> p1 & p2 & p4
    p1 & p2 -.-> d4 -.-> p7 -.->|health dashboards| admin
```

Solid arrows carry video, results, and settings. Dotted arrows carry configuration reads and metrics.

## 4. Design Considerations

- **Multi-camera processing:** faistream reads each camera in its own thread. 2.0 serves all cameras from one model.
- **GPU resource management:** 2.0 runs one batch per cycle, holding the newest frame of each camera.
- **Processing latency:**
  - D1 delivers only the newest frame, so under load old frames are skipped instead of queued. Skipped frames are counted for each camera.
  - A per-camera frame-rate cap in faistream drops extra frames before they are decoded into pixels.
- **Stream reliability:**
  - faistream reconnects each camera with backoff and can switch to a backup source.
  - CBS subscribers reconnect on their own if faistream restarts.
  - A dead camera shows up in 7.0 and in `faistream ls`, and 2.0 skips it.
- **Component modularity:** a new use case is a new process inside 4.0. It reads from 4.1 and writes to D3, so 1.0–3.0 don't change.
- **System scalability:** 2.0 is the expected limit. `faistream bench` measures the streaming side. [Notebook 06](../notebooks/06_performance_benchmarking.ipynb) measures how many cameras one GPU can handle.

## 5. Design Decisions

| Decision | Reason | Trade-offs |
|---|---|---|
| Reuse faistream for 1.0 and D1, run as its own service | Decoding each camera once, newest-frame delivery, reconnects, and backup sources already exist and are tested | CBS depends on faistream's API. It is not on PyPI, so CBS installs it from git, pinned to a version, and moves the pin when faistream changes |
| 2.0 reads each camera with `recv(timeout=0)`, which returns only a new frame, and always the newest | No frame is processed twice, and a camera without a new frame does not hold up the others | — |
| Use faistream's frame metadata: `seq` (gaps mean skipped frames), `epoch` (changes when the stream restarts), and `timestamp_ns` (capture time) | Drops and end-to-end latency become measurable, and 3.0 knows when to reset a camera's tracker | — |
| Set each camera's frame-rate cap in faistream to what 2.0 can process | Frames arrive at regular intervals, which suits 3.0, and extra frames are never decoded | Must be tuned per camera. Too low hurts tracking |
| A frame and its results stay together from 2.0 through 4.0 | Later processes always see the frame the detections came from | — |
| 2.0 uses one model and batches the newest frame of every camera | Simplest form of centralized scheduling and batching | Every camera runs at the speed of 2.0 |
| Models are exported to ONNX and run by an inference engine, not by a training framework | Models can be swapped without code changes, and the runtime does not depend on PyTorch or Ultralytics | Each model family needs its own pre- and post-processing (resizing, decoding outputs, NMS). Models must be exported with a batch size that fits the cameras. 3.0 needs a tracker that does not come with the training framework |
| 3.0 is optional per camera and separate from 2.0. When off, it passes detections through | Not every use case needs tracks | Entries/exits in 4.2 and dwell time in 4.4 need tracking. 5.0 rejects configs that use them with tracking off |
| Cameras are listed in faistream's config file. CBS config files hold only ROIs, use cases, and model settings, linked by camera name | No camera UI to build, and faistream already checks camera settings | Two config files to keep in step. Cameras and regions are added by editing files, and CBS changes need a restart |
| D4 is Prometheus, and 7.0 is Grafana. faistream and CBS each expose their own metrics, Prometheus collects both, and Grafana shows them. Grafana is part of CBS; in faistream it is optional, for using faistream on its own | Each project reports its own numbers, so CBS doesn't copy stream statistics. The Prometheus client also reports the process's CPU and memory on Linux | faistream needs a metrics endpoint, which is planned there. Prometheus and Grafana are two more services to run |

### Open questions

- What frame rate does 3.0 need per camera? This sets faistream's frame-rate cap. Evidence: [notebook 04](../notebooks/04_object_tracking.ipynb).
- Which inference engine to use first. This depends on the hardware of the first deployment. Evidence: [notebook 03](../notebooks/03_object_detection.ipynb).

## Later

Add these only when the first version works and measurements or a new use case show the need. Each one goes into the DFD first.

- Secondary models that run on 2.0's detections, such as male/female or safety-gear classifiers.
- A UI in 5.0 to add cameras and draw regions on camera snapshots.
- Sector packs (models, use cases and dashboards per sector), toward a general product.
- More than one model or GPU.
- Cross-camera de-duplication for overlapping views.
- Changes to faistream when CBS needs something it doesn't do yet. faistream is updated independently in its own repo, so add the change there and move CBS to the new version, instead of working around it in CBS. faicam depends directly on faistream, so a change to faistream must keep faicam working: run both projects' tests.

## Notes

This document describes the logical architecture, not the implementation details.

Technology selection, database schemas, API contracts, and deployment configurations can be addressed later.

**Gaps to fix in the DFD:**
- CPU and memory: the Prometheus client reports the CBS process's CPU and memory on Linux, but the DFD shows no flow for it.
- 3.0 and 4.0 write no metrics, so their processing time is not measured.
