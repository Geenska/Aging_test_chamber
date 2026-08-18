# 🧪 Aging Test Chamber - CNCPC

> **Sistema Integrado de Control Ambiental, Envejecimiento Acelerado y Monitoreo Fotolítico/Térmico para Bienes Culturales**

![Framework PlatformIO](https://img.shields.io/badge/PlatformIO-ESP32%20Dev%20Module-orange?style=for-the-badge&logo=platformio&logoColor=white)
![C++ Embedded](https://img.shields.io/badge/Firmware-C%2B%2B%20%2F%20Arduino-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)
![Python Version](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GUI Engine](https://img.shields.io/badge/GUI-CustomTkinter%20%2F%20Matplotlib-00599C?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-GNU%20GPL%20v3.0-blue?style=for-the-badge)
![Institution](https://img.shields.io/badge/INAH-CNCPC%20%2F%20CÓDICE-red?style=for-the-badge)

**Aging Test Chamber** es un sistema mecatrónico y software de adquisición de datos diseñado para la automatización, control ambiental y monitoreo en tiempo real de cámaras de envejecimiento acelerado. 

El sistema combina firmware embebido en microcontrolador ESP32 con un bus de sensores I2C de alta precisión, control de actuadores por relés y una aplicación de escritorio Python desarrollada en **CustomTkinter** que implementa modelos cinéticos de aceleración térmica (Arrhenius $Q_{10}$) y acumulación de dosis fotolítica (Luz Visible y UV).

---

## 📑 Tabla de Contenidos

- [🧪 Aging Test Chamber - CNCPC](#-aging-test-chamber---cncpc)
  - [📑 Tabla de Contenidos](#-tabla-de-contenidos)
  - [📌 Visión General](#-visión-general)
  - [✨ Características Principales](#-características-principales)
    - [📡 Monitoreo Multisensorial (Bus I2C)](#-monitoreo-multisensorial-bus-i2c)
    - [⚡ Control de Actuadores y Relés](#-control-de-actuadores-y-relés)
    - [🔄 Ciclos Autónomos y Máquina de Estados](#-ciclos-autónomos-y-máquina-de-estados)
    - [🖥️ Interfaz de Escritorio Python (CustomTkinter)](#️-interfaz-de-escritorio-python-customtkinter)
    - [📐 Modelo Matemático de Envejecimiento Acelerado](#-modelo-matemático-de-envejecimiento-acelerado)
  - [🏗️ Arquitectura del Proyecto](#️-arquitectura-del-proyecto)
  - [🔌 Esquema de Pines de Hardware (Pinout ESP32)](#-esquema-de-pines-de-hardware-pinout-esp32)
  - [🔄 Protocolo de Comunicación Serial JSON](#-protocolo-de-comunicación-serial-json)
  - [💻 Instalación y Despliegue](#-instalación-y-despliegue)
    - [1. Compilación y Flasheo del Firmware (ESP32)](#1-compilación-y-flasheo-del-firmware-esp32)
    - [2. Ejecución de la Aplicación de Escritorio (Python GUI)](#2-ejecución-de-la-aplicación-de-escritorio-python-gui)
  - [🏛️ Créditos e Institución](#️-créditos-e-institución)
  - [📄 Licencia](#-licencia)

---

## 📌 Visión General

El ensayo de envejecimiento acelerado es fundamental en la conservación restaurativa y la ciencia de materiales para evaluar la durabilidad, estabilidad química y alteración cromática de barnices, adhesivos, consolidantes, pigmentos y soportes orgánicos ante la radiación solar y variaciones termo-higrométricas.

**Aging Test Chamber** resuelve la necesidad de un sistema de prueba reproducible y estandarizado mediante:
1. **Un módulo embebido autónomo (ESP32)** que gestiona sensores I2C, visualización LCD y la conmutación de carga de relés para calefacción, humidificación y radiación UV.
2. **Una suite de monitoreo remoto (Python)** que recibe telemetría JSON vía UART, grafica tendencias termo-higrométricas y de iluminancia en tiempo real, e integra numéricamente la dosis equivalente de envejecimiento térmico y fotolítico.

---

## ✨ Características Principales

### 📡 Monitoreo Multisensorial (Bus I2C)
El firmware del ESP32 integra detección automática y lectura periódica (cada 2 segundos) de los siguientes sensores sobre el bus I2C (`SDA=GPIO 21`, `SCL=GPIO 22`):

- **Si7021:** Medición de Humedad Relativa ($0 - 100\%\text{ HR}$) y Temperatura de precisión ($\pm 0.4^\circ\text{C}$).
- **GY-30 (BH1750):** Medición de Iluminancia en ambiente ($1 - 65535\text{ Lux}$).
- **Si1145:** Medición de Índice UV, Luz Visible e Infrarrojo (IR).
- **BMP180 / BMP280:** Medición de Presión Barométrica ($\text{hPa}$) y Temperatura ambiental secundaria.

### ⚡ Control de Actuadores y Relés
Control en bucle cerrado por consignas (*setpoints*) configurables remotamente:
- **Lámpara UV / Solar:** Encendido automático durante la fase activa de luz o al superar el umbral de iluminancia configurado.
- **Humidificador:** Activación por relé cuando la humedad cae por debajo del valor deseado (`target_hum`).
- **Sistema de Calefacción:** Activación por relé cuando la temperatura ambiente es inferior al objetivo (`target_temp`).

### 🔄 Ciclos Autónomos y Máquina de Estados
- **Ciclo Norma ASTM/ISO DND:** Fase predeterminada de **16 horas de Luz** seguidas de **8 horas de Oscuridad**.
- **Operación Autónomo / Híbrida:** El ESP32 puede continuar la máquina de estados de manera autónoma sin perder el control de actuadores si la computadora se desconecta.
- **Páginas LCD Interactivas:** Pantalla LCD 16x2 I2C con cambio de página por pulsador físico con antirrebote (`GPIO 4`):
  1. *Página 0:* Temp (°C), Humedad (%) y Estado del Ciclo.
  2. *Página 1:* Iluminancia (Lux) e Índice UV.
  3. *Página 2:* Presión Barométrica (hPa).
  4. *Página 3:* Estado de Actuadores (Relés UV, Humidificador, Calefacción).

### 🖥️ Interfaz de Escritorio Python (CustomTkinter)
- **Visualización en Tiempo Real:** Tarjetas dinámicas de sensores y gráficas avanzadas lado a lado mediante **Matplotlib** en modo oscuro.
- **Comunicación Asíncrona:** Hilo worker secundario (`SerialWorker`) para recepción sin congelamiento del hilo de GUI.
- **Panel de Setpoints:** Modificación dinámica de humedad objetivo, temperatura objetivo y umbrales Lux con transmisión directa al ESP32.
- **Registro en Disco (CSV):** Almacenamiento continuo de datos de telemetría e índices calculados en la carpeta `logs/`.

### 📐 Modelo Matemático de Envejecimiento Acelerado
El software evalúa la degradación equivalente mediante la tasa cinético-térmica de **Arrhenius** y la regla de **Reciprocidad de Bunsen-Roscoe**:

1. **Factor de Aceleración Térmica ($Q_{10}$):**
   $$Q_{10} = 2.0^{\frac{T - 25.0}{10.0}} \quad \text{para } T \ge 25.0^\circ\text{C}$$
2. **Horas Equivalentes de Envejecimiento ($t_{\text{eq}}$):**
   $$t_{\text{eq}} = \sum (dt \cdot Q_{10})$$
3. **Porcentaje de Degradación del Ensayo:**
   $$\text{Índice (\%)} = \min\left(100.0, \, \frac{t_{\text{eq}}}{T_{\text{meta}}} \times 100\right)$$

---

## 🏗️ Arquitectura del Proyecto

```text
aging_test_chamber/
├── platformio.ini              # Configuración de compilación PlatformIO (ESP32, librerías I2C, ArduinoJson)
├── README.md                   # Documentación general del proyecto
├── LICENSE                     # Licencia de software libre (MIT)
├── src/
│   └── main.cpp                # Firmware embebido C++ (Máquina de estados, sensores I2C, relés, JSON)
├── include/                    # Archivos de cabecera C++ complementarios
├── python_app/                 # Aplicación de Escritorio en Python (GUI & Modelos)
│   ├── main.py                 # Punto de entrada de la aplicación Python
│   ├── requirements.txt        # Dependencias de Python (customtkinter, matplotlib, pyserial)
│   ├── models/
│   │   ├── serial_worker.py    # Subproceso multi-hilo de comunicación UART Serial JSON
│   │   └── aging_calculator.py # Modelo cinético de Arrhenius, dosis fotolítica y exportación CSV
│   ├── gui/
│   │   ├── app.py              # Controlador principal CustomTkinter y lienzo Matplotlib
│   │   └── components/
│   │       ├── cycle_control.py  # Panel de control de ciclo 16h/8h e indicadores de relé
│   │       ├── sensor_cards.py   # Tarjetas dinámicas de lectura multisensorial
│   │       └── setpoint_panel.py # Formulario de modificación remota de parámetros
│   └── logs/                   # Histórico de sesiones grabadas en formato CSV
└── test/                       # Scripts de prueba unitaria de hardware y librerías
```

### Descripción de Componentes Principales

| Componente | Tipo | Descripción |
| :--- | :--- | :--- |
| `main.cpp` | C++ (ESP32) | Control en tiempo real, adquisición I2C, temporizador de ciclo 16h/8h y despachador JSON. |
| `serial_worker.py` | Python | Manejo de puerto serie en hilo separado, auto-reconexión y serialización de comandos. |
| `aging_calculator.py` | Python | Algoritmo de integración temporal para aceleración térmica y cálculo de dosis fotolítica acumulada. |
| `app.py` | Python (CustomTkinter) | Ventana principal con dos paneles Matplotlib interactivos para $T/H$ e iluminancia en Lux. |

---

## 🔌 Esquema de Pines de Hardware (Pinout ESP32)

| Componente / Periférico | Pin ESP32 | Tipo de Señal | Función / Descripción |
| :--- | :--- | :--- | :--- |
| **Bus I2C SDA** | `GPIO 21` | Digital Bidireccional | Datos I2C (Si7021, GY-30, Si1145, BMP, LCD) |
| **Bus I2C SCL** | `GPIO 22` | Digital Salida | Reloj I2C para bus de sensores |
| **Pulsador Navegación LCD** | `GPIO 4` | Digital Entrada (`PULLUP`)| Cambia entre las 4 páginas del display LCD |
| **Relé Lámpara UV** | `GPIO 5` | Digital Salida | Activa la fuente de radiación ultravioleta / solar |
| **Relé Humidificador** | `GPIO 18` | Digital Salida | Activa el generador de humedad ultrasónico/vapor |
| **Relé Calefactor** | `GPIO 19` | Digital Salida | Activa la resistencia / elemento de calefacción |
| **Pantalla LCD 16x2 I2C** | Dirección `0x27` / `0x3F` | I2C | Monitoreo visual in-situ sin necesidad de PC |

---

## 🔄 Protocolo de Comunicación Serial JSON

La comunicación entre el ESP32 y la aplicación Python se realiza vía UART USB a **115200 baudios** mediante tramas JSON delimitadas por salto de línea (`\n`).

### 1. Trama de Telemetría (ESP32 ➔ Python)
Enviada automáticamente cada 2 segundos:
```json
{
  "cycle_active": true,
  "state": "LUZ (16h)",
  "elapsed_sec": 1420,
  "temp": 39.85,
  "hum": 68.40,
  "lux": 12500.0,
  "uv": 4.15,
  "press": 778.30,
  "relay_uv": 1,
  "relay_hum": 1,
  "relay_heat": 0
}
```

### 2. Tramas de Comando (Python ➔ ESP32)
- **Control de Ciclo:** `{"cmd": "START"}` o `{"cmd": "STOP"}`
- **Actualización de Setpoints:** `{"target_temp": 40.0, "target_hum": 70.0, "lux_thresh": 500.0}`

---

## 💻 Instalación y Despliegue

```mermaid
flowchart TD
    A[⚡ Conectar ESP32 por USB] --> B[🔧 Compilar Firmware en PlatformIO]
    B --> C[📤 Subir Firmware: pio run -t upload]
    A --> D[🐍 Entorno Python 3.9+]
    D --> E[📦 pip install -r python_app/requirements.txt]
    E --> F[🚀 Ejecutar python python_app/main.py]
```

### 1. Compilación y Flasheo del Firmware (ESP32)

1. Abre la carpeta del proyecto en **VS Code** con la extensión **PlatformIO IDE** instalada.
2. Conecta la placa ESP32 por cable USB.
3. Ejecuta los siguientes comandos en la terminal integrada:
   ```bash
   # Compilar el proyecto firmware
   pio run

   # Subir el firmware al ESP32
   pio run --target upload

   # Abrir el monitor serial para verificación
   pio device monitor -b 115200
   ```

### 2. Ejecución de la Aplicación de Escritorio (Python GUI)

1. Navega al directorio de la aplicación de Python:
   ```bash
   cd python_app
   ```
2. Crea y activa un entorno virtual (opcional pero recomendado):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # En Linux/macOS
   # .venv\Scripts\activate   # En Windows
   ```
3. Instala las librerías necesarias:
   ```bash
   pip install -r requirements.txt
   ```
4. Inicia la aplicación gráfica:
   ```bash
   python main.py
   ```
5. En la barra superior de la aplicación, selecciona el puerto COM / `/dev/ttyUSB0` detectado y presiona **Conectar ESP32**.

---

## 🏛️ Créditos e Institución

Proyecto concebido y desarrollado para el **Laboratorio CÓDICE** y la **CNCPC** (*Coordinación Nacional de Conservación del Patrimonio Cultural - Instituto Nacional de Antropología e Historia, INAH*), con el propósito de estandarizar los estudios de estabilidad material y durabilidad en la conservación del patrimonio cultural.

---

## 📄 Licencia

Este proyecto se distribuye bajo los términos de la licencia libre **GNU General Public License v3.0 (GPL-3.0)**. Para más detalles, consulta el archivo [`LICENSE`](LICENSE).
