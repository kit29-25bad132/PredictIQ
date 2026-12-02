# Telemetry pipeline

Payload fields: device_id, machine_id, temperature, vibration, current, rpm, timestamp, source. Boundaries are -50..300 C, 0..100 mm/s, 0..1000 A, 0..60000 RPM. Complete degraded readings trigger health/prediction; incomplete firmware samples are not posted. Concurrent dedupe is application query based, not DB-enforced.
