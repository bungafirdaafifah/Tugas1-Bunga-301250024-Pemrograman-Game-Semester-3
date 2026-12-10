"""
items.py
Mengatur 6 jenis makanan/oleh-oleh khas Kota Bandung yang muncul secara acak,
animasi mengambang sederhana, dan sistem pengambilan item (sentuh atau tekan E).
"""

import math
import os
import random
import pygame
from settings import (
    ASSETS_DIR,
    FOOD_LIST,
    GROUND_Y,
    ITEM_SIZE,
    ITEM_SPAWN_INTERVAL_MS,
    MAX_ITEMS_ON_SCREEN,
    PICKUP_E_RADIUS,
    WIDTH,
)


class FoodItem:
    """Merepresentasikan satu item makanan khas Bandung di area permainan."""

    def __init__(self, food_data, x, y, image=None):
        self.food_id = food_data["id"]
        self.name = food_data["name"]
        self.points = food_data["points"]
        self.color = food_data["color"]
        self.image = image

        self.rect = pygame.Rect(x, y, ITEM_SIZE, ITEM_SIZE)
        self.base_y = y
        self.phase = random.uniform(0, math.pi * 2)

    def get_draw_y(self):
        """Menghitung posisi Y dengan efek melayang halus naik-turun."""
        offset = math.sin(pygame.time.get_ticks() * 0.005 + self.phase) * 4
        return int(self.base_y + offset)

    def draw(self, screen, small_font, show_e_hint=False):
        """Menggambar makanan (PNG atau placeholder) beserta petunjuk singkat."""
        draw_y = self.get_draw_y()

        # Bayangan lembut transparan di bawah makanan
        shadow_surf = pygame.Surface((ITEM_SIZE - 16, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (40, 45, 55, 85), shadow_surf.get_rect())
        screen.blit(shadow_surf, (self.rect.x + 8, self.base_y + ITEM_SIZE - 4))

        if self.image is not None:
            screen.blit(self.image, (self.rect.x, draw_y))
        else:
            # Placeholder bentuk sederhana jika PNG belum tersedia
            center = (self.rect.centerx, draw_y + ITEM_SIZE // 2)
            pygame.draw.circle(screen, self.color, center, ITEM_SIZE // 2 - 2)
            pygame.draw.circle(screen, (255, 255, 255), center, ITEM_SIZE // 2 - 2, 2)

        # Label poin kecil di atas item (dijaga agar tidak keluar batas layar)
        if show_e_hint:
            hint_surf = small_font.render(f"[E] {self.name} (+{self.points})", True, (30, 35, 42))
            badge_w = hint_surf.get_width() + 12
            badge_x = max(6, min(WIDTH - badge_w - 6, self.rect.centerx - badge_w // 2))
            badge = pygame.Rect(badge_x, draw_y - 24, badge_w, 20)
            pygame.draw.rect(screen, (255, 245, 190), badge, border_radius=6)
            pygame.draw.rect(screen, (210, 145, 40), badge, 1, border_radius=6)
            screen.blit(hint_surf, (badge.x + 6, badge.y + 2))
        else:
            pts_surf = small_font.render(f"+{self.points}", True, (255, 255, 255))
            badge_w = pts_surf.get_width() + 10
            badge_x = max(6, min(WIDTH - badge_w - 6, self.rect.centerx - badge_w // 2))
            badge = pygame.Rect(badge_x, draw_y - 18, badge_w, 16)
            pygame.draw.rect(screen, (46, 152, 86), badge, border_radius=6)
            screen.blit(pts_surf, (badge.x + 5, badge.y + 1))


class ItemManager:
    """Mengelola kemunculan (spawn) dan pengambilan makanan oleh pemain."""

    def __init__(self):
        self.items = []
        self.last_spawn_time = 0
        self.images = {}
        self._load_all_images()

    def _load_all_images(self):
        """Memuat semua gambar PNG makanan dari folder assets/ satu kali."""
        for food in FOOD_LIST:
            path = os.path.join(ASSETS_DIR, food["image"])
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    self.images[food["id"]] = pygame.transform.smoothscale(
                        img, (ITEM_SIZE, ITEM_SIZE)
                    )
                except pygame.error:
                    self.images[food["id"]] = None
            else:
                self.images[food["id"]] = None

    def reset(self, platforms):
        """Membersihkan item lama dan langsung memunculkan 3 item awal."""
        self.items.clear()
        self.last_spawn_time = pygame.time.get_ticks()
        for _ in range(3):
            self.spawn_item(platforms)

    def spawn_item(self, platforms):
        """Memunculkan satu makanan secara acak di jalan atau di atas platform."""
        food_data = random.choice(FOOD_LIST)
        image = self.images.get(food_data["id"])

        # Pilih lokasi spawn secara acak: 50% di jalan, 50% di atas platform
        for _ in range(10):
            if platforms and random.random() < 0.5:
                plat = random.choice(platforms)
                x = random.randint(plat.left + 10, max(plat.left + 10, plat.right - ITEM_SIZE - 10))
                y = plat.top - ITEM_SIZE - 6
            else:
                x = random.randint(40, WIDTH - ITEM_SIZE - 40)
                y = GROUND_Y - ITEM_SIZE - 6

            candidate_rect = pygame.Rect(x, y, ITEM_SIZE, ITEM_SIZE)
            # Hindari tumpang tindih dengan item yang sudah ada
            if not any(candidate_rect.colliderect(it.rect.inflate(20, 20)) for it in self.items):
                self.items.append(FoodItem(food_data, x, y, image))
                return

        # Jika masih padat, tetap tempatkan di posisi terakhir yang dihitung
        self.items.append(FoodItem(food_data, x, y, image))

    def update(self, current_time, platforms):
        """Memunculkan makanan baru secara berkala hingga batas maksimal di layar."""
        if (
            len(self.items) < MAX_ITEMS_ON_SCREEN
            and current_time - self.last_spawn_time >= ITEM_SPAWN_INTERVAL_MS
        ):
            self.spawn_item(platforms)
            self.last_spawn_time = current_time

    def collect_items(self, player_rect, e_pressed):
        """
        Mengecek makanan yang diambil pemain.
        Pemain bisa mengambil dengan langsung menyentuh item ATAU menekan tombol E saat dekat.
        Mengembalikan daftar item yang berhasil diambil.
        """
        collected = []
        remaining = []

        for item in self.items:
            touched = player_rect.colliderect(item.rect)
            dist = math.hypot(
                player_rect.centerx - item.rect.centerx,
                player_rect.centery - item.rect.centery,
            )
            picked_by_e = e_pressed and dist <= PICKUP_E_RADIUS

            if touched or picked_by_e:
                collected.append(item)
            else:
                remaining.append(item)

        self.items = remaining
        return collected

    def draw(self, screen, player_rect, small_font):
        """Menggambar seluruh makanan yang sedang muncul di layar."""
        for item in self.items:
            dist = math.hypot(
                player_rect.centerx - item.rect.centerx,
                player_rect.centery - item.rect.centery,
            )
            show_hint = dist <= PICKUP_E_RADIUS + 20
            item.draw(screen, small_font, show_e_hint=show_hint)
