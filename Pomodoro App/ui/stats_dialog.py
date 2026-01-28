from datetime import date, timedelta
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class StatisticsDialog(QDialog):
    """Diálogo para mostrar estadísticas REALES"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("Estadísticas Pomodoro")
        self.setFixedSize(450, 600)
        self.init_ui()
        self.load_statistics()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Título
        title_label = QLabel("📊 Estadísticas de Productividad")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 20px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Estadísticas del día (REALES)
        self.today_group = QGroupBox("Hoy")
        today_layout = QVBoxLayout()
        
        self.today_stats_label = QLabel()
        self.today_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        
        today_layout.addWidget(self.today_stats_label)
        self.today_group.setLayout(today_layout)
        
        # Estadísticas generales (AHORA REALES)
        total_group = QGroupBox("Resumen General")
        total_layout = QVBoxLayout()
        
        self.general_stats_label = QLabel()
        self.general_stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        
        total_layout.addWidget(self.general_stats_label)
        total_group.setLayout(total_layout)
        
        # Gráfico semanal (AHORA REAL)
        chart_group = QGroupBox("Productividad Semanal (Real)")
        chart_layout = QVBoxLayout()
        
        self.chart_label = QLabel()
        self.chart_label.setFont(QFont("Courier New", 10))
        self.chart_label.setStyleSheet("font-family: 'Courier New'; font-size: 12px;")
        
        chart_layout.addWidget(self.chart_label)
        chart_group.setLayout(chart_layout)
        
        # Botones
        button_layout = QHBoxLayout()
        
        # Botón para resetear estadísticas de hoy
        reset_today_btn = QPushButton("Resetear Hoy")
        reset_today_btn.setToolTip("Resetear estadísticas del día actual")
        reset_today_btn.clicked.connect(self.reset_today_stats)
        reset_today_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #f57c00;
            }
        """)
        
        # Botón para resetear todas las estadísticas
        reset_all_btn = QPushButton("Resetear Todo")
        reset_all_btn.setToolTip("Resetear todas las estadísticas")
        reset_all_btn.clicked.connect(self.reset_all_stats)
        reset_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        
        export_btn = QPushButton("Exportar Datos")
        export_btn.clicked.connect(self.export_data)
        
        close_btn = QPushButton("Cerrar")
        close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(reset_today_btn)
        button_layout.addWidget(reset_all_btn)
        button_layout.addStretch()
        button_layout.addWidget(export_btn)
        button_layout.addWidget(close_btn)
        
        # Agregar todo al layout
        layout.addWidget(title_label)
        layout.addWidget(self.today_group)
        layout.addWidget(total_group)
        layout.addWidget(chart_group)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def load_statistics(self):
        """Carga y muestra las estadísticas REALES"""
        if hasattr(self.parent, 'stats_manager'):
            # Estadísticas de hoy
            today_summary = self.parent.stats_manager.get_today_summary()
            self.today_stats_label.setText(today_summary)
            
            # Estadísticas generales REALES
            general_summary = self.parent.stats_manager.get_general_summary()
            self.general_stats_label.setText(general_summary)
            
            # Gráfico semanal REAL
            weekly_data = self.parent.stats_manager.get_weekly_summary()
            chart_text = self.generate_weekly_chart(weekly_data)
            self.chart_label.setText(chart_text)
            
    def generate_weekly_chart(self, weekly_data):
        """Genera gráfico de barras ASCII con datos reales"""
        # Ordenar días de la semana
        days_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        
        # Traducir días en español
        day_translation = {
            "Mon": "Lun", "Tue": "Mar", "Wed": "Mié",
            "Thu": "Jue", "Fri": "Vie", "Sat": "Sáb",
            "Sun": "Dom"
        }
        
        chart_text = ""
        max_cycles = max(weekly_data.values()) if weekly_data else 1
        
        for eng_day in days_order:
            esp_day = day_translation.get(eng_day, eng_day)
            cycles = weekly_data.get(eng_day, 0)
            
            # Calcular barras (máximo 10 caracteres)
            bar_length = int((cycles / max_cycles) * 10) if max_cycles > 0 else 0
            bar = "█" * bar_length
            
            chart_text += f"{esp_day}: {bar:10} ({cycles} ciclos)\n"
            
        return chart_text
        
    def export_data(self):
        """Exporta los datos estadísticos REALES"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Exportar Estadísticas", 
            f"pomodoro_stats_{date.today().isoformat()}.txt",
            "Archivos de texto (*.txt);;Archivos CSV (*.csv);;Todos los archivos (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("=== ESTADÍSTICAS POMODORO ===\n\n")
                    f.write(f"Fecha del reporte: {date.today().strftime('%d/%m/%Y')}\n")
                    f.write("=" * 40 + "\n\n")
                    
                    # Estadísticas de hoy
                    f.write("ESTADÍSTICAS DE HOY:\n")
                    f.write(self.parent.stats_manager.get_today_summary())
                    f.write("\n\n")
                    
                    # Estadísticas generales
                    f.write("RESUMEN GENERAL:\n")
                    f.write(self.parent.stats_manager.get_general_summary())
                    f.write("\n\n")
                    
                    # Datos semanales
                    f.write("SEMANA ACTUAL:\n")
                    weekly_data = self.parent.stats_manager.get_weekly_summary()
                    for day, cycles in weekly_data.items():
                        f.write(f"{day}: {cycles} ciclos\n")
                    
                QMessageBox.information(self, "Exportar", 
                                      f"Estadísticas exportadas correctamente:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", 
                                   f"No se pudo exportar: {str(e)}")
            
    def reset_today_stats(self):
        """Resetea las estadísticas del día actual"""
        reply = QMessageBox.question(
            self, "Resetear Estadísticas de Hoy",
            "¿Estás seguro de que quieres resetear las estadísticas de hoy?\n"
            "Esta acción no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.parent.stats_manager.reset_today_stats()
            self.load_statistics()  # Recargar para mostrar los datos reseteados
            QMessageBox.information(self, "Reset Exitoso", 
                                  "Estadísticas de hoy reseteadas correctamente.")
            
    def reset_all_stats(self):
        """Resetea todas las estadísticas"""
        reply = QMessageBox.question(
            self, "Resetear Todas las Estadísticas",
            "¿Estás seguro de que quieres resetear TODAS las estadísticas?\n"
            "Esta acción eliminará todos los datos históricos y no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.parent.stats_manager.reset_all_stats()
            self.load_statistics()  # Recargar para mostrar los datos reseteados
            QMessageBox.information(self, "Reset Exitoso", 
                                  "Todas las estadísticas han sido reseteadas.")