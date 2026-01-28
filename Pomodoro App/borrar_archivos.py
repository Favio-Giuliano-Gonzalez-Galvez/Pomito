# Script para resetear configuraciones
import os
from PyQt6.QtCore import QSettings

def reset_all_configs():
    """Borra todas las configuraciones"""
    # Configuración principal
    settings = QSettings("PomodoroApp", "Config")
    settings.clear()
    
    # Estadísticas
    stats = QSettings("PomodoroApp", "Statistics")
    stats.clear()
    
    print("✓ Configuraciones reseteadas")
    print("✓ Reinicia la aplicación")

if __name__ == "__main__":
    reset_all_configs()