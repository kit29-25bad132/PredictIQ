# Data flow

`POST /api/sensor-data` validates telemetry, resolves device/machine tenant, persists reading, evaluates health, may persist alerts and a cooldown-limited prototype prediction, then commits. Feedback links prediction/alert/maintenance only within the same organization; eligible feedback can form ML labels. No offline firmware buffer exists.
