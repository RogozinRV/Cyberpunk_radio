import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MUSIC_BASE_DIR = os.path.join(BASE_DIR, "music")
ICONS_DIR = os.path.join(BASE_DIR, "assets", "icons")

STATIONS = {
    "88.9 PACIFIC DREAMS": {
        "path": os.path.join(MUSIC_BASE_DIR, "pacific_dreams"),
        "icon": os.path.join(ICONS_DIR, "pacific_dreams.png"),
        "frequency": 88.9,
        "color": "#00f0ff"
    },
    #DONE
    "89.3 RADIO VIXELSTROM": {
        "path": os.path.join(MUSIC_BASE_DIR, "radio_vixelstrom"),
        "icon": os.path.join(ICONS_DIR, "vixelstrom.png"),
        "frequency": 89.3,
        "color": "#ff0055"
    },
    #DONE
    "89.7 GROWL FM": {
        "path": os.path.join(MUSIC_BASE_DIR, "growl_fm"),
        "icon": os.path.join(ICONS_DIR, "growl_fm.png"),
        "frequency": 89.7,
        "color": "#ff6600"
    },
    #DONE
    "91.9 ROYAL BLUE RADIO": {
        "path": os.path.join(MUSIC_BASE_DIR, "royal_blue"),
        "icon": os.path.join(ICONS_DIR, "royal_blue.png"),
        "frequency": 91.9,
        "color": "#0044ff"
    },
    
    "92.9 NIGHT FM": {
        "path": os.path.join(MUSIC_BASE_DIR, "night_fm"),
        "icon": os.path.join(ICONS_DIR, "night_fm.png"),
        "frequency": 92.9,
        "color": "#8800ff"
    },
    #DONE
    "95.2 SAMIZDAT RADIO": {
        "path": os.path.join(MUSIC_BASE_DIR, "samizdat"),
        "icon": os.path.join(ICONS_DIR, "samizdat.png"),
        "frequency": 95.2,
        "color": "#ffff00"
    },
    
    "96.1 RITUAL FM": {
        "path": os.path.join(MUSIC_BASE_DIR, "ritual_fm"),
        "icon": os.path.join(ICONS_DIR, "ritual_fm.png"),
        "frequency": 96.1,
        "color": "#00ff00"
    },
    
    "98.7 BODY HEAT RADIO": {
        "path": os.path.join(MUSIC_BASE_DIR, "body_heat"),
        "icon": os.path.join(ICONS_DIR, "body_heat.png"),
        "frequency": 98.7,
        "color": "#ff3366"
    },
    
    "99.9 IMPULSE": {
        "path": os.path.join(MUSIC_BASE_DIR, "impulse"),
        "icon": os.path.join(ICONS_DIR, "impulse.png"),
        "frequency": 99.9,
        "color": "#00ffff"
    },
    
    "101.9 THE DIRGE": {
        "path": os.path.join(MUSIC_BASE_DIR, "the_dirge"),
        "icon": os.path.join(ICONS_DIR, "the_dirge.png"),
        "frequency": 101.9,
        "color": "#660066"
    },
    
    "103.5 RADIO PEBKAC": {
        "path": os.path.join(MUSIC_BASE_DIR, "radio_pebkac"),
        "icon": os.path.join(ICONS_DIR, "radio_pebkac.png"),
        "frequency": 103.5,
        "color": "#ff9900"
    },
    
    "106.9 30 PRINCIPALES": {
        "path": os.path.join(MUSIC_BASE_DIR, "30_principales"),
        "icon": os.path.join(ICONS_DIR, "30_principales.png"),
        "frequency": 106.9,
        "color": "#ff0000"
    },
    
    "107.3 MORRO ROCK": {
        "path": os.path.join(MUSIC_BASE_DIR, "morro_rock"),
        "icon": os.path.join(ICONS_DIR, "morro_rock.png"),
        "frequency": 107.3,
        "color": "#cc0000"
    },

        "SAMURAI FM": {
        "path": os.path.join(MUSIC_BASE_DIR, "samurai"),
        "icon": os.path.join(ICONS_DIR, "samurai.png"),
        "frequency": 107.3,
        "color": "#ae0c0c"
    },

        "EDGERUNNERS": {
        "path": os.path.join(MUSIC_BASE_DIR, "edgerunners"),
        "icon": os.path.join(ICONS_DIR, "edgerunners.png"),
        "frequency": 107.3,
        "color": "#a9e603"
    },
    
}

AUDIO_CONFIG = {
    "sample_rate": 44100,
    "buffer_size": 4096,
    "crossfade_duration": 2.0,
}

if __name__ == "__main__":
    print("\n" + "="*40)
    print("🔍 ПРОВЕРКА ПУТЕЙ К МУЗЫКЕ")
    print("="*40 + "\n")
    
    print(f"📂 Базовая папка проекта: {BASE_DIR}")
    print(f"🎵 Папка с музыкой ищется тут: {MUSIC_BASE_DIR}")
    print(f"   -> Существует? {os.path.exists(MUSIC_BASE_DIR)}\n")

    found_any = False
    for name, info in STATIONS.items():
        path = info["path"]
        exists = os.path.exists(path)
        
        status_icon = "✅" if exists else "❌"
        print(f"{status_icon} {name}")
        print(f"   Путь: {path}")
        
        if exists:
            found_any = True
            files = [f for f in os.listdir(path) if f.lower().endswith(('.mp3', '.wav', '.ogg'))]
            print(f"   🎵 Найдено треков: {len(files)}")
            if len(files) == 0:
                print("   ⚠️ Папка пустая или нет аудиофайлов!")
        else:
            print(f"   ️ Папка не найдена! Создайте её или проверьте путь в config.py")
        
        print("-" * 30)

    if not found_any:
        print("\n⚠️ ВНИМАНИЕ: Ни одна станция не найдена!")
        print("💡 Совет: Убедитесь, что вы создали папку 'music' и подпапки для станций рядом с config.py.")
    else:
        print(f"\n🎉 Найдено {len([s for s in STATIONS if os.path.exists(STATIONS[s]['path'])])} из {len(STATIONS)} станций!")
        print("✅ Можно запускать main.py")