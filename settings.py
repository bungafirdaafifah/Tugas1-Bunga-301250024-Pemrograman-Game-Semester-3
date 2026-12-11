"""
settings.py
Berisi seluruh pengaturan, konstanta, warna, dan data makanan
untuk game "Misi Mengumpulkan Oleh-Oleh Bandung".
"""

import os

# --- Pengaturan Layar & Window ---
WIDTH = 960
HEIGHT = 600
FPS = 60
TITLE = "Misi Mengumpulkan Oleh-Oleh Bandung"

# --- Path Folder Aset ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# --- Palet Warna (Cerah & Nyaman Dilihat) ---
WHITE = (255, 255, 255)
BLACK = (30, 30, 35)
GRAY = (140, 145, 155)
LIGHT_GRAY = (230, 234, 240)

# Warna Langit & Pemandangan Kota Bandung
SKY_TOP = (110, 195, 245)
SKY_BOTTOM = (195, 232, 252)
MOUNTAIN_FAR = (132, 174, 188)
MOUNTAIN_NEAR = (96, 150, 140)
CLOUD_COLOR = (252, 253, 255)

# Warna Gedung Sate & Jalanan
GEDUNG_SATE_WALL = (246, 241, 227)
GEDUNG_SATE_SHADE = (224, 215, 195)
GEDUNG_SATE_ROOF = (168, 78, 52)
GEDUNG_SATE_WINDOW = (92, 128, 148)
GRASS_COLOR = (102, 184, 92)
SIDEWALK_COLOR = (218, 212, 198)
ROAD_COLOR = (72, 78, 88)
ROAD_LINE = (248, 212, 76)
TREE_TRUNK = (128, 86, 56)
TREE_LEAF_LIGHT = (98, 192, 92)
TREE_LEAF_DARK = (68, 158, 72)

# Warna Platform (Kanopi / Meja Jajanan Bandung)
PLATFORM_TOP = (212, 122, 62)
PLATFORM_BODY = (168, 92, 46)
PLATFORM_BORDER = (115, 58, 28)

# Warna UI & Teks
UI_PANEL_BG = (255, 252, 242)
UI_BORDER = (65, 115, 85)
PRIMARY_GREEN = (46, 152, 86)
PRIMARY_GREEN_DARK = (32, 118, 64)
ACCENT_ORANGE = (238, 132, 42)
ACCENT_YELLOW = (248, 200, 56)
DANGER_RED = (218, 64, 64)
TEXT_DARK = (38, 44, 52)
TEXT_MUTED = (95, 105, 118)

# --- Pengaturan Fisika & Lantai ---
GROUND_Y = 490          # Posisi Y permukaan jalan/trotoar tempat berdiri
GRAVITY = 0.8           # Gravitasi jatuh pemain

#Daftar platform (x, y, lebar, tinggi) agar terasa seperti 2D platformer
PLATFORMS = [
    (80, 385, 200, 22),    # Platform kiri
    (680, 385, 200, 22),   # Platform kanan
    (370, 330, 220, 22),   # Platform tengah atas
]

# --- Pengaturan Pemain ---
PLAYER_WIDTH = 56
PLAYER_HEIGHT = 72
PLAYER_SPEED = 5.5
PLAYER_JUMP = -16.5
INVINCIBLE_TIME_MS = 1500  # Waktu kebal sesaat setelah tertabrak angkot (1.5 detik)

# Pilihan karakter pemain (cewek & cowok)
CHARACTERS = {
    "cewe": {
        "label": "Cewek",
        "desc": "Hijab Biru",
        "image": "player_girl.png",
    },
    "cowo": {
        "label": "Cowok",
        "desc": "Topi Oranye",
        "image": "player_boy.png",
    },
}

# --- Pengaturan Gameplay ---
GAME_TIME_SECONDS = 60  # Timer permainan 60 detik
TARGET_SCORE = 100      # Target skor untuk menang
INITIAL_LIVES = 3       # Nyawa awal pemain

# --- Pengaturan Makanan (Oleh-Oleh Bandung) ---
ITEM_SIZE = 44
MAX_ITEMS_ON_SCREEN = 5
ITEM_SPAWN_INTERVAL_MS = 1700
PICKUP_E_RADIUS = 80    # Jarak tambahan jika pemain menekan tombol E

# 6 jenis makanan khas Bandung beserta nilai poin dan warna placeholder
FOOD_LIST = [
    {
        "id": "seblak",
        "name": "Seblak",
        "points": 10,
        "image": "seblak.png",
        "color": (225, 70, 55),
    },
    {
        "id": "bandrek",
        "name": "Bandrek",
        "points": 20,
        "image": "bandrek.png",
        "color": (165, 98, 48),
    },
    {
        "id": "peuyeum",
        "name": "Peuyeum Bandung",
        "points": 10,
        "image": "peuyeum.png",
        "color": (240, 212, 92),
    },
    {
        "id": "combro",
        "name": "Combro",
        "points": 20,
        "image": "combro.png",
        "color": (185, 118, 52),
    },
    {
        "id": "misro",
        "name": "Misro",
        "points": 20,
        "image": "misro.png",
        "color": (132, 74, 38),
    },
    {
        "id": "batagor",
        "name": "Batagor",
        "points": 30,
        "image": "batagor.png",
        "color": (235, 165, 58),
    },
]

# --- Pengaturan Rintangan (Angkot Bandung) ---
ANGKOT_WIDTH = 104
ANGKOT_HEIGHT = 60
ANGKOT_SPAWN_INTERVAL_MS = 2300
ANGKOT_MIN_SPEED = 3.5
ANGKOT_MAX_SPEED = 6.2
MAX_ANGKOT_ON_SCREEN = 3
