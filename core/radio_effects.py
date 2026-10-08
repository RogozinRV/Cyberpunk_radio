import numpy as np
from scipy import signal

class RadioEffects:
    """Генерация радио-эффектов: статика, шум, помехи"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        
    def generate_static(self, duration, volume=0.1):
        """Генерация белого шума (статика)"""
        samples = int(duration * self.sample_rate)
        static = np.random.uniform(-1, 1, samples)
        # Фильтруем для более реалистичного радио-шума
        b, a = signal.butter(2, [100/(self.sample_rate/2), 5000/(self.sample_rate/2)], btype='band')
        static = signal.filtfilt(b, a, static)
        return static * volume
    
    def generate_tuning_noise(self, duration, frequency=60):
        """Шум при настройке (низкочастотный гул)"""
        t = np.linspace(0, duration, int(duration * self.sample_rate))
        noise = np.sin(2 * np.pi * frequency * t) * 0.3
        noise += np.random.uniform(-0.1, 0.1, len(t))
        return noise
    
    def apply_radio_filter(self, audio_data, quality=0.8):
        """
        Применяет радио-фильтр (ограничивает частоты)
        quality: 0.0 (плохое качество) до 1.0 (идеальное)
        """
        if quality >= 1.0:
            return audio_data
            
        # Чем хуже качество, тем уже диапазон частот
        low_freq = 200 + (1 - quality) * 300
        high_freq = 8000 - (1 - quality) * 3000
        
        b, a = signal.butter(3, [low_freq/(self.sample_rate/2), high_freq/(self.sample_rate/2)], btype='band')
        return signal.filtfilt(b, a, audio_data)
    
    def mix_with_static(self, audio, static_ratio=0.1):
        """Добавляет статику к аудиосигналу"""
        static = self.generate_static(len(audio)/self.sample_rate, volume=static_ratio)
        # Обрезаем до одинаковой длины
        min_len = min(len(audio), len(static))
        return audio[:min_len] + static[:min_len]