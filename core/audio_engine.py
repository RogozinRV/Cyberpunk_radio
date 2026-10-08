import time
import pygame
from pathlib import Path
from typing import Dict, Optional, Callable, List, Tuple
from PySide6.QtCore import QTimer, QObject, Signal
from .playlist_manager import PlaylistManager

class AudioEngine(QObject):
    """
    Движок виртуального радио с непрерывным эфиром.
    Каждая станция вещает независимо с момента запуска приложения.
    Переключение = подключение к текущему моменту эфира.
    """
    
    track_changed = Signal(str)
    
    def __init__(self, sample_rate=44100):
        super().__init__()
        pygame.mixer.pre_init(frequency=sample_rate, size=-16, channels=2, buffer=4096)
        pygame.mixer.init()
        
        self.current_volume = 0.25
        self.stations: Dict[str, dict] = {}
        self.active_station_name = None
        
        # Отслеживание текущего воспроизведения
        self._currently_playing_path: Optional[Path] = None
        self._last_check_time: float = time.time()
        
        # Таймер для проверки смены трека
        self._ui_timer = QTimer()
        self._ui_timer.timeout.connect(self._check_track_change)
        self._ui_timer.start(1000)  # Проверка каждую секунду
        
        self._mixer_initialized = True
        
        print("🎧 Audio engine initialized (Continuous Broadcast Mode)")

    def add_station(self, name: str, path: str):
        """
        Регистрирует станцию.
        ✅ virtual_start_time устанавливается ОДИН РАЗ и никогда не меняется.
        """
        pl = PlaylistManager(path)
        
        # Кэшируем треки с длительностями
        tracks_cache: List[Tuple[Path, float]] = []
        for t_path in pl.tracks:
            try:
                dur = pygame.mixer.Sound(str(t_path)).get_length()
            except Exception:
                dur = 180.0  # Фоллбэк: 3 минуты
            tracks_cache.append((t_path, dur))
        
        # ✅ Вычисляем общую длительность плейлиста для зацикливания
        total_duration = sum(dur for _, dur in tracks_cache) if tracks_cache else 0
        
        self.stations[name] = {
            'playlist': pl,
            'tracks': tracks_cache,
            'total_duration': total_duration,
            # ✅ Эфир начинается в момент регистрации станции
            'virtual_start_time': time.time(),
            'last_ui_track_name': None
        }
        print(f"📡 Station registered: {name} ({len(tracks_cache)} tracks, total: {total_duration:.1f}s)")

    def _find_track_at_elapsed(self, tracks: List[Tuple[Path, float]], elapsed: float) -> Tuple[int, float]:
        """
        Находит индекс трека и позицию внутри него для заданного виртуального времени.
        Возвращает: (track_index, position_in_track)
        """
        if not tracks:
            return 0, 0.0
        
        # Нормализуем elapsed в пределах одного цикла плейлиста
        total_dur = sum(dur for _, dur in tracks)
        if total_dur > 0:
            elapsed = elapsed % total_dur
        
        accumulated = 0.0
        for idx, (_, dur) in enumerate(tracks):
            if elapsed < accumulated + dur:
                return idx, elapsed - accumulated
            accumulated += dur
        
        # Фоллбэк: последний трек
        return len(tracks) - 1, 0.0

    def _play_track_at_position(self, station_name: str, track_idx: int, start_pos: float):
        """Запускает трек с указанной позиции"""
        state = self.stations[station_name]
        tracks = state['tracks']
        
        if not tracks or track_idx >= len(tracks) or track_idx < 0:
            return False
            
        track_path, track_dur = tracks[track_idx]
        
        if not track_path or not track_path.exists():
            print(f"⚠️ Track file not found: {track_path}")
            return False
            
        try:
            pygame.mixer.music.fadeout(50)
            pygame.mixer.music.load(str(track_path))
            pygame.mixer.music.set_volume(self.current_volume)
            pygame.mixer.music.play(start=max(0.0, start_pos))
            
            track_name = state['playlist'].get_track_name(track_path)
            
            self._currently_playing_path = track_path
            
            print(f"🎵 Playing: {track_name} | Pos: {start_pos:.1f}s | Dur: {track_dur:.1f}s")
            
            self.track_changed.emit(track_name)
            state['last_ui_track_name'] = track_name
            
            return True
        except Exception as e:
            print(f"⚠️ Error playing track: {e}")
            return False

    def tune_to(self, station_name: str):
        """
        Переключает приёмник на станцию.
        ✅ Рассчитывает позицию в непрерывном эфире и подключается к ней.
        """
        if station_name not in self.stations:
            print(f"⚠️ Station {station_name} not found")
            return
            
        self.active_station_name = station_name
        state = self.stations[station_name]
        tracks = state['tracks']
        
        if not tracks:
            print(f"⚠️ No tracks for {station_name}")
            self.track_changed.emit("НЕТ СИГНАЛА")
            return
        
        # ✅ Рассчитываем сколько виртуального времени прошло с начала эфира
        now = time.time()
        elapsed = now - state['virtual_start_time']
        
        # ✅ Находим какой трек и на какой позиции должен играть
        track_idx, start_pos = self._find_track_at_elapsed(tracks, elapsed)
        
        if self._play_track_at_position(station_name, track_idx, start_pos):
            track_name = state['playlist'].get_track_name(tracks[track_idx][0])
            print(f"📻 Tuned to {station_name} | Virtual elapsed: {elapsed:.1f}s | Track: {track_name}")
        else:
            print(f"⚠️ Error playing track for {station_name}")
            self.track_changed.emit("НЕТ СИГНАЛА")

    def _check_track_change(self):
        """
        Проверяет, не должен ли смениться трек в виртуальном эфире.
        ✅ Если да — автоматически переключает на следующий трек эфира.
        """
        if not self.active_station_name:
            return
            
        state = self.stations.get(self.active_station_name)
        if not state or not state['tracks']:
            return
        
        tracks = state['tracks']
        now = time.time()
        
        # ✅ Рассчитываем текущую позицию в непрерывном эфире
        elapsed = now - state['virtual_start_time']
        track_idx, start_pos = self._find_track_at_elapsed(tracks, elapsed)
        
        current_track_path = tracks[track_idx][0] if track_idx < len(tracks) else None
        
        # ✅ Если виртуальный эфир перешёл на другой трек — переключаем воспроизведение
        if current_track_path and current_track_path != self._currently_playing_path:
            print(f"🔄 Virtual broadcast advanced: {self._currently_playing_path.name if self._currently_playing_path else 'None'} -> {current_track_path.name}")
            self._play_track_at_position(self.active_station_name, track_idx, start_pos)
        
        self._last_check_time = now

    def set_volume(self, vol: float):
        self.current_volume = max(0.0, min(1.0, vol))
        if self._mixer_initialized:
            pygame.mixer.music.set_volume(self.current_volume)

    def cleanup(self):
        """Корректная очистка ресурсов"""
        if not self._mixer_initialized:
            return
            
        print("🧹 Cleaning up audio engine...")
        self._ui_timer.stop()
        
        if self._mixer_initialized:
            try:
                pygame.mixer.music.fadeout(100)
            except pygame.error:
                pass
            pygame.mixer.quit()
            self._mixer_initialized = False

    def __del__(self):
        """Гарантированная очистка при удалении объекта"""
        self.cleanup()