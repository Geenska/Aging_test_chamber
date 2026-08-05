import customtkinter as ctk

class SensorCardsFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Tarjeta 1: Temperatura
        self.temp_card = self._create_card("Temperatura", "--- °C", "#e74c3c", row=0, col=0)
        
        # Tarjeta 2: Humedad
        self.hum_card = self._create_card("Humedad Relativa", "--- %", "#3498db", row=0, col=1)
        
        # Tarjeta 3: Iluminancia (Lux)
        self.lux_card = self._create_card("Iluminancia (GY-30)", "--- Lux", "#f1c40f", row=0, col=2)
        
        # Tarjeta 4: Indice UV
        self.uv_card = self._create_card("Indice UV (Si1145)", "---", "#9b59b6", row=1, col=0)
        
        # Tarjeta 5: Presion
        self.press_card = self._create_card("Presion Barometrica", "--- hPa", "#1abc9c", row=1, col=1)
        
        # Tarjeta 6: Indice de Envejecimiento Acumulado
        self.aging_card = self._create_card("Indice de Envejecimiento", "0.0 %", "#e67e22", row=1, col=2)

    def _create_card(self, title, default_val, accent_color, row, col):
        frame = ctk.CTkFrame(self, corner_radius=10, border_width=2, border_color=accent_color)
        frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        lbl_title = ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=13, weight="bold"))
        lbl_title.pack(padx=10, pady=(10, 5))
        
        lbl_val = ctk.CTkLabel(frame, text=default_val, font=ctk.CTkFont(size=22, weight="bold"), text_color=accent_color)
        lbl_val.pack(padx=10, pady=(0, 10))
        
        return lbl_val

    def update_values(self, data, aging_summary):
        if "temp" in data:
            self.temp_card.configure(text=f"{data['temp']:.1f} °C")
        if "hum" in data:
            self.hum_card.configure(text=f"{data['hum']:.1f} %")
        if "lux" in data:
            self.lux_card.configure(text=f"{data['lux']:.0f} Lux")
        if "uv" in data:
            self.uv_card.configure(text=f"{data['uv']:.2f}")
        if "press" in data:
            self.press_card.configure(text=f"{data['press']:.1f} hPa")
            
        if aging_summary:
            pct = aging_summary.get("aging_pct", 0.0)
            eq_hrs = aging_summary.get("eq_hours", 0.0)
            self.aging_card.configure(text=f"{pct:.1f}% ({eq_hrs}h eq)")
