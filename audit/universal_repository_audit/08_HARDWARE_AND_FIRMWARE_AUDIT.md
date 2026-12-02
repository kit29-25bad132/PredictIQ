# Firmware

Wokwi uses DS18B20 GPIO4; MPU6050 I2C GPIO8/9; ADC current GPIO1 mapped 0–4095 to 0–20 A; RPM GPIO18 with 1 pulse/revolution. It samples every 5 seconds, heartbeat 30 seconds. ESP32 physical config has commented pin placeholders and emits NOT_CONFIGURED without sensors. HTTP sends full valid readings only and drops failures; no queue/retry. E1.
