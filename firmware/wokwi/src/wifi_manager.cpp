#include "wifi_manager.h"

#include <sys/time.h>
#include <time.h>
#include <WiFi.h>

#include "config.h"
#include "../../shared/http_date.h"

namespace {
unsigned long lastReconnectAttempt = 0;
}

void initWiFi() {
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    Serial.print("[WIFI] Connecting to Wokwi-GUEST");

    const unsigned long started = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - started < 15000UL) {
        delay(250);
        Serial.print('.');
    }

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println(" failed");
        return;
    }

    Serial.println(" connected");
    Serial.print("[WIFI] IP: ");
    Serial.println(WiFi.localIP());

    // Initiate NTP synchronization (SNTP) and wait briefly. Authenticated
    // heartbeats provide an HTTP Date fallback if UDP NTP is unavailable.
    configTime(UTC_OFFSET_SECONDS, DAYLIGHT_OFFSET_SECONDS, NTP_SERVER);

    Serial.print("[NTP] Syncing with ");
    Serial.print(NTP_SERVER);
    Serial.print("...");
    const unsigned long ntpStart = millis();
    while (!isTimeSynchronized() && millis() - ntpStart < NTP_SYNC_TIMEOUT_MS) {
        delay(500);
        Serial.print('.');
    }
    if (isTimeSynchronized()) {
        Serial.println(" OK");
        Serial.print("[NTP] UTC time: ");
        Serial.println(currentUtcTimestamp());
    } else {
        Serial.println(" Synchronization timeout");
        Serial.println("[TIME] Authenticated heartbeat will try HTTP Date fallback.");
    }
}

void maintainWiFi() {
    if (WiFi.status() == WL_CONNECTED) {
        return;
    }

    if (millis() - lastReconnectAttempt >= WIFI_RECONNECT_INTERVAL_MS) {
        lastReconnectAttempt = millis();
        Serial.println("[WIFI] Reconnecting...");
        WiFi.reconnect();
    }
}

bool isWiFiConnected() {
    return WiFi.status() == WL_CONNECTED;
}

bool isTimeSynchronized() {
    return time(nullptr) >= 1000000000;
}

bool synchronizeSystemTimeFromHttpDate(const String& dateHeader) {
    time_t utcEpoch;
    if (!parseHttpDateUtc(dateHeader.c_str(), &utcEpoch)) {
        return false;
    }

    const time_t currentEpoch = time(nullptr);
    if (isTimeSynchronized() && utcEpoch <= currentEpoch) {
        return true;
    }

    struct timeval newTime = {};
    newTime.tv_sec = utcEpoch;
    return settimeofday(&newTime, nullptr) == 0 && isTimeSynchronized();
}

String currentUtcTimestamp() {
    time_t now = time(nullptr);
    struct tm utcTime;
    gmtime_r(&now, &utcTime);
    char buffer[25];
    strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%SZ", &utcTime);
    return String(buffer);
}
