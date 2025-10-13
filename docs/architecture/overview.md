# Architecture Overview

TecherAI follows a layered design that separates edge audio processing from cloud orchestration:

- **Agents layer** – `AgentOrchestrator` coordinates the audio pipeline and event services, turning detections into structured classroom events.
- **Pipelines layer** – `AudioPipeline` chains `NoiseReducer → VoiceActivityDetector → WakeWordDetector → TranscriptionStage`. The default implementation is heuristic, while `integrations.py` enables RNNoise, Silero VAD, Porcupine, and Whisper backends. Each `AudioDetection` now carries timestamps, audio references, and energy metadata for downstream analytics.
- **Services layer** – The FastAPI app exposes `/health`, `/config`, and `/events`. Canonical models live in `src/services/events/models.py`, now covering `start_ms`, `end_ms`, `audio_ref`, `visibility_scope`, and `metadata` for downstream storage and reporting.
- **Common utilities** – Shared configuration/logging helpers (`pydantic-settings`, standard logging) ensure consistent environment handling across services.

Next steps on this foundation:

1. Replace placeholder stages with production RNNoise / Silero / Porcupine / Whisper implementations, and expose streaming/async interfaces for real-time handling.
2. Extend `src/services/api/` with ingestion, RBAC, and status wall endpoints (REST + WebSocket) and accompany them with integration tests.
3. Enrich `docs/architecture/` with sequence diagrams and deployment topologies covering edge devices, self-healing flows, and NATS/S3 interactions.
4. Add `infra/` or `deploy/` assets to capture containerisation and CI/CD workflows for reproducible environments.

See `events-schema.md` for database field mappings and index suggestions.
\nObservability: the ingest service publishes counters and latency histograms via Prometheus (`/metrics`).
