# Aging_test_chamber - Cámara de Envejecimiento Acelerado

Sistema de monitoreo ambiental y actuadores para cámara de envejecimiento acelerado desarrollado para ESP32 utilizando PlatformIO en el Lab CODICE.

## 📡 Sensores Integrados (Bus I2C)

* **Si7021:** Temperatura (°C) y Humedad Relativa (% HR)
* **GY-30 (BH1750):** Iluminancia (Lux)
* **Si1145:** Radiación UV, Luz Visible e Infrarroja (IR)
* **BMP180 / BMP280:** Presión Barométrica (hPa) y Temperatura

## 🔌 Hardware y Periféricos

* **Pantalla LCD 16x2 I2C:** Dirección `0x27` o `0x3F` (SDA=GPIO 21, SCL=GPIO 22).
* **Pulsador (Switch 4 pines):** Conectado a `GPIO 4` (INPUT_PULLUP) para cambiar la página mostrada en el LCD.
* **LED de Alerta:** Conectado a `GPIO 5` (se enciende cuando la iluminancia en Lux supera el umbral configurado).

## 🚀 Uso del Código

1. Abrir el proyecto en VS Code con el plugin de PlatformIO.
2. Compilar y subir al ESP32: `pio run --target upload`
3. Abrir el monitor serial a **115200 baudios**: `pio device monitor -b 115200`
