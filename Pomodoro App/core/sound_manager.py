import os
from PyQt6.QtCore import QSettings, QUrl, QTimer
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtWidgets import QApplication


class SoundManager:
    """Gestor de sonidos SIN señales problemáticas"""
    
    def __init__(self):
        self.settings = QSettings("PomodoroApp", "Config")
        
        # Crear objetos de sonido
        self.work_sound = QSoundEffect()
        self.rest_sound = QSoundEffect()
        
        # Configurar volumen
        self.work_sound.setVolume(1.0)
        self.rest_sound.setVolume(1.0)
        
        # Obtener rutas
        self.work_sound_path = self._find_sound("work")
        self.rest_sound_path = self._find_sound("rest")
        
        # Cargar sonidos
        self.load_sounds()
        
        # NO usar señales playingChanged - usar timer simple
        self.repeat_timer = QTimer()
        self.repeat_timer.timeout.connect(self._play_current_sound_again)
        
        # Estado
        self.current_sound_type = None
        self.repeating = False
        self.repeat_count = 0
        self.max_repeats = 10
        self.repeat_interval = 4000  # 4 segundos
        
    
    def _find_sound(self, sound_type):
        """Busca archivo de sonido"""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(base_dir)
        sounds_dir = os.path.join(base_dir, "sounds")
        
        for ext in ['.wav', '.mp3', '.ogg']:
            path = os.path.join(sounds_dir, f"{sound_type}_alarm{ext}")
            if os.path.exists(path):
                print(f"[SoundManager] Encontrado {sound_type}: {os.path.basename(path)}")
                return path
        return None
    
    def load_sounds(self):
        """Carga los sonidos"""
        if self.work_sound_path:
            try:
                self.work_sound.setSource(QUrl.fromLocalFile(self.work_sound_path))
            except Exception as e:
                print(f"[SoundManager] Error cargando work: {e}")
                self.work_sound_path = None
        
        if self.rest_sound_path:
            try:
                self.rest_sound.setSource(QUrl.fromLocalFile(self.rest_sound_path))
            except Exception as e:
                print(f"[SoundManager] Error cargando rest: {e}")
                self.rest_sound_path = None
    
    def play_work_sound(self, repeat=False):
        """Reproduce sonido de trabajo FORZOSAMENTE"""
        print(f"\n{'='*50}")
        print("[SoundManager] 🔔 FORZANDO SONIDO DE TRABAJO")
        print(f"{'='*50}")
        
        # Siempre establecer el tipo de sonido
        self.current_sound_type = "work"
        
        # Forzar reproducción inmediata
        self._force_play_work()
        
        # Configurar repetición si es necesario
        if repeat:
            self.repeating = True
            self.repeat_count = 1
            self.repeat_timer.start(self.repeat_interval)
            print(f"[SoundManager] Modo repetición ACTIVADO")
        else:
            self.repeating = False
            self.repeat_timer.stop()

    def _force_play_work(self):
        """Fuerza la reproducción del sonido de trabajo"""
        print("[SoundManager] _force_play_work() - Iniciando...")
        
        # Método 1: Intentar con QSoundEffect primero
        if self.work_sound_path:
            print(f"[SoundManager] Intentando reproducir archivo: {os.path.basename(self.work_sound_path)}")
            
            # Reiniciar el efecto de sonido
            self.work_sound.stop()
            
            # Crear NUEVO efecto de sonido (a veces el anterior se corrompe)
            try:
                new_sound = QSoundEffect()
                new_sound.setVolume(1.0)
                new_sound.setSource(QUrl.fromLocalFile(self.work_sound_path))
                
                # Esperar a que cargue
                QTimer.singleShot(100, lambda: self._play_with_new_sound(new_sound, "work"))
                return
            except Exception as e:
                print(f"[SoundManager] Error con nuevo sound effect: {e}")
        
        # Método 2: Usar beep del sistema como fallback
        print("[SoundManager] Usando beep del sistema para trabajo")
        self._play_system_beep(high_pitch=True)
    
    def _force_play_rest(self):
        """Fuerza la reproducción del sonido de descanso"""
        print("[SoundManager] _force_play_rest() - Iniciando...")
        
        # Método 1: Intentar con QSoundEffect primero
        if self.rest_sound_path:
            print(f"[SoundManager] Intentando reproducir archivo: {os.path.basename(self.rest_sound_path)}")
            
            # Reiniciar el efecto de sonido
            self.rest_sound.stop()
            
            # Crear NUEVO efecto de sonido
            try:
                new_sound = QSoundEffect()
                new_sound.setVolume(1.0)
                new_sound.setSource(QUrl.fromLocalFile(self.rest_sound_path))
                
                # Esperar a que cargue
                QTimer.singleShot(100, lambda: self._play_with_new_sound(new_sound, "rest"))
                return
            except Exception as e:
                print(f"[SoundManager] Error con nuevo sound effect: {e}")
        
        # Método 2: Usar beep del sistema como fallback
        print("[SoundManager] Usando beep del sistema para descanso")
        self._play_system_beep(high_pitch=False)
    
    def _play_with_new_sound(self, sound_effect, sound_type):
        """Reproduce con un nuevo efecto de sonido"""
        try:
            if sound_effect.status() == QSoundEffect.Status.Ready:
                print(f"[SoundManager] Nuevo sound effect listo, reproduciendo...")
                sound_effect.play()
                
                # Reemplazar el sonido principal si funciona
                if sound_type == "work":
                    self.work_sound = sound_effect
                else:
                    self.rest_sound = sound_effect
            else:
                print(f"[SoundManager] Nuevo sound effect no está listo")
                self._play_system_beep(sound_type == "work")
        except Exception as e:
            print(f"[SoundManager] Error reproduciendo nuevo effect: {e}")
            self._play_system_beep(sound_type == "work")
    
    def _play_system_beep(self, high_pitch=True):
        """Reproduce beep del sistema con diferentes tonos"""
        # Forzar beep del sistema
        QApplication.beep()
        
        # En Windows, podemos usar winsound para tonos diferentes
        try:
            import winsound
            if high_pitch:
                winsound.Beep(880, 500)  # Tonos agudo para trabajo
            else:
                winsound.Beep(440, 500)   # Tonos grave para descanso
        except:
            # Si no hay winsound, solo QApplication.beep()
            pass
    
    def play_rest_sound(self, repeat=False):
        """Reproduce sonido de descanso FORZOSAMENTE"""
        print(f"\n{'='*50}")
        print("[SoundManager] 🔕 FORZANDO SONIDO DE DESCANSO")
        print(f"{'='*50}")
        
        # Siempre establecer el tipo de sonido
        self.current_sound_type = "rest"
        
        # Forzar reproducción inmediata
        self._force_play_rest()
        
        # Configurar repetición si es necesario
        if repeat:
            self.repeating = True
            self.repeat_count = 1
            self.repeat_timer.start(self.repeat_interval)
            print(f"[SoundManager] Modo repetición ACTIVADO")
        else:
            self.repeating = False
            self.repeat_timer.stop()
    
    def _play_work_once(self):
        """Reproduce sonido de trabajo una vez"""
        print("[SoundManager] Reproduciendo work...")
        
        # Detener todo primero
        self.work_sound.stop()
        self.rest_sound.stop()
        
        # Pequeña pausa
        QTimer.singleShot(50, self._actually_play_work)
    
    def _actually_play_work(self):
        """Reproduce después de pausa"""
        if self.work_sound_path and self.work_sound.status() == QSoundEffect.Status.Ready:
            self.work_sound.play()
        else:
            QApplication.beep()
    
    def _play_rest_once(self):
        """Reproduce sonido de descanso una vez"""
        print("[SoundManager] Reproduciendo rest...")
        
        # Detener todo primero
        self.work_sound.stop()
        self.rest_sound.stop()
        
        # Pequeña pausa
        QTimer.singleShot(50, self._actually_play_rest)
    
    def _actually_play_rest(self):
        """Reproduce después de pausa"""
        if self.rest_sound_path and self.rest_sound.status() == QSoundEffect.Status.Ready:
            self.rest_sound.play()
        else:
            QApplication.beep()
    
    def _play_current_sound_again(self):
        """Repite el sonido actual"""
        if not self.repeating or not self.current_sound_type:
            return
        
        self.repeat_count += 1
        print(f"[SoundManager] Repetición {self.repeat_count}/{self.max_repeats}")
        
        if self.repeat_count >= self.max_repeats:
            self.stop_repeating()
            return
        
        if self.current_sound_type == "work":
            self._play_work_once()
        else:
            self._play_rest_once()
        
        # Reprogramar timer
        self.repeat_timer.start(self.repeat_interval)
    
    def stop_repeating(self):
        """Detiene repetición"""
        print("[SoundManager] Deteniendo repetición")
        self.repeating = False
        self.current_sound_type = None
        self.repeat_count = 0
        self.repeat_timer.stop()
        self.work_sound.stop()
        self.rest_sound.stop()
    
    def test_work_sound(self):
        """Prueba sonido trabajo"""
        self.play_work_sound(repeat=False)
    
    def test_rest_sound(self):
        """Prueba sonido descanso"""
        self.play_rest_sound(repeat=False)
    
    def set_work_sound(self, file_path):
        """Configura sonido trabajo"""
        self.work_sound_path = file_path
        self.work_sound.setSource(QUrl.fromLocalFile(file_path))
        self.settings.setValue("work_sound", file_path)
    
    def set_rest_sound(self, file_path):
        """Configura sonido descanso"""
        self.rest_sound_path = file_path
        self.rest_sound.setSource(QUrl.fromLocalFile(file_path))
        self.settings.setValue("rest_sound", file_path)
    
    def save_settings(self):
        """Guarda configuración"""
        self.settings.sync()

    def stop_all_sounds(self):
        """Detiene TODOS los sonidos inmediatamente"""
        print("[SoundManager] Deteniendo todos los sonidos...")
        
        # Detener repetición si está activa
        self.stop_repeating()
        
        # Detener efectos de sonido
        self.work_sound.stop()
        self.rest_sound.stop()
        
        # También detener cualquier timer activo
        if hasattr(self, 'repeat_timer') and self.repeat_timer.isActive():
            self.repeat_timer.stop()
    
    def play_work_sound_once(self):
        """Reproduce sonido de trabajo UNA vez, deteniendo otros"""
        print("[SoundManager] Reproduciendo work sound (una vez)")
        self.stop_all_sounds()  # Detener todo primero
        self.play_work_sound(repeat=False)
    
    def play_rest_sound_once(self):
        """Reproduce sonido de descanso UNA vez, deteniendo otros"""
        print("[SoundManager] Reproduciendo rest sound (una vez)")
        self.stop_all_sounds()  # Detener todo primero
        self.play_rest_sound(repeat=False)