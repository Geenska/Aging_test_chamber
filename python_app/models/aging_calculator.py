import os
import csv
from datetime import datetime

class AgingCalculator:
    def __init__(self, log_dir="logs", target_aging_hours=100.0):
        self.log_dir = log_dir
        self.target_aging_hours = target_aging_hours
        
        self.accumulated_seconds = 0
        self.accumulated_lux_hours = 0.0
        self.accumulated_uv_hours = 0.0
        self.equivalent_aging_hours = 0.0
        self.aging_index_percent = 0.0
        
        self.log_file_path = None
        self._setup_logging()

    def _setup_logging(self):
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        filename = f"aging_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self.log_file_path = os.path.join(self.log_dir, filename)
        
        with open(self.log_file_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "Timestamp", "Cycle_Active", "State", "Temp_C", "Hum_Pct", 
                "Lux", "UV_Index", "Pressure_hPa", "Eq_Aging_Hours", "Aging_Index_Pct"
            ])

    def process_sample(self, data, dt_seconds=1.0):
        if not data:
            return

        temp = data.get("temp", 25.0)
        lux = data.get("lux", 0.0)
        uv = data.get("uv", 0.0)
        cycle_active = data.get("cycle_active", False)

        if cycle_active:
            self.accumulated_seconds += dt_seconds
            
            # Factor de aceleración por Temperatura (Arrhenius Q10 = 2 por cada 10 °C arriba de 25°C)
            q10_factor = 2.0 ** ((temp - 25.0) / 10.0) if temp >= 25.0 else 1.0
            
            # Horas equivalentes ganadas en este delta de tiempo
            dt_hours = dt_seconds / 3600.0
            self.accumulated_lux_hours += lux * dt_hours
            self.accumulated_uv_hours += uv * dt_hours
            
            # Cálculo del incremento equivalente de envejecimiento
            self.equivalent_aging_hours += dt_hours * q10_factor
            
            # Porcentaje del índice de envejecimiento respecto a la meta de prueba (0 a 100%)
            self.aging_index_percent = min(100.0, (self.equivalent_aging_hours / self.target_aging_hours) * 100.0)

        # Escribir en archivo CSV
        with open(self.log_file_path, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                data.get("cycle_active", False),
                data.get("state", "OFF"),
                temp,
                data.get("hum", 0.0),
                lux,
                uv,
                data.get("press", 0.0),
                round(self.equivalent_aging_hours, 3),
                round(self.aging_index_percent, 2)
            ])

    def get_summary(self):
        return {
            "eq_hours": round(self.equivalent_aging_hours, 2),
            "aging_pct": round(self.aging_index_percent, 2),
            "lux_hours": round(self.accumulated_lux_hours, 1),
            "uv_hours": round(self.accumulated_uv_hours, 2)
        }
