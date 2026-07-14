# edge-cloud-omniverse

Python adapter API for `edge_cloud`, intended to sit between Omniverse clients and the edge-layer collection server.

## Why Python

If Omniverse is the primary runtime target, Python is the correct baseline:

- Omniverse Kit and Isaac Sim integration are Python-first
- USD/Nucleus automation is usually scripted in Python
- operational glue code for scene hydration, telemetry pull, and connector logic is faster to ship in Python

## What This Service Does

- exposes Omniverse-facing API endpoints
- calls upstream `edge_cloud` read APIs
- protects ingress with an API key
- exposes health and OpenAPI docs
- provides scene sync, telemetry projection, and nucleus publish module boundaries

## Architecture

This repository now follows a domain-oriented modular structure instead of a flat FastAPI layout.

```text
app/
  bootstrap.py
  main.py
  modules/
    health/
      presentation/
    nucleus_publish/
      domain/
      application/
    omniverse/
      domain/
      application/
      infrastructure/
      presentation/
    scene_sync/
      domain/
      application/
    telemetry_projection/
      domain/
      application/
  shared/
    api/
    config/
    domain/
    http/
    logging/
    observability/
```

### Layer Responsibilities

- `modules/omniverse/domain`
  Core Omniverse contracts and canonical response models.
- `modules/omniverse/application`
  Use cases, orchestration, and query window policy.
- `modules/omniverse/infrastructure`
  Upstream `edge_cloud` gateway, HTTP transport concerns, timeout handling, payload unwrapping, and anti-corruption translation.
- `modules/omniverse/presentation`
  FastAPI router, transport DTOs, mappers, request parsing, dependency wiring, and ingress authentication.
- `modules/scene_sync`
  Scene synchronization orchestration boundary.
- `modules/telemetry_projection`
  Projection rules from telemetry/state into USD-facing attributes.
- `modules/nucleus_publish`
  Nucleus publishing boundary for scene artifacts and version promotion.
- `shared`
  Cross-cutting settings, API envelope, exception handling, HTTP client, request-context logging, and access observability reused across modules.

### Why This Shape

- keeps transport code out of the business flow
- allows Omniverse logic to grow into scene sync, USD projection, and Nucleus integration without collapsing into one file
- supports feature-level ownership, which is how large teams usually split maintenance boundaries
- makes it straightforward to add new modules such as `scene_sync`, `telemetry_projection`, or `nucleus_publish`

### `modules` Vs `shared`

- `modules` are business capabilities. They should be ownable by feature teams and evolve on separate delivery cadence.
- `shared` is for cross-cutting platform code that many modules consume but no single module should own as business logic.

Practical rule:

- if the code exists because Omniverse, scene sync, telemetry projection, or Nucleus publish needs it, it belongs in `modules`
- if the code exists because every module needs the same config, logging, HTTP behavior, API envelope, or exception policy, it belongs in `shared`

## Endpoints

- `GET /api/v1/omniverse/scene`
- `GET /api/v1/omniverse/locations/{location_id}/snapshot`
- `GET /api/v1/omniverse/edges/{edge_id}/timeline`
- `GET /api/v1/omniverse/sync/status`
- `GET /api/v1/omniverse/upstream/capabilities`
- `POST /api/v1/scene-sync/jobs`
- `GET /api/v1/scene-sync/jobs/{sync_job_id}`
- `POST /api/v1/scene-sync/jobs/edge-cloud-scene`
- `POST /api/v1/telemetry/project`
- `POST /api/v1/nucleus/publish`
- `GET /api/v1/nucleus/connector/status`
- `GET /healthz`
- `GET /docs`

## Environment Variables

- `SERVER_PORT` default `8090`
- `APP_DB_PATH` default `./runtime/edge_cloud_omniverse.db`
- `EDGE_CLOUD_BASE_URL` default `http://localhost:8080`
- `EDGE_CLOUD_API_KEY` optional upstream API key
- `EDGE_CLOUD_API_KEY_HEADER` default `X-EdgeCloud-Api-Key`
- `EDGE_CLOUD_REQUIRE_API_KEY` default `false`
- `EDGE_CLOUD_CONNECT_TIMEOUT` default `3`
- `EDGE_CLOUD_READ_TIMEOUT` default `10`
- `EDGE_CLOUD_MAX_RETRIES` default `2`
- `EDGE_CLOUD_RETRY_BACKOFF_MS` default `200`
- `EDGE_CLOUD_CIRCUIT_BREAKER_THRESHOLD` default `3`
- `EDGE_CLOUD_CIRCUIT_BREAKER_RESET_SECONDS` default `30`
- `OMNIVERSE_API_KEY` optional inbound API key
- `OMNIVERSE_API_KEY_HEADER` default `X-Omniverse-Api-Key`
- `TELEMETRY_PRIM_PATH_TEMPLATE` default `/World/Edges/Edge_{edge_id}`
- `TELEMETRY_STATE_ATTRIBUTE_NAME` default `machineState`
- `TELEMETRY_QUALITY_ATTRIBUTE_NAME` default `qualityScore`
- `TELEMETRY_QUALITY_FORMAT` default `{quality_score:.3f}`
- `NUCLEUS_BASE_URI` default `omniverse://nucleus`
- `NUCLEUS_PUBLISHER_MODE` default `mock`
- `NUCLEUS_LOCAL_MIRROR_ROOT` default `./runtime/nucleus-mirror`

`NUCLEUS_PUBLISHER_MODE` options:

- `mock`: returns a Nucleus URI without external copy
- `filesystem`: copies the local USDA/USD file into a mirrored local directory
- `omni_client`: uses NVIDIA `omni.client` if installed

Scene sync currently emits a USDA scene artifact and then publishes that artifact through the configured Nucleus connector mode.

If `OMNIVERSE_API_KEY` is blank, inbound API key validation is disabled.

## Local Run

```bash
python -m pip install -e .[dev]
uvicorn app.main:app --reload --port 8090
```

## Tests

```bash
pytest
```
