# Predict IQ Wokwi Sensor Node

This directory is a standalone Wokwi simulation for the Predict IQ telemetry path:

```text
Wokwi sensors -> ESP32-S3 -> Wi-Fi -> FastAPI /api/sensor-data -> PostgreSQL
```

The simulation supports two clearly separated Wokwi-only modes: static component
readings and a deterministic dynamic industrial scenario for demonstrations. It
never contains database credentials, production device keys, or predictions.

## Board and deployment

- Simulation board: `ESP32-S3 DevKitC-1`.
- Physical deployment target: ESP32-S3 with real sensor drivers selected and calibrated for the installed hardware.
- Wokwi values are simulation values only and must remain tagged `source: "WOKWI"`.

## Wiring

| Signal | Wokwi component | ESP32-S3 pin | Notes |
| --- | --- | --- | --- |
| Temperature | DS18B20 DQ | GPIO 4 | 4.7 kOhm pull-up from DQ to 3V3 |
| Vibration I2C SDA | MPU6050 SDA | GPIO 8 | AC-coupled acceleration mapped to mm/s RMS scale (simulation calibration) |
| Vibration I2C SCL | MPU6050 SCL | GPIO 9 | AC-coupled acceleration mapped to mm/s RMS scale (simulation calibration) |
| Wokwi current input | Potentiometer SIG | GPIO 1 ADC | ADC counts mapped to 0–20 A in `readCurrent()` (simulation calibration) |
| RPM pulse input | Pulse generator OUT | GPIO 18 | Rising-edge interrupt, one pulse per revolution |
| Power | All component VCC | 3V3 | Common simulation supply |
| Ground | All component GND | GND | Common ground |

The vibration channel is calibrated for the API contract's **mm/s RMS** unit in `readVibration()`. The MPU6050 acceleration magnitude is AC-coupled first (per-axis gravity estimated with a slow EMA, so static gravity is not counted as vibration), and the AC component is converted to a vibration-velocity scale at a fixed reference frequency: `v[mm/s] = a[m/s^2] / (2*pi*f_ref) * 1000` (`VIBRATION_REFERENCE_HZ`, `GRAVITY_EMA_ALPHA` in `src/config.h`). This is a **simulation calibration, not a physical calibration claim**: a single-point accelerometer sample is not a velocity spectrum, and real vibration-velocity RMS measurement belongs to physical integration (Phase 7). The analog current channel maps the potentiometer's 12-bit ADC counts (0–4095) linearly onto a simulated ACS712-scale range of **0–20 A** in `readCurrent()` (`ADC_MAX_COUNTS`, `CURRENT_FULL_SCALE_A` in `src/config.h`). This is also a **simulation calibration, not a physical calibration claim**: Wokwi has no ACS712 component, and real ACS712 voltage-to-current calibration belongs only in `readCurrent()` during physical integration. The default pot position (2048) reads ≈10.0 A, which the API contract (0–1000 A) accepts.

RPM is calculated as:

```text
RPM = pulses_per_second * 60 / PULSES_PER_REVOLUTION
```

Change `PULSES_PER_REVOLUTION` in `src/config.h` when the simulated or physical pulse source uses a different number of pulses per revolution.

## FastAPI URL and networking

Wokwi cannot use `localhost` to reach a FastAPI process on the development machine.
The verified local transport is the **bundled private gateway in the Wokwi VS
Code extension**, using the special host name in `src/config.h`:

```cpp
#define API_BASE_URL "http://host.wokwi.internal:9000"
```

The firmware appends `/api/devices/heartbeat` and `/api/sensor-data`. The
gateway accepts its bearer token and forwards to Render using its private device
key; the Render key never enters firmware or Wokwi.

## Verified production contract

- Organization: `Legacy Organization`
- Machine: `TEST-001`
- Device: `ESP32_001`
- Provenance: `WOKWI`
- Telemetry interval: 5 seconds
- Heartbeat interval: 30 seconds
- Machine limits used by the production health engine: 75 C, 4.5 mm/s vibration,
  10 A rated current, and 1450 RPM.

## Dynamic Wokwi demonstration mode

`WOKWI_SIMULATION_MODE` in `src/config.h` selects the behavior:

- `WOKWI_SIMULATION_STATIC_COMPONENTS` keeps the DS18B20, MPU6050,
  potentiometer, and pulse-generator acquisition path.
- `WOKWI_SIMULATION_AUTOMATIC_DYNAMIC` is the default repeatable demonstration
  mode. It is implemented only in `src/simulation.cpp`, never in the physical
  ESP32 firmware.

The dynamic mode emits bounded, deterministic, correlated values and changes
state every 30 seconds:

1. Normal operation
2. Increasing load
3. Mechanical imbalance
4. Overload
5. Critical stress
6. Recovery

Current and RPM share a load effect, imbalance raises vibration, and temperature
has gradual thermal inertia. The fixed seed is for repeatable demonstrations,
not physical-failure ground truth or training data.

## Repeatable startup procedure

The observed heartbeat `403` was the local gateway rejecting a token mismatch:
the Wokwi firmware artifact matched `GATEWAY_TOKEN` in `deploy/gateway/.env`,
but the already-running gateway process did not accept that configured token.
The gateway rejects this before forwarding to the backend. Restarting it with
the gateway directory as its working directory and without an inherited
`GATEWAY_TOKEN` makes the `.env` value authoritative. The Supabase/operator-auth
changes did not alter the independent device API-key path. After restart, the
configured token was accepted, an invalid token remained `403`, and the valid
heartbeat reached the backend and returned `200` for `ESP32_001` / `TEST-001`.
This also confirmed the configured upstream device key and backend registration
and machine assignment.

### Automatic UTC synchronization

Previously, firmware waited up to 30 seconds for SNTP and skipped telemetry
indefinitely if the Wokwi network did not return an NTP response. The observed
failure is an SNTP timeout for `pool.ntp.org`; the specific network-level cause
(such as UDP/123 or DNS reachability) was not independently established.

Both firmware targets now wait up to 5 seconds for NTP. Each successful
authenticated heartbeat then uses the response's standard HTTP `Date` header
as the UTC fallback. A shared parser validates the complete RFC 1123 date,
calendar day and weekday before setting the system clock. Existing heartbeats
(30 seconds in Wokwi, 15 seconds on physical ESP32) retry the fallback and
correct a clock that is behind server time without stepping an already-valid
clock backwards. SNTP remains enabled for normal synchronization; no separate
endpoint or credential is needed. Sensor sampling continues while time is
unavailable, but telemetry remains withheld until a valid time is obtained.

1. Stop any previous local gateway in its terminal with `Ctrl+C`. From the
   repository root, start the gateway so it loads its own untracked `.env`:

   ```powershell
   Set-Location .\deploy\gateway
   Remove-Item Env:GATEWAY_TOKEN -ErrorAction SilentlyContinue
   ..\..\.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 9000
   ```

   It must return `200` from `http://127.0.0.1:9000/health`.
2. Open this directory in VS Code and use the installed Wokwi extension. The
   verified workflow uses its bundled private gateway; `wokwi.toml` must not
   contain an external `[net] gateway = "ws://localhost:9011"` override. No
   standalone `wokwigw.exe`, port 9011 listener, or second gateway terminal is
   required. Windows Smart App Control can remain enabled.
3. Rebuild the firmware after source changes. Pass the gateway token from the
   gateway `.env` only through the process environment. Do not put the token in
   `platformio.ini`, source files, Wokwi settings, or Git:

   ```powershell
   $env:GATEWAY_TOKEN = & ..\..\.venv\Scripts\python.exe -c "from dotenv import dotenv_values; print(dotenv_values(r'..\..\deploy\gateway\.env')['GATEWAY_TOKEN'])"
   pio run -e esp32-s3-devkitc-1
   Remove-Item Env:GATEWAY_TOKEN
   ```

4. Confirm `wokwi.toml` points at the current `.pio/build/.../firmware.bin`
   and `.elf` artifacts.
5. In VS Code, open this folder and run **Wokwi: Start Simulator** from the
   Command Palette. Keep the Simulator tab visible. The extension provides the
   private-network path to `host.wokwi.internal:9000`; do not use `wokwi-cli`
   for host forwarding.
6. Confirm serial output shows gateway authentication configured, a successful
   NTP or HTTP time synchronization, `Heartbeat HTTP Status: 200`, and telemetry
   `HTTP Status: 201`. When NTP times out, a successful heartbeat should log
   `[TIME] System clock synchronized successfully` before telemetry is sent.
7. For a bounded demonstration, stop the simulator after three minutes and
   verify WOKWI readings in Legacy Organization / TEST-001 before leaving it
   running continuously.

### Optional standalone gateway

`wokwigw` remains an optional alternative for environments that require an
explicit external Wokwi gateway and permit the official executable to run. That
mode requires restoring the external `[net] gateway = "ws://localhost:9011"`
configuration and a listener on port 9011. It is not required for the verified
VS Code bundled-gateway workflow.

Wokwi Wi-Fi is configured as:

```cpp
#define WIFI_SSID "Wokwi-GUEST"
#define WIFI_PASSWORD ""
```

The shared HTTP-date validator is at `firmware/shared/http_date.h`; it is used
by both this simulation and the real-hardware firmware. For physical ESP32-S3
firmware build instructions and its independent device API-key setup, see
`../esp32/README.md`.

## Build and libraries

The included `platformio.ini` targets the ESP32-S3 DevKitC-1. Required libraries are:

- OneWire by Paul Stoffregen
- DallasTemperature by Miles Burton
- Adafruit MPU6050
- Adafruit Unified Sensor
- ArduinoJson
- ESP32 Arduino framework libraries: WiFi, HTTPClient, Wire, and time/NTP support

Open `diagram.json` in Wokwi with the PlatformIO firmware built from this directory. The serial monitor uses 115200 baud.

## TLS discipline

Certificate validation is on by default. `client.setInsecure()` is compiled **only** when the explicit test build flag `TLS_ALLOW_INSECURE` is set (uncomment `build_flags = -D TLS_ALLOW_INSECURE` in `platformio.ini`), and only for tunnels whose certificates the ESP32 trust store cannot verify. Without the flag the client enforces certificate validation; the Phase 8 deployment must use a host with a verifiable certificate and must never enable the flag.

## Live contract verification record (Phase 0.5)

Recorded 2026-09-11 per the V1 migration plan §8 step 5 (live gate).

- **Tooling:** Wokwi CLI v0.26.1 with `WOKWI_CLI_TOKEN` injected through the environment only (never stored, echoed, or committed); live `trycloudflare.com` tunnel to the V1 backend over HTTPS.
- **Database:** disposable local PostgreSQL with the real Alembic migrations (001–002) applied. The V1 telemetry/heartbeat routers, schemas, and ORM models used in the run are the real V1 modules, mounted unchanged by a temporary uncommitted verification harness (router wiring in `main.py` itself is Phase 1 scope by plan). No repo file was modified for verification wiring.
- **TLS:** the default secure build (certificate verification ON) was attempted first and cannot verify the tunnel certificate: `start_ssl_client: -1`, identical failure signature to the V0 audit's recorded run. The pass below therefore used the test-only `TLS_ALLOW_INSECURE` build flag, enabled via build environment for the test build only; the committed `platformio.ini` default remains secure.
- **Live result:** the flagged test build posted real Wokwi telemetry over the live tunnel: 18 firmware readings (`device_id ESP32_001`, `source: WOKWI`, contract-exact units) persisted with HTTP 201 and `reading_id` returned per accepted POST; a byte-identical replay of a captured firmware payload returned 201; HTTP read-back returned the stored rows (200).
- **Rejection behavior (live):** out-of-bounds temperature/vibration, NaN, Inf, invalid `source`, missing required field, and malformed timestamp each returned 422.
- **Timestamp:** firmware NTP `…Z` instants round-trip to storage unchanged (UTC preserved). The column is `TIMESTAMP WITHOUT TIME ZONE` until migration 003 (Phase 1, plan §4).
- **Serial note:** wokwi-cli v0.26.1 streams only ROM/boot and core error lines for this board — the same signature as V0's recorded `wokwi-debug.txt`. Acceptance is evidenced by the backend payload capture of the exact device bytes plus the HTTP and PostgreSQL results above; no serial log was fabricated.

## Serial output

Each sample prints the actual measured values, timestamp, HTTP status, and response body. A sensor error, missing NTP time, unavailable Wi-Fi, or non-2xx API response is reported and does not claim successful storage.

The expected successful API response includes a PostgreSQL-generated `reading_id`, for example:

```json
{"success":true,"message":"Sensor data stored successfully","reading_id":123}
```

## API payload

The firmware sends this payload shape:

```json
{
  "device_id": "ESP32_001",
  "machine_id": "M001",
  "temperature": "<DS18B20 reading>",
  "vibration": "<AC-coupled acceleration mapped to mm/s RMS scale>",
  "current": "<potentiometer position mapped to 0-20 A>",
  "rpm": "<calculated pulse RPM>",
  "timestamp": "<NTP UTC timestamp>",
  "source": "WOKWI"
}
```

Runtime values come from the Wokwi components and are not hardcoded by the firmware.
