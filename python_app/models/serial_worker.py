import json
import time
import threading
import serial
import serial.tools.list_ports

class SerialWorker:
    def __init__(self, baudrate=115200, data_callback=None, status_callback=None):
        self.baudrate = baudrate
        self.data_callback = data_callback
        self.status_callback = status_callback
        self.serial_port = None
        self.is_running = False
        self.thread = None

    @staticmethod
    def get_available_ports():
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]

    def connect(self, port_name):
        try:
            self.serial_port = serial.Serial(port_name, self.baudrate, timeout=1)
            time.sleep(1.5) # Dar tiempo de reinicio al ESP32
            self.is_running = True
            self.thread = threading.Thread(target=self._read_loop, daemon=True)
            self.thread.start()
            if self.status_callback:
                self.status_callback(True, f"Conectado a {port_name}")
            return True
        except Exception as e:
            if self.status_callback:
                self.status_callback(False, f"Error al conectar: {str(e)}")
            return False

    def disconnect(self):
        self.is_running = False
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
        if self.status_callback:
            self.status_callback(False, "Desconectado")

    def send_json(self, payload_dict):
        if self.serial_port and self.serial_port.is_open:
            try:
                msg = json.dumps(payload_dict) + "\n"
                self.serial_port.write(msg.encode('utf-8'))
                return True
            except Exception as e:
                print(f"[SerialWorker] Error al enviar comando: {e}")
        return False

    def _read_loop(self):
        while self.is_running:
            if self.serial_port and self.serial_port.is_open:
                try:
                    line = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        if line.startswith('{') and line.endswith('}'):
                            data = json.loads(line)
                            if self.data_callback:
                                self.data_callback(data)
                        else:
                            print(line)
                except json.JSONDecodeError:
                    pass
                except Exception as e:
                    print(f"[SerialWorker] Error de lectura: {e}")
                    self.disconnect()
                    break
            time.sleep(0.05)
