import os
import ctypes
import threading

_winmm = ctypes.windll.winmm

# PlaySound bayrakları
SND_FILENAME = 0x00020000
SND_ASYNC    = 0x00000001
SND_LOOP     = 0x00000008
SND_PURGE    = 0x00000040
SND_NODEFAULT= 0x00000002

_current_file = None
_is_playing   = False
_volume       = 0.7   # 0.0 – 1.0 (PlaySound ses kontrolü desteklemez;
                       # ses seviyesi sistem mixer'dan gelir)


def _play_loop(filepath: str):
    """WAV'ı arka planda döngüsel olarak oynatır."""
    global _is_playing
    _is_playing = True
    _winmm.PlaySoundW(filepath, None, SND_FILENAME | SND_ASYNC | SND_LOOP | SND_NODEFAULT)


def _stop_sound():
    """Çalan sesi durdur."""
    global _is_playing, _current_file
    _winmm.PlaySoundW(None, None, SND_PURGE)
    _is_playing   = False
    _current_file = None


def _play_music(filepath: str):
    """Önceki sesi durdur, yeni WAV'ı döngüsel başlat."""
    global _current_file

    _stop_sound()

    path = os.path.abspath(filepath)
    if not os.path.isfile(path):
        print(f"[sounds] Dosya bulunamadı: {path}")
        return

    _current_file = path
    # PlaySound bloklayıcı olmadığı için thread gerekmez,
    # ama temiz bir sarmalayıcı için thread kullanıyoruz.
    t = threading.Thread(target=_play_loop, args=(path,), daemon=True)
    t.start()


# ─── Oyunun çağıracağı fonksiyonlar ────────────────────────

_BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
MENU_MUSIC = os.path.join(_BASE_DIR, "fon.wav")
MAZE_MUSIC = os.path.join(_BASE_DIR, "1.wav")


def init_sounds():
    """Ses sistemi başlatması."""
    pass


def play_menu_music(volume=0.6):
    """Menü fon müziğini başlat."""
    global _volume
    _volume = max(0.0, min(1.0, volume))
    _play_music(MENU_MUSIC)


def play_maze_music(volume=0.5):
    """Labirent müziğini başlat."""
    global _volume
    _volume = max(0.0, min(1.0, volume))
    _play_music(MAZE_MUSIC)


def stop_music():
    """Tüm müziği durdur."""
    _stop_sound()
    print("[sounds] Müzik durduruldu.")


def is_playing():
    """Müzik çalıyor mu?"""
    return _is_playing