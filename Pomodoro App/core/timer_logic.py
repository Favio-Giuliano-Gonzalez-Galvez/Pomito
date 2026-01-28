from datetime import datetime


class TimerLogic:
    """Clase para manejar la lógica del temporizador"""
    
    def __init__(self):
        self.work_time = 25 * 60  # 25 minutos en segundos
        self.rest_time = 5 * 60   # 5 minutos en segundos
        self.current_time = self.work_time
        self.state = "IDLE"  # IDLE, WORKING, RESTING, PAUSED
        self.cycles_completed = 0
        self.total_work_time = 0  # En segundos
        self.session_start_time = None
        
    def start_work(self):
        """Inicia el periodo de trabajo"""
        self.state = "WORKING"
        self.current_time = self.work_time
        self.session_start_time = datetime.now()
        
    def start_rest(self):
        """Inicia el periodo de descanso"""
        self.state = "RESTING"
        self.current_time = self.rest_time
        
    def toggle_pause(self):
        """Alterna entre pausa y continuar"""
        if self.state == "WORKING":
            self.state = "PAUSED_WORK"
        elif self.state == "RESTING":
            self.state = "PAUSED_REST"
        elif self.state == "PAUSED_WORK":
            self.state = "WORKING"
        elif self.state == "PAUSED_REST":
            self.state = "RESTING"
            
    def reset(self):
        """Reinicia el temporizador"""
        self.state = "IDLE"
        self.current_time = self.work_time
        self.session_start_time = None
        
    def tick(self):
        """Reduce el tiempo en 1 segundo"""
        if self.state in ["WORKING", "RESTING"]:
            self.current_time -= 1
            
            # Registrar tiempo trabajado
            if self.state == "WORKING":
                self.total_work_time += 1
                
            if self.current_time <= 0:
                return True  # Indica que el tiempo se acabó
        return False
        
    def format_time(self):
        """Formatea el tiempo en MM:SS"""
        minutes = self.current_time // 60
        seconds = self.current_time % 60
        return f"{minutes:02d}:{seconds:02d}"
        
    def get_state_text(self):
        """Obtiene el texto del estado actual"""
        if self.state in ["WORKING", "PAUSED_WORK"]:
            return "TRABAJO"
        elif self.state in ["RESTING", "PAUSED_REST"]:
            return "DESCANSO"
        else:
            return "LISTO"
            
    def get_session_duration(self):
        """Obtiene la duración de la sesión actual en minutos"""
        if self.session_start_time:
            duration = datetime.now() - self.session_start_time
            return duration.total_seconds() / 60
        return 0