import customtkinter as ctk

class SetpointPanelFrame(ctk.CTkFrame):
    def __init__(self, master, on_apply_setpoints=None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_apply_setpoints = on_apply_setpoints

        self.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Campo 1: Setpoint Humedad Deseada (%)
        lbl_hum = ctk.CTkLabel(self, text="Set Humedad (%):", font=ctk.CTkFont(size=12, weight="bold"))
        lbl_hum.grid(row=0, column=0, padx=5, pady=(10, 2))
        self.entry_hum = ctk.CTkEntry(self, placeholder_text="70.0")
        self.entry_hum.insert(0, "70.0")
        self.entry_hum.grid(row=1, column=0, padx=5, pady=(0, 10))

        # Campo 2: Setpoint Temperatura Deseada (°C)
        lbl_temp = ctk.CTkLabel(self, text="Set Temp (°C):", font=ctk.CTkFont(size=12, weight="bold"))
        lbl_temp.grid(row=0, column=1, padx=5, pady=(10, 2))
        self.entry_temp = ctk.CTkEntry(self, placeholder_text="40.0")
        self.entry_temp.insert(0, "40.0")
        self.entry_temp.grid(row=1, column=1, padx=5, pady=(0, 10))

        # Campo 3: Umbral de Lux para Lámpara UV
        lbl_lux = ctk.CTkLabel(self, text="Umbral Lux:", font=ctk.CTkFont(size=12, weight="bold"))
        lbl_lux.grid(row=0, column=2, padx=5, pady=(10, 2))
        self.entry_lux = ctk.CTkEntry(self, placeholder_text="500.0")
        self.entry_lux.insert(0, "500.0")
        self.entry_lux.grid(row=1, column=2, padx=5, pady=(0, 10))

        # Botón Enviar Parámetros al ESP32
        self.btn_apply = ctk.CTkButton(
            self, text="⚙ APLICAR PARÁMETROS", fg_color="#34495e", hover_color="#2c3e50",
            font=ctk.CTkFont(size=12, weight="bold"), command=self._apply_clicked
        )
        self.btn_apply.grid(row=1, column=3, padx=10, pady=(0, 10), sticky="ew")

    def _apply_clicked(self):
        try:
            target_hum = float(self.entry_hum.get())
            target_temp = float(self.entry_temp.get())
            lux_thresh = float(self.entry_lux.get())

            if self.on_apply_setpoints:
                self.on_apply_setpoints(target_hum, target_temp, lux_thresh)
        except ValueError:
            print("[SetpointPanel] Error: Ingrese valores numéricos válidos en los setpoints.")
