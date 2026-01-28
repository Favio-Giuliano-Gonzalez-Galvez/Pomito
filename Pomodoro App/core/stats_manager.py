import json
from datetime import date, datetime, timedelta
from PyQt6.QtCore import QSettings


class StatisticsManager:
    """Clase para manejar estadísticas de uso"""
    
    def __init__(self):
        self.settings = QSettings("PomodoroApp", "Statistics")
        self.today_stats = self.load_today_stats()
        self.all_stats = self.load_all_stats()
        
    def load_today_stats(self):
        """Carga las estadísticas del día actual"""
        today_str = date.today().isoformat()
        stats_json = self.settings.value(today_str, "{}")
        
        try:
            stats = json.loads(stats_json)
        except:
            stats = {}
            
        # Asegurar que todas las claves existan
        default_stats = {
            "cycles": 0,
            "work_time": 0,  # En minutos
            "sessions": 0,
            "total_time": 0  # Tiempo total en minutos
        }
        
        # Combinar con valores por defecto
        for key, value in default_stats.items():
            if key not in stats:
                stats[key] = value
                
        return stats
        
    def load_all_stats(self):
        """Carga todas las estadísticas históricas"""
        all_stats = {
            "total_cycles": 0,
            "total_work_time": 0,  # En minutos
            "total_sessions": 0,
            "best_day_cycles": 0,
            "best_day_date": "",
            "average_daily": 0,
            "history": {}  # Datos por día: {fecha: {cycles: X, work_time: Y}}
        }
        
        # Cargar datos históricos desde settings
        for key in self.settings.allKeys():
            if key != "summary":
                try:
                    day_stats = json.loads(self.settings.value(key, "{}"))
                    if "cycles" in day_stats:
                        # Actualizar totales
                        all_stats["total_cycles"] += day_stats["cycles"]
                        all_stats["total_work_time"] += day_stats["work_time"]
                        all_stats["total_sessions"] += day_stats.get("sessions", 0)
                        
                        # Guardar en historia
                        all_stats["history"][key] = day_stats
                        
                        # Verificar si es el mejor día
                        if day_stats["cycles"] > all_stats["best_day_cycles"]:
                            all_stats["best_day_cycles"] = day_stats["cycles"]
                            all_stats["best_day_date"] = key
                except:
                    continue
        
        # Calcular promedio diario (solo si hay datos)
        if all_stats["history"]:
            days_count = len(all_stats["history"])
            all_stats["average_daily"] = all_stats["total_cycles"] / days_count
        
        # Guardar resumen
        self.settings.setValue("summary", json.dumps(all_stats))
        return all_stats
        
    def save_today_stats(self):
        """Guarda las estadísticas del día actual"""
        today_str = date.today().isoformat()
        self.settings.setValue(today_str, json.dumps(self.today_stats))
        
        # Actualizar estadísticas globales
        self.update_all_stats()
        
    def update_all_stats(self):
        """Actualiza las estadísticas globales"""
        self.all_stats = self.load_all_stats()
        
    def add_cycle(self):
        """Añade un ciclo completado"""
        self.today_stats["cycles"] += 1
        self.save_today_stats()
        
    def add_work_time(self, minutes):
        """Añade tiempo de trabajo"""
        self.today_stats["work_time"] += minutes
        self.today_stats["total_time"] += minutes
        self.save_today_stats()
        
    def add_session(self):
        """Añade una sesión"""
        self.today_stats["sessions"] += 1
        self.save_today_stats()
        
    def get_today_summary(self):
        """Obtiene un resumen del día"""
        return (
            f"Ciclos hoy: {self.today_stats['cycles']}\n"
            f"Trabajo hoy: {self.today_stats['work_time']} min\n"
            f"Sesiones hoy: {self.today_stats['sessions']}\n"
            f"Productividad: {self.today_stats['work_time'] / 60:.1f} horas"
        )
    
    def get_weekly_summary(self):
        """Obtiene resumen de la última semana"""
        weekly_data = {}
        for i in range(7):
            day = date.today() - timedelta(days=i)
            day_str = day.isoformat()
            stats_json = self.settings.value(day_str, "{}")
            try:
                stats = json.loads(stats_json)
                weekly_data[day.strftime("%a")] = stats.get("cycles", 0)
            except:
                weekly_data[day.strftime("%a")] = 0
        
        return weekly_data
    
    def get_general_summary(self):
        """Obtiene un resumen general real"""
        return (
            f"Total de ciclos: {self.all_stats['total_cycles']}\n"
            f"Tiempo total trabajado: {self.all_stats['total_work_time'] / 60:.0f} horas\n"
            f"Promedio diario: {self.all_stats['average_daily']:.1f} ciclos\n"
            f"Mejor día: {self.all_stats['best_day_cycles']} ciclos\n"
            f"  ({self.format_date(self.all_stats['best_day_date'])})"
        )
    
    def format_date(self, date_str):
        """Formatea una fecha ISO a formato legible"""
        if not date_str:
            return "Nunca"
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d")
            return d.strftime("%d/%m/%Y")
        except:
            return date_str
        
    def reset_today_stats(self):
        """Resetea las estadísticas del día actual"""
        today_str = date.today().isoformat()
        default_stats = {
            "cycles": 0,
            "work_time": 0,
            "sessions": 0,
            "total_time": 0
        }
        self.today_stats = default_stats
        self.settings.setValue(today_str, json.dumps(default_stats))
        self.update_all_stats()
        
    def reset_all_stats(self):
        """Resetea todas las estadísticas guardadas"""
        self.settings.clear()
        self.today_stats = {
            "cycles": 0,
            "work_time": 0,
            "sessions": 0,
            "total_time": 0
        }
        self.all_stats = self.load_all_stats()