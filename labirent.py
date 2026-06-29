
"""
3D Labirent Oyunu
"""

import sys
import math
import time
import numpy as np

try:
    import glfw
except ImportError:
    print("glfw kurulu değil! Lütfen: pip install glfw")
    sys.exit(1)

try:
    from OpenGL.GL import *
    from OpenGL.GLU import *
except ImportError:
    print("PyOpenGL kurulu değil! Lütfen: pip install PyOpenGL")
    sys.exit(1)

# ─────────────────────────────────────────────
# Labirent Haritaları (options.py'den)
# 0 = yol, 1 = duvar, 2 = çıkış
# ─────────────────────────────────────────────

from options import MAZES_BY_DIFFICULTY, MAZE_START, get_random_maze
from texture import THEMES, get_random_theme, get_floor_color
from sounds import init_sounds, play_menu_music, play_maze_music, stop_music

MAZE_STARTS = [MAZE_START, MAZE_START, MAZE_START]  # (row, col) başlangıç

# ─────────────────────────────────────────────
# Oyun Durumu
# ─────────────────────────────────────────────

STATE_MENU        = 0
STATE_DIFFICULTY  = 1
STATE_PLAYING     = 2
STATE_WIN         = 3

class GameState:
    def __init__(self):
        self.state = STATE_MENU
        self.menu_sel = 0        # 0=Başla, 1=Çık
        self.diff_sel = 0        # 0=Kolay, 1=Orta, 2=Zor
        self.maze = None
        self.rows = 0
        self.cols = 0
        self.px = 1.5            # Oyuncu X (dünya koordinatı)
        self.pz = 1.5            # Oyuncu Z (dünya koordinatı)
        self.yaw = 0.0           # Bakış açısı (derece)
        self.pitch = 0.0
        self.win_timer = 0.0
        self.last_time = time.time()
        self.theme = THEMES[0]   # Aktif kaplama (oyun başlarken rastgele seçilir)

        # Tuş durumları
        self.keys = {}
        self.mouse_captured = False
        self.last_mx = 0.0
        self.last_my = 0.0
        self.first_mouse = True

    def load_maze(self, idx):
        self.maze = get_random_maze(idx)
        self.theme = get_random_theme()
        self.rows = len(self.maze)
        self.cols = len(self.maze[0])
        sr, sc = MAZE_STARTS[idx]
        self.px = sc + 0.5
        self.pz = sr + 0.5
        self.yaw = 0.0
        self.pitch = 0.0

    def cell(self, r, c):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.maze[r][c]
        return 1

    def world_to_cell(self, x, z):
        return int(z), int(x)

gs = GameState()

# ─────────────────────────────────────────────
# Basit Bitmap Font (8x8 piksel, ASCII 32-127)
# Her karakter 8 satır × 8 sütun bit olarak kodlanmış
# ─────────────────────────────────────────────

FONT_DATA = {
    ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00],
    'A': [0x18,0x3C,0x66,0x7E,0x66,0x66,0x66,0x00],
    'B': [0x7C,0x66,0x66,0x7C,0x66,0x66,0x7C,0x00],
    'C': [0x3C,0x66,0x60,0x60,0x60,0x66,0x3C,0x00],
    'D': [0x78,0x6C,0x66,0x66,0x66,0x6C,0x78,0x00],
    'E': [0x7E,0x60,0x60,0x78,0x60,0x60,0x7E,0x00],
    'F': [0x7E,0x60,0x60,0x78,0x60,0x60,0x60,0x00],
    'G': [0x3C,0x66,0x60,0x6E,0x66,0x66,0x3C,0x00],
    'H': [0x66,0x66,0x66,0x7E,0x66,0x66,0x66,0x00],
    'I': [0x3C,0x18,0x18,0x18,0x18,0x18,0x3C,0x00],
    'J': [0x1E,0x0C,0x0C,0x0C,0x0C,0x6C,0x38,0x00],
    'K': [0x66,0x6C,0x78,0x70,0x78,0x6C,0x66,0x00],
    'L': [0x60,0x60,0x60,0x60,0x60,0x60,0x7E,0x00],
    'M': [0x63,0x77,0x7F,0x6B,0x63,0x63,0x63,0x00],
    'N': [0x66,0x76,0x7E,0x7E,0x6E,0x66,0x66,0x00],
    'O': [0x3C,0x66,0x66,0x66,0x66,0x66,0x3C,0x00],
    'P': [0x7C,0x66,0x66,0x7C,0x60,0x60,0x60,0x00],
    'Q': [0x3C,0x66,0x66,0x66,0x6E,0x3C,0x0E,0x00],
    'R': [0x7C,0x66,0x66,0x7C,0x6C,0x66,0x66,0x00],
    'S': [0x3C,0x66,0x60,0x3C,0x06,0x66,0x3C,0x00],
    'T': [0x7E,0x18,0x18,0x18,0x18,0x18,0x18,0x00],
    'U': [0x66,0x66,0x66,0x66,0x66,0x66,0x3C,0x00],
    'V': [0x66,0x66,0x66,0x66,0x66,0x3C,0x18,0x00],
    'W': [0x63,0x63,0x63,0x6B,0x7F,0x77,0x63,0x00],
    'X': [0x66,0x66,0x3C,0x18,0x3C,0x66,0x66,0x00],
    'Y': [0x66,0x66,0x66,0x3C,0x18,0x18,0x18,0x00],
    'Z': [0x7E,0x06,0x0C,0x18,0x30,0x60,0x7E,0x00],
    'a': [0x00,0x00,0x3C,0x06,0x3E,0x66,0x3E,0x00],
    'b': [0x60,0x60,0x7C,0x66,0x66,0x66,0x7C,0x00],
    'c': [0x00,0x00,0x3C,0x66,0x60,0x66,0x3C,0x00],
    'd': [0x06,0x06,0x3E,0x66,0x66,0x66,0x3E,0x00],
    'e': [0x00,0x00,0x3C,0x66,0x7E,0x60,0x3C,0x00],
    'f': [0x1C,0x30,0x30,0x78,0x30,0x30,0x30,0x00],
    'g': [0x00,0x00,0x3E,0x66,0x66,0x3E,0x06,0x3C],
    'h': [0x60,0x60,0x7C,0x66,0x66,0x66,0x66,0x00],
    'i': [0x18,0x00,0x38,0x18,0x18,0x18,0x3C,0x00],
    'j': [0x06,0x00,0x0E,0x06,0x06,0x06,0x66,0x3C],
    'k': [0x60,0x60,0x66,0x6C,0x78,0x6C,0x66,0x00],
    'l': [0x38,0x18,0x18,0x18,0x18,0x18,0x3C,0x00],
    'm': [0x00,0x00,0x66,0x7F,0x7F,0x6B,0x63,0x00],
    'n': [0x00,0x00,0x7C,0x66,0x66,0x66,0x66,0x00],
    'o': [0x00,0x00,0x3C,0x66,0x66,0x66,0x3C,0x00],
    'p': [0x00,0x00,0x7C,0x66,0x66,0x7C,0x60,0x60],
    'q': [0x00,0x00,0x3E,0x66,0x66,0x3E,0x06,0x06],
    'r': [0x00,0x00,0x7C,0x66,0x60,0x60,0x60,0x00],
    's': [0x00,0x00,0x3E,0x60,0x3C,0x06,0x7C,0x00],
    't': [0x18,0x18,0x7E,0x18,0x18,0x18,0x0E,0x00],
    'u': [0x00,0x00,0x66,0x66,0x66,0x66,0x3E,0x00],
    'v': [0x00,0x00,0x66,0x66,0x66,0x3C,0x18,0x00],
    'w': [0x00,0x00,0x63,0x6B,0x7F,0x3E,0x22,0x00],
    'x': [0x00,0x00,0x66,0x3C,0x18,0x3C,0x66,0x00],
    'y': [0x00,0x00,0x66,0x66,0x3E,0x06,0x3C,0x00],
    'z': [0x00,0x00,0x7E,0x0C,0x18,0x30,0x7E,0x00],
    '0': [0x3C,0x66,0x6E,0x76,0x66,0x66,0x3C,0x00],
    '1': [0x18,0x38,0x18,0x18,0x18,0x18,0x7E,0x00],
    '2': [0x3C,0x66,0x06,0x0C,0x18,0x30,0x7E,0x00],
    '3': [0x3C,0x66,0x06,0x1C,0x06,0x66,0x3C,0x00],
    '4': [0x0C,0x1C,0x3C,0x6C,0x7E,0x0C,0x0C,0x00],
    '5': [0x7E,0x60,0x7C,0x06,0x06,0x66,0x3C,0x00],
    '6': [0x3C,0x66,0x60,0x7C,0x66,0x66,0x3C,0x00],
    '7': [0x7E,0x06,0x0C,0x18,0x30,0x30,0x30,0x00],
    '8': [0x3C,0x66,0x66,0x3C,0x66,0x66,0x3C,0x00],
    '9': [0x3C,0x66,0x66,0x3E,0x06,0x66,0x3C,0x00],
    '/': [0x00,0x06,0x0C,0x18,0x30,0x60,0x00,0x00],
    '!': [0x18,0x18,0x18,0x18,0x00,0x18,0x18,0x00],
    '.': [0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x00],
    ',': [0x00,0x00,0x00,0x00,0x18,0x18,0x30,0x00],
    ':': [0x00,0x18,0x18,0x00,0x18,0x18,0x00,0x00],
    '-': [0x00,0x00,0x00,0x7E,0x00,0x00,0x00,0x00],
    '>': [0x60,0x30,0x18,0x0C,0x18,0x30,0x60,0x00],
    # Türkçe karakterler
    'ş': [0x00,0x00,0x3E,0x60,0x3C,0x06,0x7C,0x30],
    'ğ': [0x3E,0x00,0x3E,0x66,0x66,0x3E,0x06,0x3C],
    'ı': [0x00,0x00,0x18,0x18,0x18,0x18,0x18,0x00],
    'İ': [0x18,0x00,0x3C,0x18,0x18,0x18,0x3C,0x00],
    'ö': [0x66,0x00,0x3C,0x66,0x66,0x66,0x3C,0x00],
    'ü': [0x66,0x00,0x66,0x66,0x66,0x66,0x3E,0x00],
    'ç': [0x00,0x00,0x3C,0x66,0x60,0x66,0x3C,0x30],
    'Ç': [0x3C,0x66,0x60,0x60,0x60,0x66,0x3C,0x18],
    'Ş': [0x3E,0x60,0x3C,0x06,0x7C,0x18,0x00,0x00],
    'Ğ': [0x3C,0x66,0x60,0x6E,0x66,0x66,0x3C,0x00],
    'Ö': [0x66,0x3C,0x66,0x66,0x66,0x66,0x3C,0x00],
    'Ü': [0x66,0x66,0x66,0x66,0x66,0x66,0x3C,0x00],
}

WIN_W = 1024
WIN_H = 768

# ─────────────────────────────────────────────
# Yardımcı: Metin Çizimi (Ortografik, 2D)
# ─────────────────────────────────────────────

_TR_UPPER = {'ç':'Ç','ş':'Ş','ğ':'Ğ','ö':'Ö','ü':'Ü','ı':'I','i':'İ'}

def draw_char(ch, x, y, scale=2.0, color=(1,1,1)):
    bits = FONT_DATA.get(ch)
    if bits is None:
        upper = _TR_UPPER.get(ch, ch.upper())
        bits = FONT_DATA.get(upper)
    if bits is None:
        return
    glColor3f(*color)
    glBegin(GL_QUADS)
    for row in range(8):
        byte = bits[row]
        for col in range(8):
            if byte & (0x80 >> col):
                x0 = x + col * scale
                y0 = y - row * scale
                glVertex2f(x0,          y0)
                glVertex2f(x0 + scale,  y0)
                glVertex2f(x0 + scale,  y0 - scale)
                glVertex2f(x0,          y0 - scale)
    glEnd()

def text_width(text, scale=2.0):
    return len(text) * 9 * scale

def draw_text(text, x, y, scale=2.0, color=(1,1,1)):
    cx = x
    for ch in text:
        draw_char(ch, cx, y, scale, color)
        cx += 9 * scale

def draw_text_centered(text, cy, scale=2.0, color=(1,1,1)):
    w = text_width(text, scale)
    x = (WIN_W - w) / 2
    draw_text(text, x, cy, scale, color)

# ─────────────────────────────────────────────
# Ortografik 2D mod başlat / bitir
# ─────────────────────────────────────────────

def begin_2d():
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WIN_W, 0, WIN_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

def end_2d():
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()
    glEnable(GL_DEPTH_TEST)

# ─────────────────────────────────────────────
# Menü Çizimi
# ─────────────────────────────────────────────

def draw_bg_gradient():
    glDisable(GL_TEXTURE_2D)
    glBegin(GL_QUADS)
    glColor3f(0.05, 0.05, 0.15)
    glVertex2f(0,     0)
    glVertex2f(WIN_W, 0)
    glColor3f(0.1, 0.1, 0.3)
    glVertex2f(WIN_W, WIN_H)
    glVertex2f(0,     WIN_H)
    glEnd()

def draw_menu():
    begin_2d()
    draw_bg_gradient()

    # Ekran boyutuna göre orantılı ölçek ve konum
    title_scale = max(3.0, WIN_H / 120.0)
    item_scale  = max(2.5, WIN_H / 160.0)
    hint_scale  = max(1.5, WIN_H / 400.0)

    # Başlık: ekranın %80'i seviyesinde
    draw_text_centered("3D LABİRENT OYUNU", int(WIN_H * 0.80),
                       scale=title_scale, color=(0.4, 0.9, 1.0))

    labels = ["BAŞLA", "ÇIK"]
    for i, label in enumerate(labels):
        # Menü öğeleri: %55 ve %43 seviyesinde
        cy = int(WIN_H * (0.55 - i * 0.12))
        if i == gs.menu_sel:
            draw_text_centered("> " + label + " <", cy, scale=item_scale, color=(1.0, 1.0, 0.3))
        else:
            draw_text_centered(label, cy, scale=item_scale, color=(0.6, 0.6, 0.6))

    draw_text_centered("Yukarı/Aşağı: Seç   Enter: Onayla   Esc: Çık",
                       int(WIN_H * 0.06), scale=hint_scale, color=(0.4, 0.4, 0.6))
    end_2d()

def draw_difficulty():
    begin_2d()
    draw_bg_gradient()

    title_scale = max(2.5, WIN_H / 140.0)
    item_scale  = max(2.0, WIN_H / 200.0)
    hint_scale  = max(1.5, WIN_H / 400.0)

    draw_text_centered("ZORLUK SEVİYESİ", int(WIN_H * 0.82),
                       scale=title_scale, color=(0.4, 0.9, 1.0))

    labels = ["KOLAY  (10x10)", "ORTA   (15x15)", "ZOR    (20x20)"]
    colors_n = [(0.3, 0.8, 0.3), (0.9, 0.7, 0.1), (1.0, 0.3, 0.3)]
    for i, label in enumerate(labels):
        cy = int(WIN_H * (0.60 - i * 0.13))
        if i == gs.diff_sel:
            draw_text_centered("> " + label + " <", cy, scale=item_scale, color=(1.0, 1.0, 0.3))
        else:
            draw_text_centered(label, cy, scale=item_scale, color=colors_n[i])

    draw_text_centered("Yukarı/Aşağı: Seç   Enter: Onayla",
                       int(WIN_H * 0.06), scale=hint_scale, color=(0.4, 0.4, 0.6))
    end_2d()

# ─────────────────────────────────────────────
# 3D Sahne Çizimi
# ─────────────────────────────────────────────

CELL_SIZE  = 1.0
WALL_H     = 2.0
WALL_THICK = 0.05  # collision margin

def setup_3d_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(70.0, WIN_W / WIN_H, 0.05, 100.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    yaw_r   = math.radians(gs.yaw)
    pitch_r = math.radians(gs.pitch)

    dx = math.cos(pitch_r) * math.sin(yaw_r)
    dy = math.sin(pitch_r)
    dz = math.cos(pitch_r) * math.cos(yaw_r)

    ex = gs.px
    ey = WALL_H * 0.55
    ez = gs.pz

    gluLookAt(ex, ey, ez,
              ex + dx, ey + dy, ez + dz,
              0, 1, 0)

def draw_quad(x0,y0,z0, x1,y1,z1, x2,y2,z2, x3,y3,z3, nx,ny,nz):
    glNormal3f(nx, ny, nz)
    glVertex3f(x0,y0,z0)
    glVertex3f(x1,y1,z1)
    glVertex3f(x2,y2,z2)
    glVertex3f(x3,y3,z3)

def draw_wall_block(r, c):
    """Hücre (r,c) için dolu bir duvar kutu çiz."""
    x0 = c * CELL_SIZE
    x1 = x0 + CELL_SIZE
    z0 = r * CELL_SIZE
    z1 = z0 + CELL_SIZE
    y0 = 0.0
    y1 = WALL_H

    glColor3f(*gs.theme["wall_side"])
    glBegin(GL_QUADS)
    # Ön
    draw_quad(x0,y0,z1, x1,y0,z1, x1,y1,z1, x0,y1,z1,  0,0,1)
    # Arka
    draw_quad(x1,y0,z0, x0,y0,z0, x0,y1,z0, x1,y1,z0,  0,0,-1)
    # Sol
    draw_quad(x0,y0,z0, x0,y0,z1, x0,y1,z1, x0,y1,z0, -1,0,0)
    # Sağ
    draw_quad(x1,y0,z1, x1,y0,z0, x1,y1,z0, x1,y1,z1,  1,0,0)
    # Üst (tema üst rengi)
    glColor3f(*gs.theme["wall_top"])
    draw_quad(x0,y1,z0, x1,y1,z0, x1,y1,z1, x0,y1,z1,  0,1,0)
    glEnd()

def draw_floor_and_exit():
    maze = gs.maze
    theme = gs.theme
    # Tüm zemini tek renk çiz
    glBegin(GL_QUADS)
    for r in range(gs.rows):
        for c in range(gs.cols):
            if maze[r][c] != 1:
                x0 = c * CELL_SIZE
                x1 = x0 + CELL_SIZE
                z0 = r * CELL_SIZE
                z1 = z0 + CELL_SIZE
                if maze[r][c] == 2:
                    glColor3f(*theme["exit_color"])
                else:
                    glColor3f(*get_floor_color(theme, r, c))
                glVertex3f(x0, 0, z0)
                glVertex3f(x1, 0, z0)
                glVertex3f(x1, 0, z1)
                glVertex3f(x0, 0, z1)
    glEnd()

    # Çıkış için renkli sütunlar / ışık efekti
    for r in range(gs.rows):
        for c in range(gs.cols):
            if maze[r][c] == 2:
                cx = c + 0.5
                cz = r + 0.5
                glColor3f(*theme["exit_color"])
                for ox, oz in [(-0.4,-0.4),(0.4,-0.4),(0.4,0.4),(-0.4,0.4)]:
                    _draw_thin_pillar(cx+ox, cz+oz, 0.07, WALL_H)

def _draw_thin_pillar(cx, cz, r, h):
    glBegin(GL_QUADS)
    glVertex3f(cx-r, 0, cz-r); glVertex3f(cx+r, 0, cz-r)
    glVertex3f(cx+r, h, cz-r); glVertex3f(cx-r, h, cz-r)

    glVertex3f(cx+r, 0, cz-r); glVertex3f(cx+r, 0, cz+r)
    glVertex3f(cx+r, h, cz+r); glVertex3f(cx+r, h, cz-r)

    glVertex3f(cx+r, 0, cz+r); glVertex3f(cx-r, 0, cz+r)
    glVertex3f(cx-r, h, cz+r); glVertex3f(cx+r, h, cz+r)

    glVertex3f(cx-r, 0, cz+r); glVertex3f(cx-r, 0, cz-r)
    glVertex3f(cx-r, h, cz-r); glVertex3f(cx-r, h, cz+r)
    glEnd()

def draw_ceiling():
    glColor3f(*gs.theme["ceiling"])
    glBegin(GL_QUADS)
    for r in range(gs.rows):
        for c in range(gs.cols):
            if gs.maze[r][c] == 0 or gs.maze[r][c] == 2:
                x0 = c * CELL_SIZE
                x1 = x0 + CELL_SIZE
                z0 = r * CELL_SIZE
                z1 = z0 + CELL_SIZE
                glVertex3f(x0, WALL_H, z1)
                glVertex3f(x1, WALL_H, z1)
                glVertex3f(x1, WALL_H, z0)
                glVertex3f(x0, WALL_H, z0)
    glEnd()

def draw_maze_3d():
    setup_3d_camera()

    # Işıklandırma
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, [gs.px, WALL_H * 0.8, gs.pz, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE,  [0.9, 0.9, 0.8, 1.0])
    glLightfv(GL_LIGHT0, GL_AMBIENT,  [0.3, 0.3, 0.35, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [0.0, 0.0, 0.0, 1.0])
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

    draw_floor_and_exit()
    draw_ceiling()

    for r in range(gs.rows):
        for c in range(gs.cols):
            if gs.maze[r][c] == 1:
                draw_wall_block(r, c)

    glDisable(GL_LIGHTING)

# ─────────────────────────────────────────────
# Minimap
# ─────────────────────────────────────────────

MMAP_CELL  = 14   # piksel / hücre
MMAP_PAD   = 10   # sağ-alt kenara mesafe
MMAP_ALPHA = 0.75

def draw_minimap():
    rows = gs.rows
    cols = gs.cols
    mw = cols * MMAP_CELL
    mh = rows * MMAP_CELL

    # Sağ-alt köşeye hizala
    ox = WIN_W - mw - MMAP_PAD
    oy_bottom = MMAP_PAD          # minimap'in alt kenarı (ekran koordinatı)
    oy_top    = oy_bottom + mh    # minimap'in üst kenarı

    begin_2d()

    # Arka plan
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0, 0, 0, 0.55)
    glBegin(GL_QUADS)
    glVertex2f(ox-2,    oy_bottom-2)
    glVertex2f(ox+mw+2, oy_bottom-2)
    glVertex2f(ox+mw+2, oy_top+2)
    glVertex2f(ox-2,    oy_top+2)
    glEnd()
    glDisable(GL_BLEND)

    maze = gs.maze
    for r in range(rows):
        for c in range(cols):
            cell = maze[r][c]
            if cell == 1:
                glColor3f(0.55, 0.55, 0.60)
            elif cell == 2:
                glColor3f(0.1, 0.85, 0.2)
            else:
                glColor3f(0.15, 0.15, 0.18)

            px_  = ox + c * MMAP_CELL
            # r=0 → üst kenar, r arttıkça aşağı (ekranda Y azalır)
            py_  = oy_top - (r + 1) * MMAP_CELL

            glBegin(GL_QUADS)
            glVertex2f(px_,             py_)
            glVertex2f(px_ + MMAP_CELL, py_)
            glVertex2f(px_ + MMAP_CELL, py_ + MMAP_CELL)
            glVertex2f(px_,             py_ + MMAP_CELL)
            glEnd()

    # Oyuncu konumu: pz → satır, px → sütun
    px2 = ox + gs.px * MMAP_CELL
    py2 = oy_top - gs.pz * MMAP_CELL   # Y eksenini ters çevir

    # Daire
    glColor3f(0.2, 0.5, 1.0)
    _draw_circle_2d(px2, py2, MMAP_CELL * 0.6, 10)

    end_2d()

def _draw_circle_2d(cx, cy, r, segs):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segs + 1):
        a = 2 * math.pi * i / segs
        glVertex2f(cx + math.cos(a) * r, cy + math.sin(a) * r)
    glEnd()

# ─────────────────────────────────────────────
# Kazanma / HUD ekranı
# ─────────────────────────────────────────────

def draw_hud():
    begin_2d()

    # Artı nişangah
    cx = WIN_W // 2
    cy = WIN_H // 2
    glColor3f(1, 1, 1)
    glLineWidth(1.5)
    glBegin(GL_LINES)
    glVertex2f(cx - 8, cy); glVertex2f(cx + 8, cy)
    glVertex2f(cx, cy - 8); glVertex2f(cx, cy + 8)
    glEnd()

    end_2d()

def draw_win_screen():
    begin_2d()
    # Karartma
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0, 0, 0, 0.6)
    glBegin(GL_QUADS)
    glVertex2f(0,     0)
    glVertex2f(WIN_W, 0)
    glVertex2f(WIN_W, WIN_H)
    glVertex2f(0,     WIN_H)
    glEnd()
    glDisable(GL_BLEND)

    draw_text_centered("TEBRİKLER!", WIN_H//2 + 60, scale=5.0, color=(0.2, 1.0, 0.3))
    draw_text_centered("Labirenti Tamamladın!", WIN_H//2 - 30, scale=2.5, color=(1.0, 1.0, 0.5))
    draw_text_centered("Menüye dönülüyor...", WIN_H//2 - 100, scale=2.0, color=(0.7, 0.7, 0.7))
    end_2d()

# ─────────────────────────────────────────────
# Çarpışma & Hareket
# ─────────────────────────────────────────────

PLAYER_RADIUS = 0.3
MOVE_SPEED    = 2.5   # birim / saniye
TURN_SPEED    = 90.0  # derece / saniye (ok tuşları)

def is_passable(x, z):
    """Verilen dünya konumu (oyuncu yarıçapı dahil) geçilebilir mi?
    Dört köşeyi de kontrol eder; böylece duvara yaklaşınca görsel
    bozulma (ışık sızması / renk kayması) yaşanmaz."""
    r = PLAYER_RADIUS
    corners = [
        (x - r, z - r),
        (x + r, z - r),
        (x - r, z + r),
        (x + r, z + r),
    ]
    for cx, cz in corners:
        row, col = int(cz), int(cx)
        if gs.cell(row, col) == 1:
            return False
    return True

def move_player(dx, dz, dt):
    """Çarpışma dedekteli hareket."""
    nx = gs.px + dx * dt
    nz = gs.pz + dz * dt

    can_x = is_passable(nx, gs.pz)
    can_z = is_passable(gs.px, nz)

    # Köşelerde düzeltilmiş geçiş
    if can_x and is_passable(nx, nz):
        gs.px = nx
        gs.pz = nz
    elif can_x:
        gs.px = nx
    elif can_z:
        gs.pz = nz
    # else: duvar – hareket etme

def check_win():
    r, c = int(gs.pz), int(gs.px)
    return gs.cell(r, c) == 2

def process_input(window, dt):
    k = gs.keys

    if gs.state == STATE_MENU:
        return

    if gs.state == STATE_PLAYING:
        yaw_r = math.radians(gs.yaw)
        fwd_x =  math.sin(yaw_r)
        fwd_z =  math.cos(yaw_r)
        right_x = -math.cos(yaw_r)
        right_z =  math.sin(yaw_r)

        dx = dz = 0.0
        if k.get(glfw.KEY_W) or k.get(glfw.KEY_UP):
            dx += fwd_x * MOVE_SPEED
            dz += fwd_z * MOVE_SPEED
        if k.get(glfw.KEY_S) or k.get(glfw.KEY_DOWN):
            dx -= fwd_x * MOVE_SPEED
            dz -= fwd_z * MOVE_SPEED
        if k.get(glfw.KEY_A):
            dx -= right_x * MOVE_SPEED
            dz -= right_z * MOVE_SPEED
        if k.get(glfw.KEY_D):
            dx += right_x * MOVE_SPEED
            dz += right_z * MOVE_SPEED

        # Sol/sağ ok tuşları: her zaman dönüş yapar
        if k.get(glfw.KEY_LEFT):
            gs.yaw += TURN_SPEED * dt
        if k.get(glfw.KEY_RIGHT):
            gs.yaw -= TURN_SPEED * dt

        if dx != 0 or dz != 0:
            move_player(dx, dz, dt)

        # Pitch sınırı
        gs.pitch = max(-60.0, min(60.0, gs.pitch))

# ─────────────────────────────────────────────
# GLFW Geri Çağrıları
# ─────────────────────────────────────────────

def key_callback(window, key, scancode, action, mods):
    if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
        glfw.set_window_should_close(window, True)
        return

    if action == glfw.PRESS:
        gs.keys[key] = True
        handle_menu_input(window, key)
    elif action == glfw.RELEASE:
        gs.keys[key] = False

def handle_menu_input(window, key):
    if gs.state == STATE_MENU:
        if key == glfw.KEY_UP:
            gs.menu_sel = (gs.menu_sel - 1) % 2
        elif key == glfw.KEY_DOWN:
            gs.menu_sel = (gs.menu_sel + 1) % 2
        elif key == glfw.KEY_ENTER or key == glfw.KEY_KP_ENTER:
            if gs.menu_sel == 0:   # Başla
                gs.state = STATE_DIFFICULTY
            else:                  # Çık
                glfw.set_window_should_close(window, True)

    elif gs.state == STATE_DIFFICULTY:
        if key == glfw.KEY_UP:
            gs.diff_sel = (gs.diff_sel - 1) % 3
        elif key == glfw.KEY_DOWN:
            gs.diff_sel = (gs.diff_sel + 1) % 3
        elif key == glfw.KEY_ENTER or key == glfw.KEY_KP_ENTER:
            gs.load_maze(gs.diff_sel)
            gs.state = STATE_PLAYING
            # Fon müziğini durdur, labirent müziğini rastgele başlat
            play_maze_music()
            # Fare yakala
            glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)
            gs.mouse_captured = True
            gs.first_mouse = True

    elif gs.state == STATE_WIN:
        pass  # Otomatik dönüş

def mouse_callback(window, xpos, ypos):
    if gs.state != STATE_PLAYING or not gs.mouse_captured:
        return
    if gs.first_mouse:
        gs.last_mx = xpos
        gs.last_my = ypos
        gs.first_mouse = False
        return
    dx = xpos - gs.last_mx
    dy = ypos - gs.last_my
    gs.last_mx = xpos
    gs.last_my = ypos

    sensitivity = 0.15
    gs.yaw   -= dx * sensitivity
    gs.pitch -= dy * sensitivity
    gs.pitch  = max(-70.0, min(70.0, gs.pitch))

def mouse_button_callback(window, button, action, mods):
    if button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
        if gs.state == STATE_PLAYING and not gs.mouse_captured:
            glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)
            gs.mouse_captured = True
            gs.first_mouse = True

def framebuffer_size_callback(window, width, height):
    """Pencere / tam ekran boyutu değiştiğinde WIN_W ve WIN_H'yi güncelle."""
    global WIN_W, WIN_H
    if width > 0 and height > 0:
        WIN_W = width
        WIN_H = height
    glViewport(0, 0, WIN_W, WIN_H)

# ─────────────────────────────────────────────
# Ana Döngü
# ─────────────────────────────────────────────

def main():
    global WIN_W, WIN_H

    # Müzik sistemini başlat ve fon müziğini çal
    init_sounds()
    play_menu_music()

    if not glfw.init():
        print("GLFW başlatılamadı!")
        sys.exit(1)

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)

    window = glfw.create_window(WIN_W, WIN_H, "3D Labirent Oyunu", None, None)
    if not window:
        glfw.terminate()
        print("Pencere oluşturulamadı!")
        sys.exit(1)

    glfw.make_context_current(window)
    glfw.swap_interval(1)  # vsync

    glfw.set_key_callback(window, key_callback)
    glfw.set_cursor_pos_callback(window, mouse_callback)
    glfw.set_mouse_button_callback(window, mouse_button_callback)
    glfw.set_framebuffer_size_callback(window, framebuffer_size_callback)

    # OpenGL başlangıç ayarları
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)
    glClearColor(0.05, 0.05, 0.1, 1.0)
    glShadeModel(GL_SMOOTH)

    last_time = time.time()
    win_show_duration = 3.0

    while not glfw.window_should_close(window):
        now = time.time()
        dt  = min(now - last_time, 0.1)
        last_time = now

        # Viewport güncelle (pencere/tam-ekran değişimini yakala)
        fw, fh = glfw.get_framebuffer_size(window)
        if fw > 0 and fh > 0 and (fw != WIN_W or fh != WIN_H):
            WIN_W, WIN_H = fw, fh
            glViewport(0, 0, fw, fh)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # ── MENU ──────────────────────────────────
        if gs.state == STATE_MENU:
            draw_menu()

        # ── ZORLUK SEÇİMİ ─────────────────────────
        elif gs.state == STATE_DIFFICULTY:
            draw_difficulty()

        # ── OYUN ──────────────────────────────────
        elif gs.state == STATE_PLAYING:
            glClearColor(*gs.theme["fog_color"], 1.0)
            process_input(window, dt)

            if check_win():
                gs.state = STATE_WIN
                gs.win_timer = 0.0
                # Fareyi serbest bırak
                glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_NORMAL)
                gs.mouse_captured = False

            draw_maze_3d()
            draw_hud()
            draw_minimap()

        # ── KAZANMA ───────────────────────────────
        elif gs.state == STATE_WIN:
            glClearColor(*gs.theme["fog_color"], 1.0)
            draw_maze_3d()
            draw_minimap()
            draw_win_screen()

            gs.win_timer += dt
            if gs.win_timer >= win_show_duration:
                # Menüye dön
                gs.state = STATE_MENU
                gs.menu_sel = 0
                glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_NORMAL)
                gs.mouse_captured = False
                glClearColor(0.05, 0.05, 0.1, 1.0)
                gs.maze = None  # Eski labirenti temizle
                play_menu_music()

        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()
    stop_music()
    print("Oyun kapatıldı.")

if __name__ == "__main__":
    main()