from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from core.timer_logic import TimerLogic
from core.sound_manager import SoundManager
from core.stats_manager import StatisticsManager
from ui.settings_dialog import SettingsDialog
from ui.stats_dialog import StatisticsDialog
import os


class PomodoroApp(QMainWindow):
    """Clase principal de la aplicación Pomodoro"""
    
    def __init__(self):
        super().__init__()
        self.settings = QSettings("PomodoroApp", "Config")
        self.timer_logic = TimerLogic()
        self.sound_manager = SoundManager()
        
        # DEBUG: Verificar rutas de sonido
        print("=== DEBUG SONIDOS ===")
        print(f"Ruta work: {self.sound_manager.work_sound_path}")
        print(f"Ruta rest: {self.sound_manager.rest_sound_path}")
        print(f"Work existe: {os.path.exists(self.sound_manager.work_sound_path) if self.sound_manager.work_sound_path else 'None'}")
        print(f"Rest existe: {os.path.exists(self.sound_manager.rest_sound_path) if self.sound_manager.rest_sound_path else 'None'}")
        print("=====================")
        
        self.stats_manager = StatisticsManager()
        self.waiting_for_confirmation = False
        self.next_state = None
        self.init_ui()
        self.init_timer()
        self.load_settings()
        
    def init_ui(self):
        """Inicializa la interfaz de usuario"""
        self.setWindowTitle("🍅 Pomodoro Timer")
        self.setFixedSize(500, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(25, 25, 25, 25)
        
        # Título de la aplicación
        title_label = QLabel("🍅 TÉCNICA POMODORO")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #d63031;
                margin-bottom: 10px;
            }
        """)
        
        # Estado actual
        self.state_label = QLabel(self.timer_logic.get_state_text())
        self.state_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.state_label.setStyleSheet("""
            QLabel {
                font-size: 22px;
                font-weight: bold;
                padding: 12px;
                border: 2px solid #333;
                border-radius: 10px;
                background-color: #f8f9fa;
            }
        """)
        
        # Display del temporizador
        self.time_display = QLabel(self.timer_logic.format_time())
        self.time_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_display_style()
        
        # Información de sesión
        info_layout = QHBoxLayout()
        
        self.cycles_label = QLabel("Ciclos: 0")
        self.cycles_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.session_label = QLabel("Sesión: 0 min")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info_layout.addWidget(self.cycles_label)
        info_layout.addWidget(self.session_label)
        
        # Botones de control
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
    
        # Botón Iniciar/Pausar con icono
        self.start_pause_btn = QPushButton()
        self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.start_pause_btn.setToolTip("Iniciar/Pausar temporizador")
        self.start_pause_btn.clicked.connect(self.toggle_timer)
        self.start_pause_btn.setFixedSize(60, 60)
        self.start_pause_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                background-color: #4CAF50;
                color: white;
                border-radius: 30px;
                border: 2px solid #45a049;
            }
            QPushButton:hover {
                background-color: #45a049;
                border-color: #3d8b40;
            }
        """)
        
        # Botón Reiniciar con icono
        self.reset_btn = QPushButton()
        self.reset_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        self.reset_btn.setToolTip("Reiniciar temporizador")
        self.reset_btn.clicked.connect(self.reset_timer)
        self.reset_btn.setFixedSize(60, 60)
        self.reset_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                background-color: #f44336;
                color: white;
                border-radius: 30px;
                border: 2px solid #da190b;
            }
            QPushButton:hover {
                background-color: #da190b;
                border-color: #b7150a;
            }
        """)

        # Botón de Reset rápido (opcional - pequeño)
        quick_reset_btn = QPushButton()
        quick_reset_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        quick_reset_btn.setToolTip("Reset rápido (mantén Shift)")
        quick_reset_btn.setFixedSize(40, 40)
        quick_reset_btn.clicked.connect(self.quick_reset)
        quick_reset_btn.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                background-color: #9e9e9e;
                color: white;
                border-radius: 20px;
                border: 2px solid #757575;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        
        # Añadir este botón al layout
        # button_layout.addWidget(quick_reset_btn)  # Descomenta si quieres este botón
        

        
        # Botón Configuración con icono
        self.settings_btn = QPushButton()
        self.settings_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        self.settings_btn.setToolTip("Configuración")
        self.settings_btn.clicked.connect(self.open_settings)
        self.settings_btn.setFixedSize(60, 60)
        self.settings_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                background-color: #008CBA;
                color: white;
                border-radius: 30px;
                border: 2px solid #007399;
            }
            QPushButton:hover {
                background-color: #007399;
                border-color: #005b7f;
            }
        """)
        
        # Botón Estadísticas con icono
        self.stats_btn = QPushButton()
        self.stats_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))
        self.stats_btn.setToolTip("Ver estadísticas")
        self.stats_btn.clicked.connect(self.open_statistics)
        self.stats_btn.setFixedSize(60, 60)
        self.stats_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                background-color: #9C27B0;
                color: white;
                border-radius: 30px;
                border: 2px solid #7B1FA2;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
                border-color: #6A1B9A;
            }
        """)
        
        button_layout.addStretch()
        button_layout.addWidget(self.start_pause_btn)
        button_layout.addWidget(self.reset_btn)
        button_layout.addWidget(self.settings_btn)
        button_layout.addWidget(self.stats_btn)
        button_layout.addStretch()
        
        # Barra de progreso (opcional)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        
        # Agregar todo al layout principal
        main_layout.addWidget(title_label)
        main_layout.addWidget(self.state_label, 1)
        main_layout.addWidget(self.time_display, 2)
        main_layout.addLayout(info_layout)
        main_layout.addWidget(self.progress_bar)
        main_layout.addLayout(button_layout, 1)
        main_layout.addStretch()
        
        central_widget.setLayout(main_layout)

     # Y solo este método:
 
    def update_display_style(self):
        """Actualiza el estilo del display según el estado"""
        base_style = """
            QLabel {
                font-size: 72px;
                font-weight: bold;
                font-family: 'Courier New', monospace;
                padding: 30px;
                border-radius: 20px;
                border: 4px solid;
            }
        """
        
        if self.timer_logic.state in ["WORKING", "PAUSED_WORK"]:
            style = base_style + """
                background-color: #ffebee;
                border-color: #d63031;
                color: #c62828;
            """
        elif self.timer_logic.state in ["RESTING", "PAUSED_REST"]:
            style = base_style + """
                background-color: #e8f5e9;
                border-color: #2e7d32;
                color: #388e3c;
            """
        else:
            style = base_style + """
                background-color: #f5f5f5;
                border-color: #616161;
                color: #424242;
            """
            
        self.time_display.setStyleSheet(style)
        
    def init_timer(self):
        """Inicializa el temporizador de Qt"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        self.timer.setInterval(1000)  # Actualizar cada segundo
        
    def load_settings(self):
        """Carga la configuración guardada"""
        self.timer_logic.work_time = self.settings.value("work_time", 25, type=int) * 60
        self.timer_logic.rest_time = self.settings.value("rest_time", 5, type=int) * 60
        self.timer_logic.current_time = self.timer_logic.work_time
        self.update_display()
        
    def toggle_timer(self):
        """Alterna entre iniciar y pausar el temporizador"""
        # Si estamos esperando confirmación, no permitir pausar/iniciar
        if self.waiting_for_confirmation:
            QMessageBox.information(self, "Confirmación pendiente",
                                  "Por favor, responde la notificación primero.")
            return
        
        if self.timer_logic.state == "IDLE":
            # Iniciar nuevo ciclo de trabajo
            self.timer_logic.start_work()
            self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause))
            self.timer.start()
            self.update_display()
            self.stats_manager.add_session()
        elif self.timer_logic.state in ["WORKING", "RESTING"]:
            # Pausar
            self.timer_logic.toggle_pause()
            self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
            self.timer.stop()
            self.update_display()
        elif self.timer_logic.state in ["PAUSED_WORK", "PAUSED_REST"]:
            # Continuar
            self.timer_logic.toggle_pause()
            self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause))
            self.timer.start()
            self.update_display()
            
    def reset_timer(self):
        """Reinicia el temporizador"""
        # Detener sonidos si están sonando
        if self.waiting_for_confirmation:
            self.sound_manager.stop_repeating()
            self.waiting_for_confirmation = False
            self.next_state = None
            
        self.timer_logic.reset()
        self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.timer.stop()
        self.update_display()
        
    def update_timer(self):
        """Actualiza el temporizador CON DEBUG"""
        time_ended = self.timer_logic.tick()
        
        # Actualizar barra de progreso
        if self.timer_logic.state == "WORKING":
            progress = 100 - (self.timer_logic.current_time / self.timer_logic.work_time * 100)
            self.progress_bar.setValue(int(progress))
            self.progress_bar.setStyleSheet("QProgressBar::chunk { background-color: #d63031; }")
        elif self.timer_logic.state == "RESTING":
            progress = 100 - (self.timer_logic.current_time / self.timer_logic.rest_time * 100)
            self.progress_bar.setValue(int(progress))
            self.progress_bar.setStyleSheet("QProgressBar::chunk { background-color: #2e7d32; }")
        

        if time_ended and not self.waiting_for_confirmation:
            if self.timer_logic.current_time <= 0:
                if self.timer_logic.state == "WORKING":
                    self.prepare_state_change("RESTING", 
                                             "¡Tiempo de descanso!", 
                                             "Has completado un ciclo de trabajo. ¿Listo para descansar?")
                elif self.timer_logic.state == "RESTING":
                    self.prepare_state_change("WORKING", 
                                             "¡Volver al trabajo!", 
                                             "El descanso ha terminado. ¿Listo para trabajar?")
        
        self.update_display()

    def test_sounds_now(self):
        """Prueba los sonidos inmediatamente"""
        self.sound_manager.play_work_sound(repeat=False)
        QTimer.singleShot(2000, lambda: self.sound_manager.play_rest_sound(repeat=False))
    
    def prepare_state_change(self, next_state, title, message):
        """Versión FORZADA - siempre sonido correcto"""
        
        # Pausar temporizador
        if self.timer_logic.state in ["WORKING", "RESTING"]:
            self.timer_logic.toggle_pause()
            self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
            self.timer.stop()
        
        # Establecer flags
        self.next_state = next_state
        self.waiting_for_confirmation = True
        
        # 🔥 FORZAR SONIDO CORRECTO BASADO EN ESTADO ACTUAL 🔥
        print(f"\n[FORZADO] Estado actual del temporizador: {self.timer_logic.state}")
        print(f"[FORZADO] Próximo estado: {next_state}")
        
        # LÓGICA CORREGIDA:
        # - Si estado ACTUAL es WORKING → terminó trabajo → sonido TRABAJO
        # - Si estado ACTUAL es RESTING → terminó descanso → sonido DESCANSO
        
        if self.timer_logic.state == "WORKING":
            print("[FORZADO] ⏰ Terminó TRABAJO → Sonido de TRABAJO")
            self.sound_manager.play_work_sound(repeat=True)
        elif self.timer_logic.state == "RESTING":
            print("[FORZADO] ⏰ Terminó DESCANSO → Sonido de DESCANSO")
            self.sound_manager.play_rest_sound(repeat=True)
        else:
            print(f"[FORZADO] ❌ Estado inesperado: {self.timer_logic.state}")
            # Fallback basado en next_state
            if next_state == "RESTING":
                self.sound_manager.play_work_sound(repeat=True)
            else:
                self.sound_manager.play_rest_sound(repeat=True)
        
        # Mostrar diálogo
        self.show_confirmation_dialog(title, message)
    

    def change_state_directly(self, next_state):
        """Cambia de estado directamente sin confirmación"""
        if next_state == "RESTING":
            # Terminó trabajo, iniciar descanso
            self.timer_logic.start_rest()
            self.timer_logic.cycles_completed += 1
            self.stats_manager.add_cycle()
            
            # Añadir tiempo de trabajo a estadísticas
            work_minutes = self.timer_logic.work_time / 60
            self.stats_manager.add_work_time(work_minutes)
            
            # Actualizar el contador
            total_cycles = self.stats_manager.all_stats.get("total_cycles", 0)
            self.cycles_label.setText(f"Ciclos hoy: {self.timer_logic.cycles_completed} | Total: {total_cycles}")
            
            # Reproducir sonido una vez
            self.sound_manager.play_work_sound(repeat=False)
        else:  # WORKING
            # Terminó descanso, iniciar trabajo
            self.timer_logic.start_work()
            # Reproducir sonido una vez
            self.sound_manager.play_rest_sound(repeat=False)
        
        # Actualizar interfaz
        self.update_display()

    def show_confirmation_dialog(self, title, message):
        """Muestra un diálogo de confirmación con diseño bonito"""
        # Cerrar cualquier diálogo anterior
        if hasattr(self, 'confirm_dialog') and self.confirm_dialog:
            try:
                self.confirm_dialog.close()
            except:
                pass
        
        # Crear nuevo diálogo
        self.confirm_dialog = QMessageBox(self)
        self.confirm_dialog.setWindowTitle(title)
        self.confirm_dialog.setText(message)
        self.confirm_dialog.setIcon(QMessageBox.Icon.Information)
        
        # Configurar para que aparezca al frente
        self.confirm_dialog.setWindowFlags(
            self.confirm_dialog.windowFlags() | 
            Qt.WindowType.WindowStaysOnTopHint
        )
        
        # Hacerlo modal
        self.confirm_dialog.setModal(True)
        
        # Botón personalizado CON ESTILO
        self.confirm_dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
        ok_button = self.confirm_dialog.button(QMessageBox.StandardButton.Ok)
        ok_button.setText("¡Listo! Continuar")
        
        # Estilo profesional para el botón
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 14px;
                border: none;
                min-width: 120px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #45a049;
                border: 2px solid #3d8b40;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        
        # También dar estilo al diálogo completo
        self.confirm_dialog.setStyleSheet("""
            QMessageBox {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', sans-serif;
            }
            QMessageBox QLabel {
                font-size: 14px;
                color: #333;
                padding: 15px;
            }
            QMessageBox QLabel#qt_msgbox_label {
                font-size: 15px;
                font-weight: 500;
                line-height: 1.4;
            }
        """)
        
        # Conectar señal
        self.confirm_dialog.finished.connect(self.on_confirmation_dialog_closed)
        
        # Mostrar y forzar al frente
        self.confirm_dialog.show()
        self.confirm_dialog.raise_()
        self.confirm_dialog.activateWindow()
    
    def on_confirmation_dialog_closed(self, result):
        """Procesa el cierre del diálogo"""
        # Detener sonido
        self.sound_manager.stop_repeating()
        
        # Guardar estado antes de resetear
        next_state_to_use = self.next_state
        
        # Resetear flags
        self.waiting_for_confirmation = False
        self.next_state = None
        
        # Cambiar estado
        if next_state_to_use == "RESTING":
            self.timer_logic.start_rest()
            self.timer_logic.cycles_completed += 1
            self.stats_manager.add_cycle()
            
            work_minutes = self.timer_logic.work_time / 60
            self.stats_manager.add_work_time(work_minutes)
            
            total_cycles = self.stats_manager.all_stats.get("total_cycles", 0)
            self.cycles_label.setText(f"Ciclos hoy: {self.timer_logic.cycles_completed} | Total: {total_cycles}")
        else:
            self.timer_logic.start_work()
        
        # Reanudar
        self.start_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause))
        self.timer.start()
        self.update_display()
        
        # Limpiar referencia
        self.confirm_dialog = None

    def update_display(self):
        """Actualiza la interfaz de usuario"""
        # Actualizar tiempo
        self.time_display.setText(self.timer_logic.format_time())
        
        # Actualizar estado
        self.state_label.setText(self.timer_logic.get_state_text())
        
        # Actualizar estilo
        self.update_display_style()
        
        # Actualizar estadísticas
        self.stats_manager.save_today_stats()
            
    def open_settings(self):
        """Abre el diálogo de configuración"""
        dialog = SettingsDialog(self)
        if dialog.exec():
            # Recargar configuración si se guardaron cambios
            self.load_settings()
        
    def open_statistics(self):
        """Abre el diálogo de estadísticas"""
        dialog = StatisticsDialog(self)
        dialog.exec()
        
    def show_notification(self, title, message):
        """Muestra una notificación del sistema"""
        if self.settings.value("show_notifications", True, type=bool):
            # Intentar usar notificaciones del sistema si están disponibles
            try:
                # Para macOS/Linux
                if hasattr(QSystemTrayIcon, 'showMessage'):
                    if not hasattr(self, 'tray_icon'):
                        self.tray_icon = QSystemTrayIcon(self)
                        self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
                    
                    self.tray_icon.showMessage(title, message, 
                                             QSystemTrayIcon.MessageIcon.Information, 
                                             3000)
                    return
            except:
                pass
            
            # Fallback a QMessageBox
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle(title)
            msg_box.setText(message)
            msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg_box.exec()
            

    def quick_reset(self):
        """Reset rápido con confirmación"""
        # Verificar si se presiona Shift para resetear estadísticas
        modifiers = QApplication.keyboardModifiers()
        
        if modifiers == Qt.KeyboardModifier.ShiftModifier:
            # Shift + click = resetear estadísticas
            reply = QMessageBox.question(
                self, "Resetear Estadísticas",
                "¿Resetear estadísticas de hoy?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.stats_manager.reset_today_stats()
                self.cycles_label.setText("Ciclos: 0")
                QMessageBox.information(self, "Reset Exitoso", 
                                      "Estadísticas de hoy reseteadas.")
        else:
            # Click normal = resetear temporizador (ya existe)
            self.reset_timer()

    def changeEvent(self, event):
        """Maneja cambios en el estado de la ventana"""
        if event.type() == QEvent.Type.WindowStateChange:
            if self.windowState() & Qt.WindowState.WindowMinimized:
                # La ventana se minimizó
                print("Ventana minimizada")
                if self.waiting_for_confirmation:
                    # Si hay confirmación pendiente, forzar que aparezca
                    self.bring_to_front()
        
        super().changeEvent(event)
    
    def bring_to_front(self):
        """Trae la ventana al frente"""
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
        self.show()
        self.raise_()
        self.activateWindow()
        
        # Si hay diálogo de confirmación, traerlo también al frente
        if hasattr(self, 'confirm_dialog') and self.confirm_dialog:
            self.confirm_dialog.raise_()
            self.confirm_dialog.activateWindow()