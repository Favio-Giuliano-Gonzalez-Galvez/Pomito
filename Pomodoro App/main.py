import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QPalette, QColor, QFont
from ui.main_window import PomodoroApp
from utils.helpers import create_sound_files


def main():
    """Función principal para ejecutar la aplicación"""
    app = QApplication(sys.argv)
    
    # Crear archivos de sonido por defecto si no existen
    create_sound_files()
    
    # Configurar estilo de la aplicación
    app.setStyle("Fusion")
    
    # Configurar paleta de colores
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(248, 249, 250))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(33, 37, 41))
    palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
    app.setPalette(palette)
    
    # Establecer fuente por defecto
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Crear y mostrar la ventana principal
    window = PomodoroApp()
    window.show()
    
    sys.exit(app.exec())



if __name__ == "__main__":
    main()