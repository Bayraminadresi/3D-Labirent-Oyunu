import random

# ─────────────────────────────────────────────
# Tema Tanımları
# ─────────────────────────────────────────────

THEME_STONE = {
    "name":         "Açık Taş Labirent",
    "wall_side":    (0.88, 0.88, 0.90),
    "wall_accent":  (0.55, 0.60, 0.70),
    "wall_pattern": "frame",
    "wall_top":     (0.95, 0.95, 0.97),
    "floor_a":      (0.90, 0.90, 0.92),
    "floor_b":      (0.80, 0.80, 0.84),
    "floor_pattern": "checker",
    "ceiling":      (0.97, 0.97, 0.98),
    "exit_color":   (0.2, 0.75, 0.35),
    "fog_color":    (0.92, 0.92, 0.95),
}

THEME_MEADOW = {
    "name":         "Çimen BahÇesi",
    "wall_side":    (0.80, 0.95, 0.78),
    "wall_accent":  (0.35, 0.70, 0.40),
    "wall_pattern": "diamond",
    "wall_top":     (0.88, 0.98, 0.86),
    "floor_a":      (0.85, 0.97, 0.80),
    "floor_b":      (0.70, 0.90, 0.65),
    "floor_pattern": "stripes",
    "ceiling":      (0.95, 1.00, 0.92),
    "exit_color":   (1.0, 0.55, 0.65),
    "fog_color":    (0.85, 0.96, 0.85),
}

THEME_ICE = {
    "name":         "Buz Labirenti",
    "wall_side":    (0.80, 0.92, 1.00),
    "wall_accent":  (0.35, 0.65, 0.95),
    "wall_pattern": "cross",
    "wall_top":     (0.90, 0.97, 1.00),
    "floor_a":      (0.85, 0.94, 1.00),
    "floor_b":      (0.70, 0.86, 0.98),
    "floor_pattern": "checker",
    "ceiling":      (0.92, 0.98, 1.00),
    "exit_color":   (0.1, 0.55, 0.95),
    "fog_color":    (0.85, 0.94, 1.00),
}

THEME_LEMON = {
    "name":         "Limon Bahçesi",
    "wall_side":    (1.00, 0.97, 0.78),
    "wall_accent":  (0.95, 0.80, 0.20),
    "wall_pattern": "dots",
    "wall_top":     (1.00, 0.99, 0.88),
    "floor_a":      (1.00, 0.97, 0.80),
    "floor_b":      (0.95, 0.88, 0.55),
    "floor_pattern": "diagonal",
    "ceiling":      (1.00, 1.00, 0.93),
    "exit_color":   (0.85, 0.25, 0.35),
    "fog_color":    (1.00, 0.98, 0.85),
}

THEME_DESERT = {
    "name":         "Açık Çöl",
    "wall_side":    (0.96, 0.88, 0.72),
    "wall_accent":  (0.80, 0.55, 0.30),
    "wall_pattern": "stripe",
    "wall_top":     (0.99, 0.94, 0.83),
    "floor_a":      (0.97, 0.90, 0.76),
    "floor_b":      (0.90, 0.80, 0.62),
    "floor_pattern": "checker",
    "ceiling":      (1.00, 0.97, 0.90),
    "exit_color":   (0.15, 0.55, 0.85),
    "fog_color":    (0.97, 0.91, 0.80),
}

THEME_LILAC = {
    "name":         "Lila Bahçe",
    "wall_side":    (0.92, 0.88, 0.98),
    "wall_accent":  (0.65, 0.50, 0.85),
    "wall_pattern": "diamond",
    "wall_top":     (0.97, 0.94, 1.00),
    "floor_a":      (0.94, 0.91, 0.99),
    "floor_b":      (0.82, 0.85, 0.97),
    "floor_pattern": "checker",
    "ceiling":      (0.98, 0.97, 1.00),
    "exit_color":   (0.95, 0.55, 0.20),
    "fog_color":    (0.93, 0.93, 0.98),
}

THEME_MINT = {
    "name":         "Nane Tazeliği",
    "wall_side":    (0.80, 0.97, 0.92),
    "wall_accent":  (0.25, 0.75, 0.65),
    "wall_pattern": "cross",
    "wall_top":     (0.90, 0.99, 0.96),
    "floor_a":      (0.86, 0.98, 0.94),
    "floor_b":      (0.70, 0.92, 0.86),
    "floor_pattern": "stripes",
    "ceiling":      (0.95, 1.00, 0.98),
    "exit_color":   (1.0, 0.45, 0.35),
    "fog_color":    (0.88, 0.98, 0.95),
}

THEME_SAND_OCEAN = {
    "name":         "Sahil Kasabası",
    "wall_side":    (0.85, 0.93, 0.98),
    "wall_accent":  (0.30, 0.65, 0.85),
    "wall_pattern": "stripe",
    "wall_top":     (0.93, 0.97, 1.00),
    "floor_a":      (0.98, 0.93, 0.80),
    "floor_b":      (0.92, 0.84, 0.65),
    "floor_pattern": "diagonal",
    "ceiling":      (0.95, 0.98, 1.00),
    "exit_color":   (0.15, 0.65, 0.55),
    "fog_color":    (0.90, 0.96, 1.00),
}

THEME_CANDY = {
    "name":         "Şeker Labirenti",
    "wall_side":    (1.00, 0.90, 0.94),
    "wall_accent":  (0.95, 0.45, 0.65),
    "wall_pattern": "dots",
    "wall_top":     (1.00, 0.95, 0.97),
    "floor_a":      (0.97, 0.93, 0.98),
    "floor_b":      (0.92, 0.85, 0.95),
    "floor_pattern": "checker",
    "ceiling":      (1.00, 0.97, 0.99),
    "exit_color":   (1.0, 0.75, 0.0),
    "fog_color":    (0.98, 0.92, 0.96),
}

THEME_SUNSHINE = {
    "name":         "Güneş Tarlası",
    "wall_side":    (1.00, 0.95, 0.80),
    "wall_accent":  (0.95, 0.60, 0.15),
    "wall_pattern": "frame",
    "wall_top":     (1.00, 0.98, 0.90),
    "floor_a":      (1.00, 0.96, 0.82),
    "floor_b":      (0.97, 0.88, 0.60),
    "floor_pattern": "diagonal",
    "ceiling":      (1.00, 0.99, 0.92),
    "exit_color":   (0.90, 0.25, 0.35),
    "fog_color":    (0.99, 0.95, 0.85),
}

# ─────────────────────────────────────────────
# Tüm temalar listesi (10 adet, hepsi açık renkli)
# ─────────────────────────────────────────────

THEMES = [
    THEME_STONE,
    THEME_MEADOW,
    THEME_ICE,
    THEME_LEMON,
    THEME_DESERT,
    THEME_LILAC,
    THEME_MINT,
    THEME_SAND_OCEAN,
    THEME_CANDY,
    THEME_SUNSHINE,
]


def get_random_theme():
    """Rastgele bir kaplama (tema) döndürür."""
    return random.choice(THEMES)


def get_theme(idx):
    """Belirli bir indeksteki temayı döndürür."""
    return THEMES[idx % len(THEMES)]


def get_floor_color(theme, r, c):
    """Hücre konumuna ve temanın desenine göre zemin rengini döndürür.

    Desenler:
      checker  : standart dama (varsayılan)
      stripes  : yatay şeritler (satıra göre)
      diagonal : çapraz bantlar (r+c üzerinden, daha kalın bantlar)
    """
    pattern = theme.get("floor_pattern", "checker")

    if pattern == "stripes":
        idx = r % 2
    elif pattern == "diagonal":
        idx = ((r + c) // 2) % 2
    else:  # checker
        idx = (r + c) % 2

    return theme["floor_a"] if idx == 0 else theme["floor_b"]


def get_wall_accent_color(theme):
    """Duvar üzerindeki şekil/desen için vurgu rengini döndürür."""
    return theme.get("wall_accent", theme["wall_top"])


def get_wall_pattern(theme):
    """Duvar deseninin türünü döndürür (stripe / diamond / cross / dots / frame)."""
    return theme.get("wall_pattern", "frame")