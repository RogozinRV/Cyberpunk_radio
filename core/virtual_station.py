import threading
import time
import pygame
from pathlib import Path
from typing import Optional, Callable
from PySide6.QtCore import QTimer
from .playlist_manager import PlaylistManager

class VirtualStation:
    """
    Виртуальная радиостанция, которая работает независимо.
    Эмулирует настоящий радиоэфир - треки играют постоянно,
    даже если пользователь её не слушает.
    """
    
    def __init__(self, station_name: str, music_path: str, sample_rate=44100):
        self.station_name = station_name
        self.music_path = music_path
        self.sample_rate = sample_rate
        
        # Состояние
        self.playlist = PlaylistManager(music_path)
        self.current_track_path: Optional[Path] = None
        self.current_track_name = "NO TRACK"
        self.track_start_time = 0
        self.is_running = False
        
        # Поток
        self.thread = None
        self.stop_event = threading.Event()
        
        # Коллбек для обновления UI (когда станция активна)
        self.on_track_change: Optional[Callable] = None
        
        # Запускаем эфир
        self.start_broadcast()
        
    def start_broadcast(self):
        """Запускает вещание станции (в отдельном потоке)"""
        if self.is_running:
            return
            
        print(f"📡 {self.station_name} - starting broadcast...")
        self.is_running = True
        self.stop_event.clear()
        
        self.thread = threading.Thread(target=self._broadcast_loop, daemon=True)
        self.thread.start()
        
    def stop_broadcast(self):
        """Останавливает вещание"""
        print(f"📡 {self.station_name} - stopping broadcast...")
        self.is_running = False
        self.stop_event.set()
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
            
    def _broadcast_loop(self):
        """
        Основной цикл вещания.
        Постоянно играет треки, эмулируя радиоэфир.
        """
        # Инициализируем pygame mixer для этой станции
        pygame.mixer.init(frequency=self.sample_rate, size=-16, channels=2, buffer=4096)
        
        while not self.stop_event.is_set():
            if self.playlist and self.playlist.tracks:
                # Берём следующий трек
                track_path = self.playlist.get_next_track()
                
                if track_path:
                    try:
                        self.current_track_path = track_path
                        self.current_track_name = self.playlist.get_track_name(track_path)
                        self.track_start_time = time.time()
                        
                        # Загружаем и играем (тихо, чтобы не мешать)
                        pygame.mixer.music.load(str(track_path))
                        pygame.mixer.music.set_volume(0.0)  # Мутим, так как это фоновый эфир
                        
                        # Получаем длительность трека
                        track_length = pygame.mixer.Sound(str(track_path)).get_length()
                        
                        pygame.mixer.music.play()
                        
                        print(f"📡 {self.station_name} - Now broadcasting: {self.current_track_name}")
                        
                        # Ждём пока трек играет (или пока не остановят)
                        end_time = self.track_start_time + track_length
                        while time.time() < end_time and not self.stop_event.is_set():
                            time.sleep(0.5)
                            
                        # Останавливаем
                        pygame.mixer.music.stop()
                        
                    except Exception as e:
                        print(f"⚠️ {self.station_name} - Error: {e}")
                        time.sleep(1)
                else:
                    time.sleep(1)
            else:
                time.sleep(1)
                
        pygame.mixer.quit()
        
    def get_current_track(self) -> str:
        """Возвращает текущий играющий трек"""
        return self.current_track_name
    
    def get_elapsed_time(self) -> float:
        """Возвращает сколько времени играет текущий трек"""
        if self.track_start_time > 0:
            return time.time() - self.track_start_time
        return 0