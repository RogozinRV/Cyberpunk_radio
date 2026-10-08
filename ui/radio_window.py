import os
import sys
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QLabel, QListWidget, QListWidgetItem, QFrame, 
                                QSlider, QPushButton, QGraphicsDropShadowEffect,
                                QApplication)
from PySide6.QtCore import Qt, QTimer, Signal, QSize
from PySide6.QtGui import QPixmap, QColor, QFont

class RadioWindow(QMainWindow):
    track_changed = Signal(str)
    volume_changed = Signal(float)
    station_selected = Signal(str)
    close_requested = Signal()  # ✅ Сигнал для закрытия приложения
    
    def __init__(self, stations_config: dict):
        super().__init__()
        self.stations_config = stations_config
        
        # Настройки окна
        self.setWindowTitle("RADIO NIGHT CITY")
        self.setMinimumSize(480, 650)
        self.resize(540, 720)
        
        # Полупрозрачный фон
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent;")
        
        # Убираем стандартную рамку ОС
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        
        # ✅ Разрешаем получение фокуса для клавиатуры
        self.setFocusPolicy(Qt.StrongFocus)
        
        self._setup_ui()
        self._apply_cyberpunk_style()
        
        self.track_changed.connect(self._on_track_changed)
        
        # Инициализация
        if self.stations_config:
            first_station = next(iter(self.stations_config))
            self._select_station(first_station, auto_init=True)
            self.station_list.setCurrentRow(0)
            
        # ✅ Активируем окно для получения клавиш
        self.activateWindow()
        self.raise_()

    def _setup_ui(self):
        # Главный контейнер
        self.main_panel = QFrame()
        self.main_panel.setObjectName("mainPanel")
        self.setCentralWidget(self.main_panel)
        
        layout = QVBoxLayout(self.main_panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # === HEADER ===
        header_box = QFrame()
        header_box.setObjectName("headerBox")
        h_layout = QHBoxLayout(header_box)
        h_layout.setContentsMargins(12, 8, 12, 8)
        h_layout.setSpacing(10)
        
        accent_bar = QFrame()
        accent_bar.setObjectName("redAccent")
        accent_bar.setFixedWidth(4)
        h_layout.addWidget(accent_bar)
        
        self.header_label = QLabel("РАДИОПОРТ")
        self.header_label.setObjectName("headerLabel")
        h_layout.addWidget(self.header_label)
        h_layout.addStretch()
        
        # ✅ Кнопка сворачивания (оформление как у кнопок громкости)
        self.btn_minimize = QPushButton("─")
        self.btn_minimize.setObjectName("minBtn")
        self.btn_minimize.setFixedSize(24, 24)
        self.btn_minimize.clicked.connect(self.showMinimized)
        h_layout.addWidget(self.btn_minimize)
        
        layout.addWidget(header_box)

        # Разделительная линия
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        layout.addWidget(divider)

        # === INFO PANEL ===
        info_widget = QWidget()
        info_layout = QHBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 15, 0, 15)
        info_layout.setSpacing(16)
        
        # Обложка станции
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(90, 90)
        self.cover_label.setMinimumSize(80, 80)
        self.cover_label.setObjectName("coverArt")
        self.cover_label.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(self.cover_label)

        # Правая колонка
        info_right = QVBoxLayout()
        info_right.setSpacing(6)

        self.station_name_label = QLabel("")
        self.station_name_label.setObjectName("stationNameLabel")
        self.station_name_label.setWordWrap(True)
        info_right.addWidget(self.station_name_label)

        self.track_label = QLabel("")
        self.track_label.setObjectName("trackLabel")
        self.track_label.setWordWrap(True)
        info_right.addWidget(self.track_label)
        
        info_right.addSpacing(8)

        # Ползунок громкости
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setObjectName("volumeSlider")
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(100)
        self.volume_slider.setFixedHeight(14)
        self.volume_slider.valueChanged.connect(self._on_slider_change)
        info_right.addWidget(self.volume_slider)

        # Кнопки A / D
        vol_controls = QHBoxLayout()
        vol_controls.setSpacing(12)
        
        self.btn_a = QPushButton("A")
        self.btn_a.setObjectName("volBtn")
        self.btn_a.setFixedSize(24, 24)
        self.btn_a.clicked.connect(lambda: self._change_volume(-5))
        
        self.vol_val_label = QLabel("100%")
        self.vol_val_label.setObjectName("volValLabel")
        
        self.btn_d = QPushButton("D")
        self.btn_d.setObjectName("volBtn")
        self.btn_d.setFixedSize(24, 24)
        self.btn_d.clicked.connect(lambda: self._change_volume(5))
        
        vol_controls.addWidget(self.btn_a)
        vol_controls.addWidget(self.vol_val_label)
        vol_controls.addWidget(self.btn_d)
        vol_controls.addStretch()
        info_right.addLayout(vol_controls)
        
        info_layout.addLayout(info_right)
        layout.addWidget(info_widget)

        # === СПИСОК СТАНЦИЙ ===
        self.station_list = QListWidget()
        self.station_list.setObjectName("stationList")
        self.station_list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.station_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        for name in self.stations_config.keys():
            item = QListWidgetItem(name.upper())
            self.station_list.addItem(item)
            
        self.station_list.itemClicked.connect(self._on_station_click)
        layout.addWidget(self.station_list)

        # === FOOTER ===
        footer = QHBoxLayout()
        footer.setSpacing(15)
        footer.addStretch()
        
        f_hint = QLabel("[F] ВЫБРАТЬ")
        f_hint.setObjectName("footerHint")
        c_hint = QLabel("[C] ЗАКРЫТЬ")
        c_hint.setObjectName("footerHint")
        
        footer.addWidget(f_hint)
        footer.addWidget(c_hint)
        
        layout.addLayout(footer)

    def _apply_cyberpunk_style(self):
        RED = "#ff3333"
        CYAN = "#00e5ff"
        PANEL_BG = "rgba(10, 4, 4, 0.88)"
        SEL_BG = "rgba(200, 40, 40, 0.18)"

        # Шрифт
        font = QFont("Rajdhani", 13)
        if not font.exactMatch():
            font = QFont("Segoe UI", 13)
        QApplication.setFont(font)

        self.setStyleSheet(f"""
            #mainPanel {{
                background-color: {PANEL_BG};
                border: 1px solid {RED};
            }}
            #headerBox {{
                border: 1px solid {RED};
                background: transparent;
            }}
            #redAccent {{
                background-color: {RED};
            }}
            #headerLabel {{
                color: {CYAN};
                font-size: 20px;
                font-weight: 700;
                letter-spacing: 2px;
            }}
            #divider {{
                background-color: {RED};
                opacity: 0.6;
            }}
            #coverArt {{
                border: 1px solid rgba(255, 255, 255, 0.2);
                background-color: rgba(15, 6, 6, 0.9);
            }}
            #stationNameLabel {{
                color: {RED};
                font-size: 16px;
                font-weight: 800;
                letter-spacing: 0.5px;
            }}
            #trackLabel {{
                color: {CYAN};
                font-size: 14px;
                font-weight: 600;
            }}
            #volumeSlider {{
                background: transparent;
            }}
            #volumeSlider::groove {{
                background: rgba(255, 50, 50, 0.25);
                border: none;
                height: 2px;
                border-radius: 1px;
            }}
            #volumeSlider::handle {{
                background: {RED};
                border: none;
                width: 10px;
                height: 10px;
                margin: -4px 0;
                border-radius: 5px;
            }}
            #volumeSlider::sub-page {{
                background: {RED};
                border: none;
                height: 2px;
                border-radius: 1px;
            }}
            #volBtn {{
                background: transparent;
                border: 1px solid {RED};
                color: {CYAN};
                font-weight: 700;
                font-size: 11px;
            }}
            #volBtn:hover {{
                background: rgba(255, 50, 50, 0.2);
                border-color: {CYAN};
            }}
            #volValLabel {{
                color: {RED};
                font-size: 12px;
                min-width: 36px;
                text-align: center;
            }}
            #minBtn {{
                background: transparent;
                border: 1px solid {RED};
                color: {CYAN};
                font-weight: 700;
                font-size: 11px;
            }}
            #minBtn:hover {{
                background: rgba(255, 50, 50, 0.2);
                border-color: {CYAN};
            }}
            #stationList {{
                background: transparent;
                border: none;
                color: {RED};
                font-size: 14px;
                outline: none;
                padding: 4px 0;
            }}
            #stationList::item {{
                padding: 11px 14px;
                border-bottom: 1px solid rgba(255, 50, 50, 0.15);
                background: transparent;
            }}
            #stationList::item:selected {{
                background-color: {SEL_BG};
                color: {RED};
                border: 1px solid {RED};
                font-weight: 700;
            }}
            #stationList::item:hover {{
                background-color: rgba(255, 50, 50, 0.08);
            }}
            #footerHint {{
                color: {RED};
                font-size: 12px;
                font-weight: 600;
            }}
            QScrollBar:vertical {{
                border: none;
                background: transparent;
                width: 5px;
                margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {RED};
                min-height: 30px;
                border-radius: 2px;
                opacity: 0.8;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: transparent;
            }}
        """)
        
        # Свечение
        self._add_glow(self.header_label, CYAN, 22)
        self._add_glow(self.station_name_label, RED, 14)
        self._add_glow(self.track_label, CYAN, 14)
        self._add_glow(self.cover_label, RED, 18)
        self._add_glow(self.volume_slider, RED, 10)
        self._add_glow(self.btn_minimize, RED, 10)  # ✅ Красный неон как у кнопок громкости

    def _add_glow(self, widget, color_hex, radius):
        color = QColor(color_hex)
        color.setAlpha(140)
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(radius)
        glow.setColor(color)
        glow.setOffset(0, 0)
        widget.setGraphicsEffect(glow)

    def _on_station_click(self, item):
        self._select_station(item.text())

    def _select_station(self, name, auto_init=False):
        if name not in self.stations_config:
            return
        self.station_name_label.setText(name)
        self._update_icon(name)
        if not auto_init:
            self.station_selected.emit(name)

    def _update_icon(self, name):
        cfg = self.stations_config.get(name, {})
        icon_path = cfg.get("icon")
        if icon_path and os.path.exists(icon_path):
            pix = QPixmap(icon_path).scaled(90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.cover_label.setPixmap(pix)
        else:
            self.cover_label.clear()
            self.cover_label.setText("NO ART")

    def _on_track_changed(self, track_name: str):
        self.track_label.setText(track_name.upper())

    def _on_slider_change(self, value):
        self.vol_val_label.setText(f"{value}%")
        self.volume_changed.emit(value / 100.0)

    def _change_volume(self, delta):
        val = self.volume_slider.value()
        new_val = max(0, min(100, val + delta))
        self.volume_slider.setValue(new_val)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_C or event.key() == Qt.Key_Escape:
            self.close_requested.emit()  # ✅ Эмитим сигнал закрытия
        elif event.key() == Qt.Key_F:
            item = self.station_list.currentItem()
            if item: 
                self._on_station_click(item)
                self.station_selected.emit(item.text())
        elif event.key() == Qt.Key_Up:
            row = max(0, self.station_list.currentRow() - 1)
            self.station_list.setCurrentRow(row)
        elif event.key() == Qt.Key_Down:
            row = min(self.station_list.count() - 1, self.station_list.currentRow() + 1)
            self.station_list.setCurrentRow(row)
        elif event.key() == Qt.Key_A:
            self._change_volume(-5)
        elif event.key() == Qt.Key_D:
            self._change_volume(5)

    # Перетаскивание окна
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and hasattr(self, '_drag_pos'):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    # Адаптация размера шрифтов при изменении размера окна
    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Масштабирование шрифтов
        base_size = min(self.width(), self.height())
        header_size = int(base_size * 0.035)
        station_size = int(base_size * 0.028)
        track_size = int(base_size * 0.024)
        list_size = int(base_size * 0.024)
        
        self.header_label.setStyleSheet(f"""
            color: #00e5ff;
            font-size: {header_size}px;
            font-weight: 700;
            letter-spacing: 2px;
        """)
        
        self.station_name_label.setStyleSheet(f"""
            color: #ff3333;
            font-size: {station_size}px;
            font-weight: 800;
        """)
        
        self.track_label.setStyleSheet(f"""
            color: #00e5ff;
            font-size: {track_size}px;
            font-weight: 600;
        """)
        
        self.station_list.setStyleSheet(f"""
            background: transparent;
            border: none;
            color: #ff3333;
            font-size: {list_size}px;
            outline: none;
            padding: 4px 0;
        """)