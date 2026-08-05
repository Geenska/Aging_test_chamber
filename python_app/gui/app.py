import tkinter as tk
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from models.serial_worker import SerialWorker
from models.aging_calculator import AgingCalculator
from gui.components.sensor_cards import SensorCardsFrame
from gui.components.cycle_control import CycleControlFrame
from gui.components.setpoint_panel import SetpointPanelFrame

class AgingChamberApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Laboratorio CODICE - Cámara de Envejecimiento")
        self.geometry("1100x860")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Instancias de Lógica (Modelos)
        self.serial_worker = SerialWorker(
            data_callback=self._on_data_received,
            status_callback=self._on_connection_status_changed
        )
        self.aging_calc = AgingCalculator(target_aging_hours=100.0)

        # Históricos para gráfica Matplotlib
        self.history_time = []
        self.history_temp = []
        self.history_hum = []
        self.history_lux = []
        self.max_points = 60

        # Construir Interfaz Visual
        self._build_ui()

    def _build_ui(self):
        # 0 & 1. Encabezado Único: Título a la Izquierda y Conexión Serial a la Derecha
        self.top_header = ctk.CTkFrame(self)
        self.top_header.pack(fill="x", padx=15, pady=(10, 5))

        # Lado Izquierdo: Título y Subtítulo
        self.title_box = ctk.CTkFrame(self.top_header, fg_color="transparent")
        self.title_box.pack(side="left", padx=10, pady=5)

        lbl_main_title = ctk.CTkLabel(
            self.title_box, text="Laboratorio CODICE",
            font=ctk.CTkFont(size=20, weight="bold"), text_color="#3498db"
        )
        lbl_main_title.pack(anchor="w")

        lbl_sub_title = ctk.CTkLabel(
            self.title_box, text="Cámara de Envejecimiento Acelerado",
            font=ctk.CTkFont(size=12, weight="bold"), text_color="#bdc3c7"
        )
        lbl_sub_title.pack(anchor="w")

        # Lado Derecho: Controles del Puerto Serial
        self.serial_box = ctk.CTkFrame(self.top_header, fg_color="transparent")
        self.serial_box.pack(side="right", padx=10, pady=5)

        self.lbl_conn_status = ctk.CTkLabel(self.serial_box, text="Desconectado", text_color="#e74c3c", font=ctk.CTkFont(weight="bold"))
        self.lbl_conn_status.pack(side="right", padx=10)

        self.btn_connect = ctk.CTkButton(self.serial_box, text="Conectar ESP32", width=110, fg_color="#27ae60", command=self._toggle_connection)
        self.btn_connect.pack(side="right", padx=5)

        btn_refresh = ctk.CTkButton(self.serial_box, text="🔄", width=35, command=self._refresh_ports)
        btn_refresh.pack(side="right", padx=2)

        self.combo_ports = ctk.CTkComboBox(self.serial_box, width=130, values=self.serial_worker.get_available_ports() or ["No hay puertos"])
        self.combo_ports.pack(side="right", padx=5)

        # 2. Control de Ciclo (16h/8h) y Relés
        self.cycle_panel = CycleControlFrame(
            self,
            on_start_callback=self._send_start_cycle,
            on_stop_callback=self._send_stop_cycle
        )
        self.cycle_panel.pack(fill="x", padx=15, pady=5)

        # 3. Tarjetas de Sensores en Tiempo Real
        self.cards_frame = SensorCardsFrame(self)
        self.cards_frame.pack(fill="x", padx=15, pady=5)

        # 4. Panel de Parámetros y Setpoints
        self.setpoint_panel = SetpointPanelFrame(self, on_apply_setpoints=self._send_setpoints)
        self.setpoint_panel.pack(fill="x", padx=15, pady=5)

        # 5. Área de Gráficas en Tiempo Real (Matplotlib)
        self._build_plot_area()

    def _build_plot_area(self):
        self.plot_frame = ctk.CTkFrame(self)
        self.plot_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        plt.style.use('dark_background')
        # Configurar 1 fila y 2 columnas (Lado a lado)
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(10, 4))
        self.fig.patch.set_facecolor('#242424')
        self.ax1.set_facecolor('#1e1e1e')
        self.ax2.set_facecolor('#1e1e1e')

        self.ax1.set_title("Temperatura (°C) y Humedad (%)", color="white", fontsize=10, fontweight="bold")
        self.ax1.set_xlabel("Muestras recientes", color="#bdc3c7", fontsize=8)

        self.ax2.set_title("Iluminancia - GY-30 (Lux)", color="white", fontsize=10, fontweight="bold")
        self.ax2.set_xlabel("Muestras recientes", color="#bdc3c7", fontsize=8)

        self.fig.tight_layout(pad=1.2)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

    def _refresh_ports(self):
        ports = self.serial_worker.get_available_ports()
        self.combo_ports.configure(values=ports if ports else ["No hay puertos"])
        if ports:
            self.combo_ports.set(ports[0])

    def _toggle_connection(self):
        if self.serial_worker.is_running:
            self.serial_worker.disconnect()
        else:
            selected_port = self.combo_ports.get()
            if selected_port and selected_port != "No hay puertos":
                self.serial_worker.connect(selected_port)

    def _on_connection_status_changed(self, connected, message):
        self.after(0, self._update_conn_ui, connected, message)

    def _update_conn_ui(self, connected, message):
        if connected:
            self.btn_connect.configure(text="Desconectar", fg_color="#e74c3c")
            self.lbl_conn_status.configure(text=f"🟢 {message}", text_color="#2ecc71")
        else:
            self.btn_connect.configure(text="Conectar ESP32", fg_color="#27ae60")
            self.lbl_conn_status.configure(text=f"🔴 {message}", text_color="#e74c3c")

    def _on_data_received(self, data):
        self.after(0, self._process_telemetry, data)

    def _process_telemetry(self, data):
        # 1. Calcular Índice de Envejecimiento y guardar en CSV
        self.aging_calc.process_sample(data, dt_seconds=1.0)
        summary = self.aging_calc.get_summary()

        # 2. Actualizar tarjetas y estado del ciclo en la interfaz
        self.cards_frame.update_values(data, summary)
        self.cycle_panel.update_cycle_status(data)

        # 3. Actualizar datos para las gráficas
        self.history_time.append(len(self.history_time))
        self.history_temp.append(data.get("temp", 0.0))
        self.history_hum.append(data.get("hum", 0.0))
        self.history_lux.append(data.get("lux", 0.0))

        if len(self.history_time) > self.max_points:
            self.history_time.pop(0)
            self.history_temp.pop(0)
            self.history_hum.pop(0)
            self.history_lux.pop(0)

        # 4. Redibujar gráficas en vivo (Lado Izquierdo: Temp/Hum | Lado Derecho: Lux)
        self.ax1.clear()
        self.ax2.clear()
        
        self.ax1.set_facecolor('#1e1e1e')
        self.ax2.set_facecolor('#1e1e1e')

        self.ax1.set_title("Temperatura (°C) y Humedad (%)", color="white", fontsize=10, fontweight="bold")
        self.ax1.set_xlabel("Muestras recientes", color="#bdc3c7", fontsize=8)
        self.ax1.plot(self.history_temp, label="Temp (°C)", color="#e74c3c", linewidth=1.8)
        self.ax1.plot(self.history_hum, label="Humedad (%)", color="#3498db", linewidth=1.8)
        self.ax1.legend(loc="upper left", fontsize=8)
        self.ax1.grid(True, linestyle="--", alpha=0.3)

        self.ax2.set_title("Iluminancia - GY-30 (Lux)", color="white", fontsize=10, fontweight="bold")
        self.ax2.set_xlabel("Muestras recientes", color="#bdc3c7", fontsize=8)
        self.ax2.plot(self.history_lux, label="Lux", color="#f1c40f", linewidth=1.8)
        self.ax2.legend(loc="upper left", fontsize=8)
        self.ax2.grid(True, linestyle="--", alpha=0.3)

        self.fig.tight_layout(pad=1.2)
        self.canvas.draw_idle()

    def _send_start_cycle(self):
        self.serial_worker.send_json({"cmd": "START"})

    def _send_stop_cycle(self):
        self.serial_worker.send_json({"cmd": "STOP"})

    def _send_setpoints(self, target_hum, target_temp, lux_thresh):
        payload = {
            "target_hum": target_hum,
            "target_temp": target_temp,
            "lux_thresh": lux_thresh
        }
        self.serial_worker.send_json(payload)
        print(f"[App] Setpoints enviados al ESP32: {payload}")

    def on_closing(self):
        self.serial_worker.disconnect()
        self.destroy()
