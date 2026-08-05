#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <BH1750.h>
#include <Adafruit_BMP085.h>
#include <Adafruit_BMP280.h>
#include <Adafruit_Si7021.h>
#include <Adafruit_SI1145.h>

// -------------------------------------------------------------
// Definición de Pines para Botón y LED
// -------------------------------------------------------------
const int BUTTON_PIN = 4;    // Pin para el pulsador (Switch de 4 pines)
const int LED_PIN    = 5;    // Pin para el LED controlado por luz

// Umbral de luz (en Lux) para encender/apagar el LED
const float LUX_THRESHOLD = 500.0; // Puedes ajustar este valor según necesites

// -------------------------------------------------------------
// Instancias de LCD y Sensores I2C
// -------------------------------------------------------------
LiquidCrystal_I2C lcd(0x27, 16, 2);

BH1750 lightMeter;
Adafruit_BMP085 bmp180;
Adafruit_BMP280 bmp280;
Adafruit_Si7021 si7021 = Adafruit_Si7021();
Adafruit_SI1145 uvSensor = Adafruit_SI1145();

// Banderas de sensores disponibles
bool hasGY30 = false;
bool hasBMP180 = false;
bool hasBMP280 = false;
bool hasSi7021 = false;
bool hasSi1145 = false;

// Variables de sensores
float lux = 0.0;
float tempSi7021 = 0.0;
float humidity = 0.0;
float pressure = 0.0;
float tempBMP = 0.0;
float uvIndex = 0.0;
uint16_t visLight = 0;
uint16_t irLight = 0;

// Variables de control de pantalla y botón
int lcdPage = 0;
const int TOTAL_PAGES = 4; // Páginas: 0=Si7021, 1=GY30, 2=Si1145, 3=BMP

int lastButtonState = HIGH;
int currentButtonState = HIGH;
unsigned long lastDebounceTime = 0;
const unsigned long DEBOUNCE_DELAY = 50; // 50 ms para antirrebote

// Variables de temporización para lectura de sensores
unsigned long lastReadTime = 0;
const unsigned long READ_INTERVAL = 2000; // Leer sensores cada 1 segundo

// Declaración de funciones
void updateDisplay();
void readSensors();

void setup() {
  Serial.begin(115200);

  // Configuración de pines de entrada/salida
  pinMode(BUTTON_PIN, INPUT_PULLUP); // Usa resistencia pull-up interna
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  // Inicializar I2C (SDA = GPIO 21, SCL = GPIO 22)
  Wire.begin(21, 22);

  // Inicializar Pantalla LCD
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Iniciando...");
  lcd.setCursor(0, 1);
  lcd.print("Lab CODICE");

  // Detectar sensores
  if (lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE)) hasGY30 = true;
  if (bmp180.begin()) hasBMP180 = true;
  else if (bmp280.begin(0x76) || bmp280.begin(0x77)) hasBMP280 = true;
  if (si7021.begin()) hasSi7021 = true;
  if (uvSensor.begin()) hasSi1145 = true;

  delay(1500);
  readSensors();
  updateDisplay();
}

void loop() {
  unsigned long currentMillis = millis();

  // 1. LECTURA DE SENSORES Y CONTROL DE LED (Cada 1 segundo)
  if (currentMillis - lastReadTime >= READ_INTERVAL) {
    lastReadTime = currentMillis;
    readSensors();

    // Control del LED según umbral de Lux (GY-30)
    if (hasGY30) {
      if (lux >= LUX_THRESHOLD) {
        digitalWrite(LED_PIN, HIGH); // Encender LED si se supera el umbral
      } else {
        digitalWrite(LED_PIN, LOW);  // Apagar LED si está por debajo
      }
    }

    // Actualizar pantalla con los nuevos datos recibidos
    updateDisplay();
  }

  // 2. LECTURA DEL BOTÓN (Cambio de página con Antirrebote)
  int reading = digitalRead(BUTTON_PIN);

  if (reading != lastButtonState) {
    lastDebounceTime = currentMillis;
  }

  if ((currentMillis - lastDebounceTime) > DEBOUNCE_DELAY) {
    if (reading != currentButtonState) {
      currentButtonState = reading;

      // Si el botón se presiona (pasa de HIGH a LOW por el INPUT_PULLUP)
      if (currentButtonState == LOW) {
        lcdPage = (lcdPage + 1) % TOTAL_PAGES; // Avanzar página
        updateDisplay();
        Serial.printf("-> Boton presionado. Cambiando a Pagina LCD: %d\n", lcdPage);
      }
    }
  }

  lastButtonState = reading;
}

// -------------------------------------------------------------
// Función para obtener datos de todos los sensores
// -------------------------------------------------------------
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

  // --- REPORTE EN MONITOR SERIAL ---
  Serial.println("\n----------------- [Lab CODICE] -----------------");
  Serial.println("---------- [Camara de envejecimiento] ----------");
  Serial.println("----------------- [ LECTURAS ] -----------------\n");
 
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
}

// -------------------------------------------------------------
// Función para renderizar la pantalla LCD activa
// -------------------------------------------------------------
void updateDisplay() {
  lcd.clear();

  switch (lcdPage) {
    case 0:
      // Página 1: Temp y Humedad (Si7021)
      lcd.setCursor(0, 0);
      lcd.print("Temp: ");
      if (hasSi7021) { lcd.print(tempSi7021, 1); lcd.print(" C"); }
      else lcd.print("N/A");

      lcd.setCursor(0, 1);
      lcd.print("Humedad: ");
      if (hasSi7021) { lcd.print(humidity, 1); lcd.print(" %"); }
      else lcd.print("N/A");
      break;

    case 1:
      // Página 2: Iluminancia (GY-30)
      lcd.setCursor(0, 0);
      lcd.print("Sensor Luz GY30");
      lcd.setCursor(0, 1);
      lcd.print("Lux: ");
      if (hasGY30) { lcd.print(lux, 1); }
      else lcd.print("N/A");
      break;

    case 2:
      // Página 3: Radiación UV (Si1145)
      lcd.setCursor(0, 0);
      lcd.print("Sensor UV Si1145");
      lcd.setCursor(0, 1);
      lcd.print("Indice UV: ");
      if (hasSi1145) { lcd.print(uvIndex, 2); }
      else lcd.print("N/A");
      break;

    case 3:
      // Página 4: Presión Barométrica (BMP)
      lcd.setCursor(0, 0);
      lcd.print("Presion Barom.");
      lcd.setCursor(0, 1);
      if (hasBMP180 || hasBMP280) { lcd.print(pressure, 1); lcd.print(" hPa"); }
      else lcd.print("N/A");
      break;
  }
}
