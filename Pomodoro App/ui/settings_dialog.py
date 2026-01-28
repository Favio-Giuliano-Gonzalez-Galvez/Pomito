import os
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt, QSettings


class SettingsDialog(QDialog):
    """Diálogo para configurar los ajustes de la aplicación"""
    
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("Configuración Pomodoro")
        self.setFixedSize(400, 650)  # Aumentado por las nuevas opciones
        self.init_ui()
        # MOVER load_current_settings DESPUÉS de init_ui
        self.load_current_settings()

        
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Configuración de tiempos
        time_group = QGroupBox("Configuración de Tiempos")
        time_layout = QFormLayout()
        
        self.work_spinbox = QSpinBox()
        self.work_spinbox.setRange(1, 60)
        self.work_spinbox.setSuffix(" minutos")
        
        self.rest_spinbox = QSpinBox()
        self.rest_spinbox.setRange(1, 30)
        self.rest_spinbox.setSuffix(" minutos")
        
        self.long_break_spinbox = QSpinBox()
        self.long_break_spinbox.setRange(5, 60)
        self.long_break_spinbox.setSuffix(" minutos")
        self.long_break_spinbox.setValue(15)
        
        self.long_break_cycles = QSpinBox()
        self.long_break_cycles.setRange(2, 10)
        self.long_break_cycles.setSuffix(" ciclos")
        self.long_break_cycles.setValue(4)
        
        time_layout.addRow("Tiempo de trabajo:", self.work_spinbox)
        time_layout.addRow("Tiempo de descanso corto:", self.rest_spinbox)
        time_layout.addRow("Descanso largo cada:", self.long_break_cycles)
        time_layout.addRow("Duración descanso largo:", self.long_break_spinbox)
        
        time_group.setLayout(time_layout)
        
        # Configuración de sonidos
        sound_group = QGroupBox("Configuración de Sonidos")
        sound_layout = QVBoxLayout()
        
        sound_btn_layout = QHBoxLayout()
        self.work_sound_btn = QPushButton("Sonido trabajo")
        self.work_sound_btn.clicked.connect(lambda: self.select_sound("work"))
        
        self.rest_sound_btn = QPushButton("Sonido descanso")
        self.rest_sound_btn.clicked.connect(lambda: self.select_sound("rest"))
        
        self.test_sound_btn = QPushButton("Probar sonido")
        self.test_sound_btn.clicked.connect(self.test_sound)
        
        sound_btn_layout.addWidget(self.work_sound_btn)
        sound_btn_layout.addWidget(self.rest_sound_btn)
        sound_btn_layout.addWidget(self.test_sound_btn)
        
        self.sound_status_label = QLabel("")
        self.sound_status_label.setStyleSheet("color: #666; font-style: italic;")
        
        sound_layout.addLayout(sound_btn_layout)
        sound_layout.addWidget(self.sound_status_label)
        sound_group.setLayout(sound_layout)
        
        # Configuración de confirmaciones - ¡CREAR PRIMERO!
        confirm_group = QGroupBox("Confirmaciones")
        confirm_layout = QVBoxLayout()
        
        self.confirm_checkbox = QCheckBox("Pedir confirmación al cambiar de estado")
        self.confirm_checkbox.setChecked(True)
        self.confirm_checkbox.setToolTip("Mostrar diálogo de confirmación cuando termine el tiempo")
        
        self.sound_repeat_checkbox = QCheckBox("Repetir sonido hasta confirmar")
        self.sound_repeat_checkbox.setChecked(True)
        self.sound_repeat_checkbox.setToolTip("El sonido se repetirá hasta que confirmes la notificación")
        
        confirm_layout.addWidget(self.confirm_checkbox)
        confirm_layout.addWidget(self.sound_repeat_checkbox)
        confirm_group.setLayout(confirm_layout)
        
        # Configuración de notificaciones
        notify_group = QGroupBox("Notificaciones")
        notify_layout = QVBoxLayout()
        
        self.notify_checkbox = QCheckBox("Mostrar notificaciones del sistema")
        self.notify_checkbox.setChecked(True)
        
        self.auto_start_checkbox = QCheckBox("Iniciar siguiente ciclo automáticamente")
        self.auto_start_checkbox.setChecked(True)
        
        notify_layout.addWidget(self.notify_checkbox)
        notify_layout.addWidget(self.auto_start_checkbox)
        notify_group.setLayout(notify_layout)
        
        # Sección de mantenimiento/reset
        reset_group = QGroupBox("Mantenimiento")
        reset_layout = QVBoxLayout()
        
        self.reset_stats_btn = QPushButton("Resetear Estadísticas")
        self.reset_stats_btn.setToolTip("Resetear todas las estadísticas de uso")
        self.reset_stats_btn.clicked.connect(self.reset_statistics)
        self.reset_stats_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #f57c00;
            }
        """)
        
        self.reset_settings_btn = QPushButton("Resetear Configuración")
        self.reset_settings_btn.setToolTip("Restaurar configuración por defecto")
        self.reset_settings_btn.clicked.connect(self.reset_settings)
        self.reset_settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        
        reset_layout.addWidget(self.reset_stats_btn)
        reset_layout.addWidget(self.reset_settings_btn)
        reset_group.setLayout(reset_layout)
        
        
        # Botones
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Guardar")
        self.save_btn.clicked.connect(self.save_settings)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        self.cancel_btn = QPushButton("Cancelar")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        
        # Agregar todo al layout principal en ORDEN
        layout.addWidget(time_group)
        layout.addWidget(sound_group)
        layout.addWidget(confirm_group)  # Ahora sí existe
        layout.addWidget(notify_group)
        layout.addWidget(reset_group)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
       
       
    def test_sound(self):
        """Prueba el sonido actual con mejor control"""
        # Crear un diálogo simple para probar sonidos
        test_dialog = QDialog(self)
        test_dialog.setWindowTitle("Probar Sonidos")
        test_dialog.setFixedSize(380, 220)
        
        # Conectar el cierre del diálogo para detener sonidos
        test_dialog.finished.connect(self._on_test_dialog_closed)
        
        layout = QVBoxLayout()
        
        # Información de estado
        info_label = QLabel("🔊 Prueba de Sonidos")
        info_label.setStyleSheet("font-weight: bold; font-size: 16px; color: #333;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Mostrar rutas actuales
        work_status = "✓ Configurado" if self.parent.sound_manager.work_sound_path else "✗ Usando beep"
        rest_status = "✓ Configurado" if self.parent.sound_manager.rest_sound_path else "✗ Usando beep"
        
        status_label = QLabel(
            f"Sonido trabajo: <b>{work_status}</b>\n"
            f"Sonido descanso: <b>{rest_status}</b>"
        )
        status_label.setStyleSheet("font-size: 14px; padding: 10px; background-color: #f5f5f5; border-radius: 8px;")
        
        # Botones de prueba
        button_layout = QHBoxLayout()
        
        work_test_btn = QPushButton("🎵 Probar TRABAJO")
        work_test_btn.clicked.connect(lambda: self.parent.sound_manager.play_work_sound_once())
        work_test_btn.setToolTip("Reproduce sonido de trabajo (corta cualquier sonido en reproducción)")
        work_test_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #f57c00;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #f57c00;
                border-color: #ef6c00;
            }
            QPushButton:pressed {
                background-color: #ef6c00;
            }
        """)
        
        rest_test_btn = QPushButton("🎶 Probar DESCANSO")
        rest_test_btn.clicked.connect(lambda: self.parent.sound_manager.play_rest_sound_once())
        rest_test_btn.setToolTip("Reproduce sonido de descanso (corta cualquier sonido en reproducción)")
        rest_test_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #1976D2;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #1976D2;
                border-color: #1565C0;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        
        button_layout.addWidget(work_test_btn)
        button_layout.addWidget(rest_test_btn)
        
        # Botón de parar
        stop_layout = QHBoxLayout()
        stop_btn = QPushButton("⏹️ Detener Sonido")
        stop_btn.clicked.connect(lambda: self.parent.sound_manager.stop_all_sounds())
        stop_btn.setToolTip("Detiene cualquier sonido en reproducción")
        stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
                border: 2px solid #d32f2f;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        
        stop_layout.addStretch()
        stop_layout.addWidget(stop_btn)
        stop_layout.addStretch()
        
        # Botón cerrar
        close_btn = QPushButton("✔️ Cerrar")
        close_btn.clicked.connect(test_dialog.accept)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #45a049;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        # Agregar todo al layout
        layout.addWidget(info_label)
        layout.addWidget(status_label)
        layout.addLayout(button_layout)
        layout.addLayout(stop_layout)
        layout.addStretch()
        layout.addWidget(close_btn)
        
        test_dialog.setLayout(layout)
        
        # Guardar referencia al diálogo para poder cerrarlo desde fuera
        self.test_dialog = test_dialog
        
        # Mostrar el diálogo
        test_dialog.exec()
    
    def _on_test_dialog_closed(self):
        """Se llama cuando se cierra el diálogo de prueba"""
        print("[SettingsDialog] Diálogo de prueba cerrado, deteniendo sonidos...")
        # Detener todos los sonidos cuando se cierra el diálogo
        self.parent.sound_manager.stop_all_sounds()
        # Limpiar referencia
        self.test_dialog = None
        
    def load_current_settings(self):
        """Carga la configuración actual - AHORA SÍ los widgets existen"""
        # Cargar desde QSettings
        settings = QSettings("PomodoroApp", "Config")
        
        self.work_spinbox.setValue(settings.value("work_time", 25, type=int))
        self.rest_spinbox.setValue(settings.value("rest_time", 5, type=int))
        self.long_break_spinbox.setValue(settings.value("long_break_time", 15, type=int))
        self.long_break_cycles.setValue(settings.value("long_break_cycles", 4, type=int))
        
        self.notify_checkbox.setChecked(settings.value("show_notifications", True, type=bool))
        self.auto_start_checkbox.setChecked(settings.value("auto_start", True, type=bool))
        
        # Cargar nuevas configuraciones (con valores por defecto)
        self.confirm_checkbox.setChecked(settings.value("ask_confirmation", True, type=bool))
        self.sound_repeat_checkbox.setChecked(settings.value("repeat_sound", True, type=bool))
        
        # Actualizar etiqueta de estado de sonidos
        work_sound = settings.value("work_sound", "")
        rest_sound = settings.value("rest_sound", "")
        
        if work_sound or rest_sound:
            self.sound_status_label.setText("Sonidos personalizados configurados")
        else:
            self.sound_status_label.setText("Usando sonidos por defecto del sistema")
        
    def select_sound(self, sound_type):
        """Abre diálogo para seleccionar sonido"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Seleccionar sonido de {sound_type}", 
            "", "Archivos de audio (*.wav *.mp3 *.ogg *.flac)"
        )
        
        if file_path:
            if sound_type == "work":
                self.parent.sound_manager.set_work_sound(file_path)
                sound_name = "trabajo"
            else:
                self.parent.sound_manager.set_rest_sound(file_path)
                sound_name = "descanso"
                
            self.sound_status_label.setText(f"Sonido de {sound_name} actualizado: {os.path.basename(file_path)}")
            
    def save_settings(self):
        """Guarda los ajustes configurados"""
        settings = QSettings("PomodoroApp", "Config")
        
        # Guardar tiempos
        settings.setValue("work_time", self.work_spinbox.value())
        settings.setValue("rest_time", self.rest_spinbox.value())
        settings.setValue("long_break_time", self.long_break_spinbox.value())
        settings.setValue("long_break_cycles", self.long_break_cycles.value())
        
        # Guardar preferencias
        settings.setValue("show_notifications", self.notify_checkbox.isChecked())
        settings.setValue("auto_start", self.auto_start_checkbox.isChecked())
        
        # Guardar nuevas configuraciones
        settings.setValue("ask_confirmation", self.confirm_checkbox.isChecked())
        settings.setValue("repeat_sound", self.sound_repeat_checkbox.isChecked())
        
        # Actualizar tiempos en la lógica
        self.parent.timer_logic.work_time = self.work_spinbox.value() * 60
        self.parent.timer_logic.rest_time = self.rest_spinbox.value() * 60
        
        # Si está en estado IDLE, actualizar el tiempo mostrado
        if self.parent.timer_logic.state == "IDLE":
            self.parent.timer_logic.current_time = self.parent.timer_logic.work_time
            self.parent.update_display()
            
        self.accept()
            
    def reset_statistics(self):
        """Resetea todas las estadísticas"""
        reply = QMessageBox.question(
            self, "Resetear Estadísticas",
            "¿Estás seguro de que quieres resetear TODAS las estadísticas?\n"
            "Esta acción eliminará todos los datos históricos y no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.parent.stats_manager.reset_all_stats()
            QMessageBox.information(self, "Reset Exitoso", 
                                  "Todas las estadísticas han sido reseteadas.")
            
    def reset_settings(self):
        """Resetea la configuración a valores por defecto"""
        reply = QMessageBox.question(
            self, "Resetear Configuración",
            "¿Estás seguro de que quieres restaurar la configuración por defecto?\n"
            "Tiempos: 25/5 minutos\n"
            "Sonidos: Por defecto\n"
            "Notificaciones: Activadas\n"
            "Confirmaciones: Activadas\n\n"
            "Esta acción no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            settings = QSettings("PomodoroApp", "Config")
            settings.clear()
            
            # Resetear sonidos
            self.parent.sound_manager.set_work_sound("")
            self.parent.sound_manager.set_rest_sound("")
            
            # Recargar configuración
            self.load_current_settings()
            
            QMessageBox.information(self, "Reset Exitoso", 
                                  "Configuración restaurada a valores por defecto.")
    
    def closeEvent(self, event):
        """Maneja el cierre del diálogo de configuración"""
        # Si hay diálogo de prueba abierto, cerrarlo primero
        if hasattr(self, 'test_dialog') and self.test_dialog:
            self.test_dialog.reject()  # Esto activará _on_test_dialog_closed
        
        # Asegurar que todos los sonidos estén detenidos
        self.parent.sound_manager.stop_all_sounds()
        
        super().closeEvent(event)