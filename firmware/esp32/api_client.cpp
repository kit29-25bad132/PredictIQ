#include "api_client.h"

#include <WiFi.h>
#include <WiFiClient.h>
#include <WiFiClientSecure.h>
#include <time.h>

namespace {

// Transport selection follows the configured URL scheme so HTTP dev fallback
// works without weakening HTTPS: HTTPS keeps the TLS discipline below
// (certificate verification ON unless the TLS_ALLOW_INSECURE test build flag is
// set); HTTP uses a plain client and no TLS flag applies.
struct HttpTransport {
    WiFiClient plain;
    WiFiClientSecure secure;
    bool tls = false;
};

bool beginRequest(HTTPClient& http, HttpTransport& transport, const String& endpoint) {
    transport.tls = endpoint.startsWith("https://");
    if (transport.tls) {
        // TLS discipline: certificate validation is bypassed ONLY under the
        // explicit test build flag (TLS_ALLOW_INSECURE), for tunnels whose
        // certificates cannot be validated by the ESP32 trust store. See config.h.
        if (TLS_INSECURE_ALLOWED) {
            transport.secure.setInsecure();
        } else {
            transport.secure.setCACert(API_ROOT_CA);
            transport.secure.setHandshakeTimeout(HTTP_TIMEOUT_MS / 1000);
        }
        return http.begin(transport.secure, endpoint);
    }
    return http.begin(transport.plain, endpoint);
}

}  // namespace

static bool getFormattedTimestamp(String& timestamp) {
    time_t now = time(nullptr);
    if (now < 1000000000) {
        return false;
    }

    struct tm utcTime;
    gmtime_r(&now, &utcTime);
    char buffer[25];
    if (strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%SZ", &utcTime) == 0) {
        return false;
    }
    timestamp = buffer;
    return true;
}

bool sendHeartbeat(const TelemetrySnapshot& snapshot) {
    if (!isWiFiConnected()) {
        Serial.println("[API CLIENT] Cannot send heartbeat: Wi-Fi offline.");
        return false;
    }

    String endpoint = String(API_BASE_URL) + "/api/devices/heartbeat";
    HTTPClient http;
    HttpTransport transport;
    if (!beginRequest(http, transport, endpoint)) {
        Serial.println("[API CLIENT] Failed to open connection to API.");
        return false;
    }
    http.setTimeout(HTTP_TIMEOUT_MS);
    http.addHeader("Content-Type", "application/json");
    const char* responseHeaders[] = {"Date"};
    http.collectHeaders(responseHeaders, 1);
#ifdef DEVICE_API_KEY
    // Write-gate: backend rejects unauthenticated writes with 401/403.
    if (strlen(DEVICE_API_KEY) > 0) {
        http.addHeader("X-API-Key", DEVICE_API_KEY);
    }
#endif

    // Build JSON Heartbeat Payload
    StaticJsonDocument<384> doc;
    doc["device_id"]           = DEVICE_ID;
    doc["machine_id"]          = MACHINE_ID;
    doc["device_type"]         = DEVICE_TYPE;
    doc["firmware_version"]    = FIRMWARE_VERSION;
    String timestamp;
    if (getFormattedTimestamp(timestamp)) {
        doc["timestamp"] = timestamp;
    }

    // Transmit actual hardware availability states
    doc["temperature_status"]  = sensorStatusToString(snapshot.temperature.status);
    doc["vibration_status"]    = sensorStatusToString(snapshot.vibration.status);
    doc["current_status"]      = sensorStatusToString(snapshot.current.status);
    doc["rpm_status"]          = sensorStatusToString(snapshot.rpm.status);

    String payload;
    serializeJson(doc, payload);

    Serial.print("[HTTP HEARTBEAT] Sending to: ");
    Serial.println(endpoint);
    Serial.print("[PAYLOAD] ");
    Serial.println(payload);

    int httpCode = http.POST(payload);
    bool success = false;

    if (httpCode > 0) {
        Serial.print("[HTTP RESPONSE] Code: ");
        Serial.println(httpCode);
        if (httpCode >= 200 && httpCode < 300) {
            String response = http.getString();
            Serial.print("[HEARTBEAT SUCCESS] ");
            Serial.println(response);
            success = true;
            const String dateHeader = http.header("Date");
            if (dateHeader.length() == 0) {
                Serial.println("[TIME] Heartbeat response has no Date header.");
            } else if (synchronizeSystemTimeFromHttpDate(dateHeader)) {
                Serial.println("[TIME] System clock synchronized from HTTP Date.");
            } else {
                Serial.println("[TIME] HTTP Date header was invalid; clock unchanged.");
            }
        } else {
            Serial.print("[HEARTBEAT FAILED] Server returned: ");
            Serial.println(http.getString());
        }
    } else {
        Serial.print("[HTTP ERROR] Request failed: ");
        Serial.println(http.errorToString(httpCode).c_str());
    }

    http.end();
    return success;
}

bool sendSensorTelemetry(const TelemetrySnapshot& snapshot) {
    if (!isWiFiConnected()) {
        Serial.println("[API CLIENT] Cannot send telemetry: Wi-Fi offline.");
        return false;
    }

    // Strict Real-Data Rule: If NO physical sensors are producing valid numbers,
    // do NOT post empty numerical records to /api/sensor-data. Send heartbeat instead!
    if (!snapshot.has_any_numeric_reading) {
        Serial.println("[API CLIENT] All physical sensors reported NOT_CONFIGURED. Skipping /api/sensor-data (sending heartbeat status).");
        return sendHeartbeat(snapshot);
    }

    String endpoint = String(API_BASE_URL) + "/api/sensor-data";
    HTTPClient http;
    HttpTransport transport;
    if (!beginRequest(http, transport, endpoint)) {
        Serial.println("[API CLIENT] Failed to open connection to API.");
        return false;
    }
    http.setTimeout(HTTP_TIMEOUT_MS);
    http.addHeader("Content-Type", "application/json");
#ifdef DEVICE_API_KEY
    // Write-gate: backend rejects unauthenticated writes with 401/403.
    if (strlen(DEVICE_API_KEY) > 0) {
        http.addHeader("X-API-Key", DEVICE_API_KEY);
    }
#endif

    // Build JSON Telemetry Payload with ONLY genuine numeric readings
    StaticJsonDocument<384> doc;
    String timestamp;
    if (!getFormattedTimestamp(timestamp)) {
        Serial.println("[API CLIENT] Cannot send telemetry: system time is not synchronized.");
        return false;
    }
    doc["device_id"]   = DEVICE_ID;
    doc["machine_id"]  = MACHINE_ID;
    doc["source"]      = SENSOR_SOURCE;
    doc["timestamp"]   = timestamp;

    if (snapshot.temperature.has_value) {
        doc["temperature"] = round(snapshot.temperature.value * 100.0) / 100.0;
    }
    if (snapshot.vibration.has_value) {
        doc["vibration"]   = round(snapshot.vibration.value * 100.0) / 100.0;
    }
    if (snapshot.current.has_value) {
        doc["current"]     = round(snapshot.current.value * 100.0) / 100.0;
    }
    if (snapshot.rpm.has_value) {
        doc["rpm"]         = round(snapshot.rpm.value * 10.0) / 10.0;
    }

    String payload;
    serializeJson(doc, payload);

    Serial.print("[HTTP TELEMETRY] Sending to: ");
    Serial.println(endpoint);
    Serial.print("[PAYLOAD] ");
    Serial.println(payload);

    int httpCode = http.POST(payload);
    bool success = false;

    if (httpCode > 0) {
        Serial.print("[HTTP RESPONSE] Code: ");
        Serial.println(httpCode);
        if (httpCode >= 200 && httpCode < 300) {
            String response = http.getString();
            Serial.print("[TELEMETRY SUCCESS] Stored in PostgreSQL: ");
            Serial.println(response);
            success = true;
        } else {
            Serial.print("[TELEMETRY FAILED] Server returned: ");
            Serial.println(http.getString());
        }
    } else {
        Serial.print("[HTTP ERROR] Request failed: ");
        Serial.println(http.errorToString(httpCode).c_str());
    }

    http.end();
    return success;
}
