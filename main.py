import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from config import STATIONS, AUDIO_CONFIG
from core.audio_engine import AudioEngine
from ui.radio_window import RadioWindow

class RadioApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        
        # 1. Создаём аудио-движок
        self.audio_engine = AudioEngine(sample_rate=AUDIO_CONFIG["sample_rate"])
        
        # 2. Создаём UI
        self.window = RadioWindow(STATIONS)
        
        # 3. Связываем сигналы
        self._connect_signals()
        
        # 4. Регистрируем ВСЕ станции (кэширование длительностей)
        self._register_all_stations()
        
        # 5. Подключаемся к первой станции (запуск эфира)
        self._tune_initial()
        
    def _connect_signals(self):
        # Сигнал из движка -> обновление текста трека в UI
        self.audio_engine.track_changed.connect(self.window._on_track_changed)
        
        # Выбор станции в списке -> переключение в движке
        self.window.station_selected.connect(self.audio_engine.tune_to)
        
        # Изменение громкости в UI -> установка в движке
        self.window.volume_changed.connect(self.audio_engine.set_volume)
        
        # ✅ Сигнал закрытия окна -> корректное завершение приложения
        self.window.close_requested.connect(self._cleanup_and_exit)
        
    def _cleanup_and_exit(self):
        """
        Корректное закрытие с очисткой ресурсов.
        Вызывается по сигналу от окна (нажатие [C] или [Escape]).
        """
        print("🛑 Shutting down...")
        self.cleanup()
        self.app.quit()
        
    def _register_all_stations(self):
        """Регистрирует все станции из config.py в аудио-движке"""
        print("🌐 Registering all stations to virtual grid...")
        for name, info in STATIONS.items():
            self.audio_engine.add_station(name, info["path"])
            
    def _tune_initial(self):
        """Настраивается на первую доступную станцию при запуске"""
        if STATIONS:
            first = list(STATIONS.keys())[0]
            print(f"🎧 Starting with: {first}")
            self.audio_engine.tune_to(first)
            
    def run(self):
        """Запуск главного цикла приложения"""
        self.window.show()
        # Активируем окно, чтобы оно сразу ловило нажатия клавиш
        self.window.activateWindow()
        self.window.raise_()
        return self.app.exec()
        
    def cleanup(self):
        """Очистка ресурсов аудио-движка"""
        # Проверка на существование атрибута (защита от раннего вызова)
        if hasattr(self.audio_engine, '_mixer_initialized'):
            self.audio_engine.cleanup()

def main():
    app = RadioApp()
    try:
        # Запускаем цикл событий. sys.exit() перехватит код выхода.
        sys.exit(app.run())
    except SystemExit:
        # ✅ Нормальное завершение работы (когда вызван app.quit())
        # cleanup() уже был вызван в _cleanup_and_exit, поэтому здесь ничего не делаем
        pass
    except Exception as e:
        # ✅ Обработка непредвиденных ошибок
        print(f"⚠️ Critical error: {e}")
        app.cleanup()
        sys.exit(1)
    finally:
        # ✅ Финальная страховка: если микшер всё ещё активен, выключаем его
        # Это предотвращает утечки ресурсов, если приложение упало нештатно
        if hasattr(app.audio_engine, '_mixer_initialized') and app.audio_engine._mixer_initialized:
            app.audio_engine.cleanup()

if __name__ == "__main__":
    main()