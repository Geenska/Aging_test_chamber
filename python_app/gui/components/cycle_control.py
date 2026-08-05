import customtkinter as ctk

class CycleControlFrame(ctk.CTkFrame):
    def __init__(self, master, on_start_callback=None, on_stop_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_start_callback = on_start_callback
        self.on_stop_callback = on_stop_callback

        self.grid_columnconfigure((0, 1, 2), weight=1)

        # 1. Botones de Control del Ciclo
        self.btn_start = ctk.CTkButton(
            self, text="▶ INICIAR CICLO 16h/8h", fg_color="#2ecc71", hover_color="#27ae60",
            font=ctk.CTkFont(size=14, weight="bold"), command=self._start_clicked
        )
        self.btn_start.grid(row=0, column=0, padx=10, pady=15, sticky="ew")

        self.btn_stop = ctk.CTkButton(
            self, text="⏹ DETENER CICLO", fg_color="#e74c3c", hover_color="#c0392b",
            font=ctk.CTkFont(size=14, weight="bold"), command=self._stop_clicked
        )
        self.btn_stop.grid(row=0, column=1, padx=10, pady=15, sticky="ew")

        # 2. Indicador de Estado del Ciclo
        self.lbl_status = ctk.CTkLabel(
            self, text="ESTADO: CICLO DETENIDO", font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#7f8c8d"
        )
        self.lbl_status.grid(row=0, column=2, padx=10, pady=15, sticky="ew")

        # 3. Estado de Relés / Actuadores
        self.relay_frame = ctk.CTkFrame(self)
        self.relay_frame.grid(row=1, column=0, columnspan=3, padx=10, pady=(0, 10), sticky="ew")
        self.relay_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.lbl_relay_uv = ctk.CTkLabel(self.relay_frame, text="Lámpara UV: OFF", text_color="#7f8c8d", font=ctk.CTkFont(weight="bold"))
        self.lbl_relay_uv.grid(row=0, column=0, pady=5)

        self.lbl_relay_hum = ctk.CTkLabel(self.relay_frame, text="Humidificador: OFF", text_color="#7f8c8d", font=ctk.CTkFont(weight="bold"))
        self.lbl_relay_hum.grid(row=0, column=1, pady=5)

        self.lbl_relay_heat = ctk.CTkLabel(self.relay_frame, text="Calefacción: OFF", text_color="#7f8c8d", font=ctk.CTkFont(weight="bold"))
        self.lbl_relay_heat.grid(row=0, column=2, pady=5)

    def _start_clicked(self):
        if self.on_start_callback:
            self.on_start_callback()

    def _stop_clicked(self):
        if self.on_stop_callback:
            self.on_stop_callback()

    def update_cycle_status(self, data):
        cycle_active = data.get("cycle_active", False)
        state_str = data.get("state", "APAGADO")
        elapsed_sec = data.get("elapsed_sec", 0)

        hrs = elapsed_sec // 3600
        mins = (elapsed_sec % 3600) // 60
        secs = elapsed_sec % 60

        if cycle_active:
            self.lbl_status.configure(text=f"ESTADO: {state_str} ({hrs:02d}:{mins:02d}:{secs:02d})", text_color="#2ecc71")
        else:
            self.lbl_status.configure(text="ESTADO: CICLO INACTIVO", text_color="#7f8c8d")

        # Actualizar indicadores de relé
        self._set_relay_label(self.lbl_relay_uv, "Lámpara UV", data.get("relay_uv", 0), "#9b59b6")
        self._set_relay_label(self.lbl_relay_hum, "Humidificador", data.get("relay_hum", 0), "#3498db")
        self._set_relay_label(self.lbl_relay_heat, "Calefacción", data.get("relay_heat", 0), "#e74c3c")

    def _set_relay_label(self, label, name, is_on, active_color):
        if is_on:
            label.configure(text=f"{name}: ON", text_color=active_color)
        else:
            label.configure(text=f"{name}: OFF", text_color="#7f8c8d")
