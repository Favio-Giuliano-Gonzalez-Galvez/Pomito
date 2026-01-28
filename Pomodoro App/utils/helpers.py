import os


def create_sound_files():
    """Crea archivos de sonido por defecto si no existen"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(base_dir)  # Subir un nivel
    sounds_dir = os.path.join(base_dir, "sounds")
    
    # Crear directorio de sonidos si no existe
    if not os.path.exists(sounds_dir):
        os.makedirs(sounds_dir)
        print(f"Directorio 'sounds' creado en: {sounds_dir}")
        print("Puedes agregar tus propios archivos .wav allí.")
        print("Nombres esperados: work_alarm.wav y rest_alarm.wav")