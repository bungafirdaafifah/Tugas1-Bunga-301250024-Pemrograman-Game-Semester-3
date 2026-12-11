"""
main.py
Program utama game 2D "Misi Mengumpulkan Oleh-Oleh Bandung".
Menggabungkan background Kota Bandung (Gedung Sate & jalanan),
kontrol pemain, makanan collectible, rintangan angkot, timer, nyawa,
skor, serta menu dan layar menang/kalah.
"""

import math
import os
import sys
import pygame

from items import ItemManager
from obstacle import ObstacleManager
from player import Player
from settings import (
    ACCENT_ORANGE,
    ACCENT_YELLOW,
    ASSETS_DIR,
    CHARACTERS,
    CLOUD_COLOR,
    DANGER_RED,
    FOOD_LIST,
    FPS,
    GAME_TIME_SECONDS,
    GEDUNG_SATE_ROOF,
    GEDUNG_SATE_SHADE,
    GEDUNG_SATE_WALL,
    GEDUNG_SATE_WINDOW,
    GRASS_COLOR,
    GROUND_Y,
    HEIGHT,
    INITIAL_LIVES,
    MOUNTAIN_FAR,
    MOUNTAIN_NEAR,
    PLATFORM_BODY,
    PLATFORM_BORDER,
    PLATFORM_TOP,
    PLATFORMS,
    PLAYER_HEIGHT,
    PLAYER_WIDTH,
    PRIMARY_GREEN,
    PRIMARY_GREEN_DARK,
    ROAD_COLOR,
    ROAD_LINE,
    SIDEWALK_COLOR,
    SKY_BOTTOM,
    SKY_TOP,
    TARGET_SCORE,
    TEXT_DARK,
    TEXT_MUTED,
    TITLE,
    TREE_LEAF_DARK,
    TREE_LEAF_LIGHT,
    TREE_TRUNK,
    UI_BORDER,
    UI_PANEL_BG,
    WHITE,
    WIDTH,
)


class FloatingText:
    """Teks notifikasi singkat yang melayang naik lalu menghilang (misal +20 Bandrek!)."""

    def __init__(self, text, x, y, color=PRIMARY_GREEN):
        self.text = text
        self.x = x
        self.y = float(y)
        self.color = color
        self.life = 1.0  # Durasi tampil dalam detik

    def update(self, dt):
        self.y -= 35 * dt
        self.life -= dt

    def draw(self, screen, font):
        if self.life <= 0:
            return
        surf = font.render(self.text, True, self.color)
        rect = surf.get_rect(center=(int(self.x), int(self.y)))
        # Kotak latar putih tipis agar teks selalu terbaca jelas
        bg = rect.inflate(10, 4)
        pygame.draw.rect(screen, WHITE, bg, border_radius=6)
        pygame.draw.rect(screen, self.color, bg, 1, border_radius=6)
        screen.blit(surf, rect)


def create_bandung_background():
    """
    Membuat satu Surface background Kota Bandung lengkap dengan:
    - Langit biru cerah & awan
    - Siluet pegunungan Bandung Utara
    - Landmark Gedung Sate dengan menara tusuk sate ikonik
    - Pepohonan rindang, trotoar, dan jalanan Kota Bandung
    """
    bg = pygame.Surface((WIDTH, HEIGHT))

    # 1. Gradasi langit
    for y in range(GROUND_Y):
        ratio = y / GROUND_Y
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
        b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
        pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))

    # 2. Awan cerah
    clouds = [(120, 85, 1.0), (410, 62, 0.85), (760, 95, 1.1)]
    for cx, cy, scale in clouds:
        w = int(48 * scale)
        h = int(26 * scale)
        pygame.draw.ellipse(bg, CLOUD_COLOR, (cx, cy, w * 2, h + 10))
        pygame.draw.ellipse(bg, CLOUD_COLOR, (cx + 18, cy - 14, w + 16, h + 14))
        pygame.draw.ellipse(bg, CLOUD_COLOR, (cx + 48, cy - 6, w, h + 8))

    # 3. Siluet Pegunungan Bandung (Tangkuban Perahu / Lembang)
    far_mountain = [
        (0, 390),
        (110, 300),
        (250, 335),
        (410, 265),
        (560, 275),
        (730, 325),
        (880, 285),
        (WIDTH, 340),
        (WIDTH, GROUND_Y),
        (0, GROUND_Y),
    ]
    pygame.draw.polygon(bg, MOUNTAIN_FAR, far_mountain)

    near_mountain = [
        (0, 420),
        (160, 355),
        (330, 395),
        (520, 350),
        (720, 390),
        (WIDTH, 355),
        (WIDTH, GROUND_Y),
        (0, GROUND_Y),
    ]
    pygame.draw.polygon(bg, MOUNTAIN_NEAR, near_mountain)

    # 4. Taman & Lahan Hijau di depan Gedung Sate
    pygame.draw.rect(bg, GRASS_COLOR, (0, 430, WIDTH, GROUND_Y - 430))

    # 5. Landmark Gedung Sate di tengah background
    gx = WIDTH // 2
    # Sayap kiri & kanan gedung
    pygame.draw.rect(bg, GEDUNG_SATE_WALL, (gx - 210, 330, 420, 115))
    pygame.draw.rect(bg, GEDUNG_SATE_SHADE, (gx - 210, 330, 420, 10))
    # Atap sayap kiri & kanan
    pygame.draw.polygon(
        bg,
        GEDUNG_SATE_ROOF,
        [(gx - 222, 332), (gx - 195, 302), (gx + 195, 302), (gx + 222, 332)],
    )
    # Bagian tengah gedung yang lebih tinggi
    pygame.draw.rect(bg, GEDUNG_SATE_WALL, (gx - 68, 268, 136, 177))
    pygame.draw.rect(bg, GEDUNG_SATE_SHADE, (gx - 74, 268, 148, 10))
    # Atap bertingkat menara tengah
    pygame.draw.polygon(
        bg,
        GEDUNG_SATE_ROOF,
        [(gx - 78, 270), (gx - 54, 238), (gx + 54, 238), (gx + 78, 270)],
    )
    pygame.draw.rect(bg, GEDUNG_SATE_WALL, (gx - 34, 214, 68, 26))
    pygame.draw.polygon(
        bg,
        GEDUNG_SATE_ROOF,
        [(gx - 42, 216), (gx, 188), (gx + 42, 216)],
    )
    # Ornamen Tusuk Sate Ikonik di puncak atap!
    pygame.draw.line(bg, (75, 65, 58), (gx, 188), (gx, 146), 4)
    for sy in (154, 162, 170, 178):
        pygame.draw.circle(bg, (238, 188, 62), (gx, sy), 4)

    # Jendela melengkung khas Gedung Sate
    for wx in range(gx - 190, gx - 78, 30):
        pygame.draw.rect(bg, GEDUNG_SATE_WINDOW, (wx, 355, 16, 32), border_radius=6)
        pygame.draw.rect(bg, GEDUNG_SATE_WINDOW, (wx, 400, 16, 28), border_radius=4)
    for wx in range(gx + 82, gx + 195, 30):
        pygame.draw.rect(bg, GEDUNG_SATE_WINDOW, (wx, 355, 16, 32), border_radius=6)
        pygame.draw.rect(bg, GEDUNG_SATE_WINDOW, (wx, 400, 16, 28), border_radius=4)
    # Pintu & jendela menara tengah
    for wx in (gx - 42, gx - 8, gx + 26):
        pygame.draw.rect(bg, GEDUNG_SATE_WINDOW, (wx, 290, 16, 34), border_radius=7)
    pygame.draw.rect(bg, GEDUNG_SATE_ROOF, (gx - 22, 396, 44, 49), border_radius=12)

    # 6. Pepohonan rindang khas jalanan Bandung (Dago / Diponegoro)
    tree_positions = [65, 175, 785, 895]
    for tx in tree_positions:
        pygame.draw.rect(bg, TREE_TRUNK, (tx - 8, 375, 16, 75))
        pygame.draw.circle(bg, TREE_LEAF_DARK, (tx - 18, 368), 26)
        pygame.draw.circle(bg, TREE_LEAF_DARK, (tx + 18, 368), 26)
        pygame.draw.circle(bg, TREE_LEAF_LIGHT, (tx, 344), 32)

    # Tiang lampu jalan klasik Bandung
    for lx in (250, 710):
        pygame.draw.rect(bg, (60, 68, 76), (lx - 3, 350, 6, 118))
        pygame.draw.circle(bg, (255, 240, 165), (lx, 346), 9)
        pygame.draw.circle(bg, (60, 68, 76), (lx, 346), 9, 2)

    # 7. Trotoar & Jalan Raya Kota Bandung
    pygame.draw.rect(bg, SIDEWALK_COLOR, (0, GROUND_Y - 22, WIDTH, 22))
    pygame.draw.line(bg, (185, 178, 165), (0, GROUND_Y - 22), (WIDTH, GROUND_Y - 22), 2)
    pygame.draw.rect(bg, ROAD_COLOR, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    pygame.draw.line(bg, (235, 235, 235), (0, GROUND_Y + 2), (WIDTH, GROUND_Y + 2), 3)

    # Garis marka jalan putus-putus
    for mx in range(20, WIDTH, 90):
        pygame.draw.rect(bg, ROAD_LINE, (mx, GROUND_Y + 48, 50, 8), border_radius=3)

    return bg


def draw_platforms(screen, platforms):
    """Menggambar platform tempat karakter melompat."""
    for plat in platforms:
        pygame.draw.rect(screen, PLATFORM_BODY, plat, border_radius=7)
        top_strip = pygame.Rect(plat.x, plat.y, plat.width, 9)
        pygame.draw.rect(screen, PLATFORM_TOP, top_strip, border_radius=6)
        pygame.draw.rect(screen, PLATFORM_BORDER, plat, 2, border_radius=7)


def draw_button(screen, rect, text, font, bg_color, hover_color, mouse_pos):
    """Menggambar tombol UI interaktif dan mengembalikan True jika mouse berada di atasnya."""
    hovered = rect.collidepoint(mouse_pos)
    color = hover_color if hovered else bg_color
    pygame.draw.rect(screen, color, rect, border_radius=12)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=12)
    text_surf = font.render(text, True, WHITE)
    screen.blit(text_surf, text_surf.get_rect(center=rect.center))
    return hovered


def load_heart_image():
    """Memuat ikon hati untuk tampilan nyawa jika tersedia."""
    path = os.path.join(ASSETS_DIR, "heart.png")
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.smoothscale(img, (26, 26))
        except pygame.error:
            return None
    return None


def draw_hud(screen, score, time_left, lives, heart_img, font, small_font):
    """Menampilkan panel Skor, Timer, Nyawa, dan shortcut Pause di atas layar."""
    # Panel Skor (kiri)
    score_panel = pygame.Rect(16, 12, 230, 52)
    pygame.draw.rect(screen, UI_PANEL_BG, score_panel, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, score_panel, 2, border_radius=12)

    score_text = font.render(f"Skor: {score} / {TARGET_SCORE}", True, TEXT_DARK)
    screen.blit(score_text, (score_panel.x + 14, score_panel.y + 6))

    # Progress bar target skor
    bar_bg = pygame.Rect(score_panel.x + 14, score_panel.y + 36, 200, 8)
    pygame.draw.rect(screen, (220, 224, 230), bar_bg, border_radius=4)
    progress = min(1.0, score / TARGET_SCORE)
    if progress > 0:
        bar_fill = pygame.Rect(bar_bg.x, bar_bg.y, int(bar_bg.width * progress), 8)
        pygame.draw.rect(screen, PRIMARY_GREEN, bar_fill, border_radius=4)

    # Panel Timer (tengah)
    timer_panel = pygame.Rect(WIDTH // 2 - 90, 12, 180, 52)
    pygame.draw.rect(screen, UI_PANEL_BG, timer_panel, border_radius=12)
    timer_border = DANGER_RED if time_left <= 10 else UI_BORDER
    pygame.draw.rect(screen, timer_border, timer_panel, 2, border_radius=12)

    secs = max(0, math.ceil(time_left))
    timer_color = DANGER_RED if secs <= 10 else TEXT_DARK
    timer_text = font.render(f"Waktu: {secs} dtk", True, timer_color)
    screen.blit(timer_text, timer_text.get_rect(center=timer_panel.center))

    # Panel Nyawa & Pause (kanan)
    lives_panel = pygame.Rect(WIDTH - 246, 12, 230, 52)
    pygame.draw.rect(screen, UI_PANEL_BG, lives_panel, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, lives_panel, 2, border_radius=12)

    nyawa_label = small_font.render("Nyawa:", True, TEXT_DARK)
    screen.blit(nyawa_label, (lives_panel.x + 12, lives_panel.y + 8))

    for i in range(INITIAL_LIVES):
        hx = lives_panel.x + 74 + i * 30
        hy = lives_panel.y + 6
        if i < lives:
            if heart_img is not None:
                screen.blit(heart_img, (hx, hy))
            else:
                pygame.draw.circle(screen, DANGER_RED, (hx + 12, hy + 12), 10)
        else:
            pygame.draw.circle(screen, (205, 208, 214), (hx + 12, hy + 12), 9, 2)

    pause_hint = small_font.render("[ESC] Pause  |  [E] Ambil", True, TEXT_MUTED)
    screen.blit(pause_hint, (lives_panel.x + 14, lives_panel.y + 32))


def load_character_previews():
    """Memuat gambar preview karakter cewek dan cowok untuk ditampilkan di Menu Utama."""
    previews = {}
    for key, data in CHARACTERS.items():
        path = os.path.join(ASSETS_DIR, data["image"])
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                previews[key] = pygame.transform.smoothscale(img, (44, 56))
            except pygame.error:
                previews[key] = None
        else:
            previews[key] = None
    return previews


def draw_menu(
    screen, background, char_previews, selected_char, title_font, font, small_font, mouse_pos
):
    """Menampilkan Menu Utama game lengkap dengan pilihan karakter Cewek & Cowok."""
    screen.blit(background, (0, 0))

    # Lapisan transparan tipis agar teks menu menonjol
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((25, 45, 55, 85))
    screen.blit(overlay, (0, 0))

    # Kartu Menu Utama
    card = pygame.Rect(WIDTH // 2 - 290, 42, 580, 516)
    pygame.draw.rect(screen, UI_PANEL_BG, card, border_radius=20)
    pygame.draw.rect(screen, PRIMARY_GREEN, card, 4, border_radius=20)

    # Judul Game
    title_surf = title_font.render("Misi Mengumpulkan", True, PRIMARY_GREEN_DARK)
    title_surf2 = title_font.render("Oleh-Oleh Bandung", True, ACCENT_ORANGE)
    screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 86)))
    screen.blit(title_surf2, title_surf2.get_rect(center=(WIDTH // 2, 128)))

    desc1 = small_font.render(
        "Kumpulkan jajanan khas Bandung hingga 100 poin dalam 60 detik!",
        True,
        TEXT_DARK,
    )
    screen.blit(desc1, desc1.get_rect(center=(WIDTH // 2, 165)))

    # Pilihan Karakter Cewek & Cowok
    pick_label = small_font.render("Pilih Karakter Pemain  [Tekan 1 / 2 atau Klik]:", True, TEXT_MUTED)
    screen.blit(pick_label, pick_label.get_rect(center=(WIDTH // 2, 194)))

    btn_girl = pygame.Rect(WIDTH // 2 - 215, 212, 200, 82)
    btn_boy = pygame.Rect(WIDTH // 2 + 15, 212, 200, 82)

    for key, rect, shortcut in (("cewe", btn_girl, "1"), ("cowo", btn_boy, "2")):
        is_selected = selected_char == key
        hovered = rect.collidepoint(mouse_pos)
        box_bg = (225, 246, 232) if is_selected else ((242, 246, 250) if hovered else WHITE)
        border_col = PRIMARY_GREEN if is_selected else (175, 185, 195)
        border_w = 3 if is_selected else 2

        pygame.draw.rect(screen, box_bg, rect, border_radius=14)
        pygame.draw.rect(screen, border_col, rect, border_w, border_radius=14)

        preview = char_previews.get(key)
        if preview is not None:
            screen.blit(preview, (rect.x + 14, rect.y + 13))
        else:
            color = (46, 134, 222) if key == "cewe" else (48, 168, 156)
            pygame.draw.circle(screen, color, (rect.x + 36, rect.centery), 18)

        info = CHARACTERS[key]
        name_surf = font.render(f"[{shortcut}] {info['label']}", True, TEXT_DARK)
        desc_surf = small_font.render(info["desc"], True, TEXT_MUTED)
        screen.blit(name_surf, (rect.x + 68, rect.y + 14))
        screen.blit(desc_surf, (rect.x + 68, rect.y + 42))

        if is_selected:
            badge_surf = small_font.render("Dipilih", True, PRIMARY_GREEN_DARK)
            screen.blit(badge_surf, (rect.x + 68, rect.y + 60))

    # Tombol-tombol Menu
    btn_start = pygame.Rect(WIDTH // 2 - 145, 314, 290, 48)
    btn_guide = pygame.Rect(WIDTH // 2 - 145, 374, 290, 48)
    btn_quit = pygame.Rect(WIDTH // 2 - 145, 434, 290, 44)

    draw_button(screen, btn_start, "Mulai Game  [Enter]", font, PRIMARY_GREEN, (58, 176, 100), mouse_pos)
    draw_button(screen, btn_guide, "Panduan Permainan  [G]", font, ACCENT_ORANGE, (248, 152, 62), mouse_pos)
    draw_button(screen, btn_quit, "Keluar  [Q]", font, (120, 128, 138), (95, 102, 112), mouse_pos)

    footer = small_font.render("Kontrol: Panah Kiri/Kanan, Space (Lompat), E (Ambil), ESC (Pause)", True, TEXT_MUTED)
    screen.blit(footer, footer.get_rect(center=(WIDTH // 2, 504)))

    return btn_girl, btn_boy, btn_start, btn_guide, btn_quit


def draw_guide(screen, background, item_manager, title_font, font, small_font, mouse_pos):
    """Menampilkan layar Panduan Permainan beserta daftar makanan dan poinnya."""
    screen.blit(background, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((25, 45, 55, 115))
    screen.blit(overlay, (0, 0))

    card = pygame.Rect(70, 40, WIDTH - 140, HEIGHT - 80)
    pygame.draw.rect(screen, UI_PANEL_BG, card, border_radius=20)
    pygame.draw.rect(screen, ACCENT_ORANGE, card, 4, border_radius=20)

    header = title_font.render("Panduan Permainan", True, PRIMARY_GREEN_DARK)
    screen.blit(header, header.get_rect(center=(WIDTH // 2, 82)))

    # Kolom Kiri: Kontrol & Aturan
    ctrl_title = font.render("Kontrol Keyboard:", True, ACCENT_ORANGE)
    screen.blit(ctrl_title, (110, 122))

    controls = [
        ("Panah Kiri / Kanan", "Berjalan ke kiri & kanan"),
        ("Space", "Melompat (naik platform / hindari angkot)"),
        ("E", "Mengambil item dari jarak dekat"),
        ("ESC", "Pause / lanjutkan permainan"),
        ("Enter", "Mulai game / main lagi"),
    ]
    for idx, (key_name, desc) in enumerate(controls):
        y_pos = 156 + idx * 26
        screen.blit(small_font.render(key_name, True, PRIMARY_GREEN_DARK), (110, y_pos))
        screen.blit(small_font.render(f": {desc}", True, TEXT_DARK), (242, y_pos))

    rule_title = font.render("Aturan Main:", True, ACCENT_ORANGE)
    screen.blit(rule_title, (110, 305))
    rules = [
        f"- Target skor adalah {TARGET_SCORE} poin dalam {GAME_TIME_SECONDS} detik.",
        f"- Pemain memiliki {INITIAL_LIVES} nyawa. Tertabrak angkot -1 nyawa.",
        "- Capai 100 poin sebelum waktu habis untuk MENANG!",
    ]
    for idx, line in enumerate(rules):
        surf = small_font.render(line, True, TEXT_DARK)
        screen.blit(surf, (110, 338 + idx * 26))

    # Kolom Kanan: Daftar 6 Makanan Khas Bandung
    food_title = font.render("6 Oleh-Oleh Bandung:", True, PRIMARY_GREEN_DARK)
    screen.blit(food_title, (535, 122))

    for idx, food in enumerate(FOOD_LIST):
        fy = 158 + idx * 46
        img = item_manager.images.get(food["id"])
        if img is not None:
            small_img = pygame.transform.smoothscale(img, (34, 34))
            screen.blit(small_img, (535, fy))
        else:
            pygame.draw.circle(screen, food["color"], (552, fy + 17), 15)

        label = small_font.render(f"{food['name']} : {food['points']} poin", True, TEXT_DARK)
        screen.blit(label, (582, fy + 8))

    btn_back = pygame.Rect(WIDTH // 2 - 120, HEIGHT - 108, 240, 46)
    draw_button(screen, btn_back, "Kembali  [ESC]", font, PRIMARY_GREEN, (58, 176, 100), mouse_pos)
    return btn_back


def draw_pause_overlay(screen, title_font, font, mouse_pos):
    """Menampilkan overlay saat game di-pause."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((20, 28, 36, 150))
    screen.blit(overlay, (0, 0))

    card = pygame.Rect(WIDTH // 2 - 210, 145, 420, 300)
    pygame.draw.rect(screen, UI_PANEL_BG, card, border_radius=18)
    pygame.draw.rect(screen, ACCENT_YELLOW, card, 4, border_radius=18)

    header = title_font.render("Permainan Dijeda", True, TEXT_DARK)
    screen.blit(header, header.get_rect(center=(WIDTH // 2, 195)))

    btn_resume = pygame.Rect(WIDTH // 2 - 135, 235, 270, 48)
    btn_restart = pygame.Rect(WIDTH // 2 - 135, 296, 270, 48)
    btn_menu = pygame.Rect(WIDTH // 2 - 135, 357, 270, 48)

    draw_button(screen, btn_resume, "Lanjutkan  [ESC]", font, PRIMARY_GREEN, (58, 176, 100), mouse_pos)
    draw_button(screen, btn_restart, "Ulangi Game  [R]", font, ACCENT_ORANGE, (248, 152, 62), mouse_pos)
    draw_button(screen, btn_menu, "Menu Utama  [M]", font, (120, 128, 138), (95, 102, 112), mouse_pos)

    return btn_resume, btn_restart, btn_menu


def draw_end_screen(
    screen, won, score, time_left, lives, lose_reason, title_font, font, small_font, mouse_pos
):
    """Menampilkan layar Menang atau layar Kalah beserta opsi bermain ulang."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((20, 28, 36, 165))
    screen.blit(overlay, (0, 0))

    border_color = PRIMARY_GREEN if won else DANGER_RED
    card = pygame.Rect(WIDTH // 2 - 250, 110, 500, 370)
    pygame.draw.rect(screen, UI_PANEL_BG, card, border_radius=20)
    pygame.draw.rect(screen, border_color, card, 4, border_radius=20)

    if won:
        heading = title_font.render("Wilujeng! Kamu Menang!", True, PRIMARY_GREEN_DARK)
        sub = small_font.render("Semua oleh-oleh Bandung berhasil dikumpulkan!", True, TEXT_DARK)
    else:
        heading = title_font.render("Yah, Kamu Kalah!", True, DANGER_RED)
        sub = small_font.render(lose_reason, True, TEXT_DARK)

    screen.blit(heading, heading.get_rect(center=(WIDTH // 2, 165)))
    screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 206)))

    # Ringkasan skor, waktu, dan nyawa
    stats_box = pygame.Rect(WIDTH // 2 - 175, 232, 350, 95)
    pygame.draw.rect(screen, (242, 246, 240), stats_box, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, stats_box, 1, border_radius=12)

    s1 = font.render(f"Skor Akhir : {score} / {TARGET_SCORE}", True, TEXT_DARK)
    s2 = small_font.render(f"Sisa Waktu : {max(0, math.ceil(time_left))} detik   |   Sisa Nyawa : {lives}", True, TEXT_MUTED)
    screen.blit(s1, s1.get_rect(center=(WIDTH // 2, 264)))
    screen.blit(s2, s2.get_rect(center=(WIDTH // 2, 300)))

    btn_replay = pygame.Rect(WIDTH // 2 - 140, 350, 280, 50)
    btn_menu = pygame.Rect(WIDTH // 2 - 140, 412, 280, 46)

    draw_button(screen, btn_replay, "Main Lagi  [Enter]", font, PRIMARY_GREEN, (58, 176, 100), mouse_pos)
    draw_button(screen, btn_menu, "Menu Utama  [M]", font, ACCENT_ORANGE, (248, 152, 62), mouse_pos)

    return btn_replay, btn_menu


def main():
    """Fungsi utama yang menjalankan loop permainan."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # Siapkan font sederhana bawaan sistem
    title_font = pygame.font.SysFont("arial", 38, bold=True)
    ui_font = pygame.font.SysFont("arial", 22, bold=True)
    small_font = pygame.font.SysFont("arial", 16)

    # Siapkan background, platform, preview karakter, dan ikon hati
    background = create_bandung_background()
    platforms = [pygame.Rect(x, y, w, h) for (x, y, w, h) in PLATFORMS]
    char_previews = load_character_previews()
    heart_img = load_heart_image()

    # Inisialisasi objek utama game
    selected_char = "cewe"
    player = Player(WIDTH // 2 - PLAYER_WIDTH // 2, GROUND_Y - PLAYER_HEIGHT, selected_char)
    item_manager = ItemManager()
    obstacle_manager = ObstacleManager()

    # Variabel status permainan
    state = "MENU"  # Pilihan: MENU, GUIDE, PLAYING, PAUSED, WIN, LOSE
    score = 0
    lives = INITIAL_LIVES
    time_left = float(GAME_TIME_SECONDS)
    lose_reason = ""
    floating_texts = []

    def start_new_game():
        """Mengatur ulang semua nilai untuk memulai permainan baru."""
        nonlocal score, lives, time_left, lose_reason, state
        score = 0
        lives = INITIAL_LIVES
        time_left = float(GAME_TIME_SECONDS)
        lose_reason = ""
        floating_texts.clear()
        player.set_character(selected_char)
        player.reset(WIDTH // 2 - PLAYER_WIDTH // 2, GROUND_Y - PLAYER_HEIGHT)
        item_manager.reset(platforms)
        obstacle_manager.reset()
        state = "PLAYING"

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        e_pressed = False

        # --- Penanganan Event (Keyboard & Mouse) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if state == "MENU":
                    if event.key in (pygame.K_1, pygame.K_LEFT):
                        selected_char = "cewe"
                    elif event.key in (pygame.K_2, pygame.K_RIGHT):
                        selected_char = "cowo"
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        start_new_game()
                    elif event.key == pygame.K_g:
                        state = "GUIDE"
                    elif event.key == pygame.K_q:
                        running = False

                elif state == "GUIDE":
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                        state = "MENU"

                elif state == "PLAYING":
                    if event.key == pygame.K_ESCAPE:
                        state = "PAUSED"
                    elif event.key == pygame.K_e:
                        e_pressed = True

                elif state == "PAUSED":
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                        state = "PLAYING"
                    elif event.key == pygame.K_r:
                        start_new_game()
                    elif event.key == pygame.K_m:
                        state = "MENU"

                elif state in ("WIN", "LOSE"):
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        start_new_game()
                    elif event.key == pygame.K_m:
                        state = "MENU"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "MENU":
                    btn_girl, btn_boy, btn_start, btn_guide, btn_quit = draw_menu(
                        screen,
                        background,
                        char_previews,
                        selected_char,
                        title_font,
                        ui_font,
                        small_font,
                        mouse_pos,
                    )
                    if btn_girl.collidepoint(mouse_pos):
                        selected_char = "cewe"
                    elif btn_boy.collidepoint(mouse_pos):
                        selected_char = "cowo"
                    elif btn_start.collidepoint(mouse_pos):
                        start_new_game()
                    elif btn_guide.collidepoint(mouse_pos):
                        state = "GUIDE"
                    elif btn_quit.collidepoint(mouse_pos):
                        running = False

                elif state == "GUIDE":
                    btn_back = draw_guide(
                        screen, background, item_manager, title_font, ui_font, small_font, mouse_pos
                    )
                    if btn_back.collidepoint(mouse_pos):
                        state = "MENU"

                elif state == "PAUSED":
                    btn_resume, btn_restart, btn_menu = draw_pause_overlay(
                        screen, title_font, ui_font, mouse_pos
                    )
                    if btn_resume.collidepoint(mouse_pos):
                        state = "PLAYING"
                    elif btn_restart.collidepoint(mouse_pos):
                        start_new_game()
                    elif btn_menu.collidepoint(mouse_pos):
                        state = "MENU"

                elif state in ("WIN", "LOSE"):
                    btn_replay, btn_menu = draw_end_screen(
                        screen,
                        state == "WIN",
                        score,
                        time_left,
                        lives,
                        lose_reason,
                        title_font,
                        ui_font,
                        small_font,
                        mouse_pos,
                    )
                    if btn_replay.collidepoint(mouse_pos):
                        start_new_game()
                    elif btn_menu.collidepoint(mouse_pos):
                        state = "MENU"

        # --- Logika Gameplay ---
        if state == "PLAYING":
            current_time = pygame.time.get_ticks()
            time_left -= dt

            player.update(platforms)
            item_manager.update(current_time, platforms)
            obstacle_manager.update(current_time)

            # Cek pengambilan makanan oleh pemain
            collected = item_manager.collect_items(player.rect, e_pressed)
            for item in collected:
                score += item.points
                floating_texts.append(
                    FloatingText(
                        f"+{item.points} {item.name}!",
                        item.rect.centerx,
                        item.rect.top,
                        PRIMARY_GREEN_DARK,
                    )
                )

            # Cek tabrakan dengan angkot
            if not player.is_invincible() and obstacle_manager.check_collision(player.rect):
                lives -= 1
                player.trigger_invincible()
                floating_texts.append(
                    FloatingText("-1 Nyawa!", player.rect.centerx, player.rect.top, DANGER_RED)
                )

            # Perbarui animasi teks mengambang
            for ft in floating_texts:
                ft.update(dt)
            floating_texts = [ft for ft in floating_texts if ft.life > 0]

            # Cek kondisi Menang dan Kalah
            if score >= TARGET_SCORE:
                state = "WIN"
            elif lives <= 0:
                lose_reason = "Nyawa kamu habis karena tertabrak angkot!"
                state = "LOSE"
            elif time_left <= 0:
                time_left = 0
                lose_reason = "Waktu 60 detik habis sebelum target 100 poin tercapai."
                state = "LOSE"

        # --- Penggambaran Layar (Rendering) ---
        if state == "MENU":
            draw_menu(
                screen,
                background,
                char_previews,
                selected_char,
                title_font,
                ui_font,
                small_font,
                mouse_pos,
            )

        elif state == "GUIDE":
            draw_guide(screen, background, item_manager, title_font, ui_font, small_font, mouse_pos)

        else:
            # Gambar area permainan (untuk PLAYING, PAUSED, WIN, dan LOSE)
            screen.blit(background, (0, 0))
            draw_platforms(screen, platforms)
            item_manager.draw(screen, player.rect, small_font)
            obstacle_manager.draw(screen)
            player.draw(screen)

            for ft in floating_texts:
                ft.draw(screen, small_font)

            draw_hud(screen, score, time_left, lives, heart_img, ui_font, small_font)

            if state == "PAUSED":
                draw_pause_overlay(screen, title_font, ui_font, mouse_pos)
            elif state == "WIN":
                draw_end_screen(
                    screen,
                    True,
                    score,
                    time_left,
                    lives,
                    lose_reason,
                    title_font,
                    ui_font,
                    small_font,
                    mouse_pos,
                )
            elif state == "LOSE":
                draw_end_screen(
                    screen,
                    False,
                    score,
                    time_left,
                    lives,
                    lose_reason,
                    title_font,
                    ui_font,
                    small_font,
                    mouse_pos,
                )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
