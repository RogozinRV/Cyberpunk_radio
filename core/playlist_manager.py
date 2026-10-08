import os
import random
from pathlib import Path
from typing import List, Optional

class PlaylistManager:
    """
    Управление плейлистом станции.
    Загружает файлы, перемешивает их и отдает следующий трек.
    """
    
    SUPPORTED_FORMATS = ['.mp3', '.wav', '.ogg', '.flac']
    
    def __init__(self, folder_path: str):
        self.folder_path = Path(folder_path)
        self.tracks: List[Path] = []
        self.current_index: int = -1
        self.shuffle: bool = True
        
        # Сразу загружаем треки при создании
        self.load_tracks()
    
    def load_tracks(self):
        """Загружает все аудиофайлы из указанной папки"""
        if not self.folder_path.exists():
            print(f"⚠️ Warning: Music folder not found: {self.folder_path}")
            return
            
        self.tracks = []
        
        # Ищем все файлы в папке
        for file in self.folder_path.iterdir():
            if file.is_file() and file.suffix.lower() in self.SUPPORTED_FORMATS:
                self.tracks.append(file)
        
        # Сортируем по имени, чтобы порядок был предсказуемым (до перемешивания)
        self.tracks.sort(key=lambda x: x.name.lower())
        
        print(f"✅ Loaded {len(self.tracks)} tracks from {self.folder_path.name}")
        
    def get_next_track(self) -> Optional[Path]:
        """
        Возвращает следующий трек.
        Если shuffle=True, выбирает случайно.
        Если shuffle=False, выбирает по порядку.
        """
        if not self.tracks:
            return None
            
        if self.shuffle:
            # Случайный выбор (исключая текущий трек, чтобы не повторяться сразу)
            available_indices = [i for i in range(len(self.tracks)) if i != self.current_index]
            
            if available_indices:
                self.current_index = random.choice(available_indices)
            else:
                # Если всего один трек, оставляем его
                self.current_index = 0
        else:
            # По порядку (зацикленно)
            self.current_index = (self.current_index + 1) % len(self.tracks)
            
        return self.tracks[self.current_index]
    
    def get_current_track(self) -> Optional[Path]:
        """Возвращает путь к текущему треку"""
        if 0 <= self.current_index < len(self.tracks):
            return self.tracks[self.current_index]
        return None
    
    def get_track_name(self, path: Optional[Path] = None) -> str:
        """
        Возвращает красивое имя трека.
        Берет имя файла и убирает расширение (.mp3 и т.д.).
        """
        if path is None:
            path = self.get_current_track()
            
        if path:
            # ✅ .stem возвращает имя файла без расширения
            # Например: "Cool_Song.mp3" -> "Cool_Song"
            return path.stem
            
        return "NO TRACK"
    
    def set_shuffle(self, shuffle: bool):
        """Включает или выключает случайный режим"""
        self.shuffle = shuffle
        print(f"🔀 Shuffle mode: {'ON' if shuffle else 'OFF'}")