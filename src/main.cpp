#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <BH1750.h>
#include <Adafruit_BMP085.h>
#include <Adafruit_BMP280.h>
#include <Adafruit_Si7021.h>
#include <Adafruit_SI1145.h>
#include <ArduinoJson.h> // Requiere librería ArduinoJson v6/v7

// -------------------------------------------------------------
// Definición de Pines para Actuadores y Controles
// -------------------------------------------------------------
const int BUTTON_PIN      = 4;   // Cambiar página en LCD (INPUT_PULLUP)
const int RELAY_UV_PIN    = 5;   // Lámpara UV / LED de radiación (GPIO 5)
const int RELAY_HUM_PIN   = 18;  // Control de Humidificador (GPIO 18)
const int RELAY_HEAT_PIN  = 19;  // Control de Calefacción/Calor (GPIO 19)

// -------------------------------------------------------------
// Parámetros y Setpoints Controlables (Modificables desde Python)
// -------------------------------------------------------------
float luxThreshold       = 500.0;  // Umbral de Lux para alerta/lámpara
float targetHumidity     = 70.0;   // Setpoint de Humedad Deseada (%)
float targetTemperature  = 40.0;   // Setpoint de Temperatura Deseada (°C)
bool  cycleRunning       = false;  // Estado del ciclo automático

// Tiempos predeterminados del ciclo (en milisegundos)
unsigned long lightPhaseDuration = 16 * 3600 * 1000UL; // 16 Horas de Luz
unsigned long darkPhaseDuration  = 8 * 3600 * 1000UL;  // 8 Horas de Oscuridad

// Variables de estado del ciclo
enum CycleState { STATE_OFF, STATE_LIGHT, STATE_DARK };
CycleState currentCycleState = STATE_OFF;
unsigned long cycleStartTime = 0;
unsigned long stateStartTime = 0;

// -------------------------------------------------------------
// Instancias de LCD y Sensores I2C
// -------------------------------------------------------------
LiquidCrystal_I2C lcd(0x27, 16, 2);
BH1750 lightMeter;
Adafruit_BMP085 bmp180;
Adafruit_BMP280 bmp280;
Adafruit_Si7021 si7021 = Adafruit_Si7021();
Adafruit_SI1145 uvSensor = Adafruit_SI1145();

bool hasGY30 = false, hasBMP180 = false, hasBMP280 = false, hasSi7021 = false, hasSi1145 = false;

// Lecturas de sensores
float lux = 0.0, tempSi7021 = 0.0, humidity = 0.0, pressure = 0.0, tempBMP = 0.0, uvIndex = 0.0;
uint16_t visLight = 0, irLight = 0;

// Navegación LCD y Tiempos
int lcdPage = 0;
int lastButtonState = HIGH, currentButtonState = HIGH;
unsigned long lastDebounceTime = 0, lastReadTime = 0;
const unsigned long DEBOUNCE_DELAY = 50;
const unsigned long READ_INTERVAL = 2000; // Leer sensores cada 2 segundos

// Declaración de funciones
void readSensors();
void updateDisplay();
void processSerialCommands();
void updateCycleStateMachine();
void controlActuators();

void setup() {
  Serial.begin(115200);

  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(RELAY_UV_PIN, OUTPUT);
  pinMode(RELAY_HUM_PIN, OUTPUT);
  pinMode(RELAY_HEAT_PIN, OUTPUT);

  digitalWrite(RELAY_UV_PIN, LOW);
  digitalWrite(RELAY_HUM_PIN, LOW);
  digitalWrite(RELAY_HEAT_PIN, LOW);

  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Lab CODICE");
  lcd.setCursor(0, 1);
  lcd.print("Modo Hibrido Python");

  if (lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE)) hasGY30 = true;
  if (bmp180.begin()) hasBMP180 = true;
  else if (bmp280.begin(0x76) || bmp280.begin(0x77)) hasBMP280 = true;
  if (si7021.begin()) hasSi7021 = true;
  if (uvSensor.begin()) hasSi1145 = true;

  delay(1500);
}

void loop() {
  unsigned long currentMillis = millis();

  // 1. Escuchar comandos JSON enviados por Python desde el puerto Serial
  processSerialCommands();

  // 2. Ejecutar máquina de estados para ciclo autónomo de 16h / 8h
  updateCycleStateMachine();

  // 3. Ejecutar control de actuadores (Relés)
  controlActuators();

  // 4. Lectura periódica y transmisión de telemetría en JSON
  if (currentMillis - lastReadTime >= READ_INTERVAL) {
    lastReadTime = currentMillis;
    readSensors();
    updateDisplay();
  }

  // 5. Lectura de botón de LCD con antirrebote
  int reading = digitalRead(BUTTON_PIN);
  if (reading != lastButtonState) lastDebounceTime = currentMillis;
  if ((currentMillis - lastDebounceTime) > DEBOUNCE_DELAY) {
    if (reading != currentButtonState) {
      currentButtonState = reading;
      if (currentButtonState == LOW) {
        lcdPage = (lcdPage + 1) % 4;
        updateDisplay();
      }
    }
  }
  lastButtonState = reading;
}

void processSerialCommands() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');
    StaticJsonDocument<200> doc;
    DeserializationError error = deserializeJson(doc, input);

    if (!error) {
      if (doc.containsKey("cmd")) {
        String cmd = doc["cmd"].as<String>();
        if (cmd == "START") {
          cycleRunning = true;
          currentCycleState = STATE_LIGHT;
          cycleStartTime = millis();
          stateStartTime = millis();
        } else if (cmd == "STOP") {
          cycleRunning = false;
          currentCycleState = STATE_OFF;
        }
      }
      if (doc.containsKey("lux_thresh")) luxThreshold = doc["lux_thresh"];
      if (doc.containsKey("target_hum")) targetHumidity = doc["target_hum"];
      if (doc.containsKey("target_temp")) targetTemperature = doc["target_temp"];
    }
  }
}

void updateCycleStateMachine() {
  if (!cycleRunning) {
    currentCycleState = STATE_OFF;
    return;
  }

  unsigned long elapsedInState = millis() - stateStartTime;

  if (currentCycleState == STATE_LIGHT && elapsedInState >= lightPhaseDuration) {
    currentCycleState = STATE_DARK;
    stateStartTime = millis();
  } else if (currentCycleState == STATE_DARK && elapsedInState >= darkPhaseDuration) {
    currentCycleState = STATE_LIGHT;
    stateStartTime = millis();
  }
}

void controlActuators() {
  // Lámpara UV encendida solo en fase de LUZ del ciclo o si supera el umbral
  if (currentCycleState == STATE_LIGHT || (lux >= luxThreshold && luxThreshold > 0)) {
    digitalWrite(RELAY_UV_PIN, HIGH);
  } else {
    digitalWrite(RELAY_UV_PIN, LOW);
  }

  // Humidificador: Si humedad está por debajo del setpoint
  if (hasSi7021 && humidity < targetHumidity && cycleRunning) {
    digitalWrite(RELAY_HUM_PIN, HIGH);
  } else {
    digitalWrite(RELAY_HUM_PIN, LOW);
  }

  // Calefacción: Si temperatura está por debajo del setpoint
  if (hasSi7021 && tempSi7021 < targetTemperature && cycleRunning) {
    digitalWrite(RELAY_HEAT_PIN, HIGH);
  } else {
    digitalWrite(RELAY_HEAT_PIN, LOW);
  }
}

void readSensors() {
  if (hasGY30) lux = lightMeter.readLightLevel();

  if (hasSi7021) {
    tempSi7021 = si7021.readTemperature();
    humidity = si7021.readHumidity();
  }

  if (hasBMP180) {
    pressure = bmp180.readPressure() / 100.0F;
    tempBMP = bmp180.readTemperature();
  } else if (hasBMP280) {
    pressure = bmp280.readPressure() / 100.0F;
    tempBMP = bmp280.readTemperature();
  }

  if (hasSi1145) {
    uvIndex = uvSensor.readUV() / 100.0;
    visLight = uvSensor.readVisible();
    irLight = uvSensor.readIR();
  }

  // --- 1. LECTURA FORMATEADA PARA TERMINAL HUMANA ---
  Serial.println("\n\n=================================================");
  Serial.println("----------------- [Lab CODICE] -----------------");
  Serial.println("---------- [Camara de envejecimiento] ----------");
  Serial.println("----------------- [ LECTURAS ] -----------------");
  if (hasSi7021) {
    Serial.printf("Si7021 -> Temp: %.2f *C | Humedad: %.2f %%\n", tempSi7021, humidity);
  }
  if (hasGY30) {
    Serial.printf("GY-30  -> Iluminancia: %.2f Lux\n", lux);
  }
  if (hasSi1145) {
    Serial.printf("Si1145 -> Indice UV: %.2f | Vis: %u | IR: %u\n", uvIndex, visLight, irLight);
  }
  if (hasBMP180 || hasBMP280) {
    Serial.printf("BMP    -> Presion: %.2f hPa | Temp: %.2f *C\n", pressure, tempBMP);
  }
  Serial.println("=================================================\n");

  // --- 2. TRAMA JSON PARA LA APLICACIÓN DE PYTHON ---
  StaticJsonDocument<300> doc;
  doc["cycle_active"] = cycleRunning;
  doc["state"]        = (currentCycleState == STATE_LIGHT) ? "LUZ (16h)" : ((currentCycleState == STATE_DARK) ? "OSCURIDAD (8h)" : "APAGADO");
  doc["elapsed_sec"]  = cycleRunning ? (millis() - cycleStartTime) / 1000 : 0;
  doc["temp"]         = tempSi7021;
  doc["hum"]          = humidity;
  doc["lux"]          = lux;
  doc["uv"]           = uvIndex;
  doc["press"]        = pressure;
  doc["relay_uv"]     = digitalRead(RELAY_UV_PIN);
  doc["relay_hum"]    = digitalRead(RELAY_HUM_PIN);
  doc["relay_heat"]   = digitalRead(RELAY_HEAT_PIN);

  serializeJson(doc, Serial);
  Serial.println();
}

void updateDisplay() {
  lcd.clear();
  switch (lcdPage) {
    case 0:
      lcd.setCursor(0, 0); lcd.print("T:"); lcd.print(tempSi7021, 1); lcd.print("C H:"); lcd.print(humidity, 1); lcd.print("%");
      lcd.setCursor(0, 1); lcd.print("Ciclo: "); lcd.print(cycleRunning ? "ON" : "OFF");
      break;
    case 1:
      lcd.setCursor(0, 0); lcd.print("Lux: "); lcd.print((int)lux);
      lcd.setCursor(0, 1); lcd.print("UV Ind: "); lcd.print(uvIndex, 2);
      break;
    case 2:
      lcd.setCursor(0, 0); lcd.print("Presion:");
      lcd.setCursor(0, 1); lcd.print(pressure, 1); lcd.print(" hPa");
      break;
    case 3:
      lcd.setCursor(0, 0); lcd.print("UV:"); lcd.print(digitalRead(RELAY_UV_PIN)?"ON":"OFF");
      lcd.print(" H:"); lcd.print(digitalRead(RELAY_HUM_PIN)?"ON":"OFF");
      lcd.setCursor(0, 1); lcd.print("Heat:"); lcd.print(digitalRead(RELAY_HEAT_PIN)?"ON":"OFF");
      break;
  }
}
