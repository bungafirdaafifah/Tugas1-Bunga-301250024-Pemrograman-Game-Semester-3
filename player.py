"""
player.py
Mengatur karakter pemain: posisi, gerakan kiri/kanan, lompatan,
gravitasi, tabrakan dengan platform, serta tampilan sprite/placeholder.
"""

import os
import pygame
from settings import (
    ASSETS_DIR,
    CHARACTERS,
    GROUND_Y,
    GRAVITY,
    INVINCIBLE_TIME_MS,
    PLAYER_HEIGHT,
    PLAYER_JUMP,
    PLAYER_SPEED,
    PLAYER_WIDTH,
    WIDTH,
)


class Player:
    """Kelas untuk mengendalikan karakter pemain (cewek atau cowok)."""

    def __init__(self, x, y, character="cewe"):
        self.rect = pygame.Rect(x, y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.vel_y = 0.0
        self.on_ground = False
        self.facing_right = True
        self.invincible_until = 0
        self.character = character

        # Muat gambar karakter PNG transparan jika tersedia
        self.image_right = None
        self.image_left = None
        self._load_image()

    def set_character(self, character):
        """Mengganti karakter pemain (cewe / cowo) dan memuat ulang gambarnya."""
        if character in CHARACTERS:
            self.character = character
            self._load_image()

    def _load_image(self):
        """Memuat gambar karakter dari folder assets/, atau gunakan placeholder jika gagal."""
        filename = CHARACTERS.get(self.character, {}).get("image", "player.png")
        image_path = os.path.join(ASSETS_DIR, filename)
        if not os.path.exists(image_path):
            image_path = os.path.join(ASSETS_DIR, "player.png")

        self.image_right = None
        self.image_left = None
        if os.path.exists(image_path):
            try:
                loaded = pygame.image.load(image_path).convert_alpha()
                self.image_right = pygame.transform.smoothscale(
                    loaded, (PLAYER_WIDTH, PLAYER_HEIGHT)
                )
                self.image_left = pygame.transform.flip(self.image_right, True, False)
            except pygame.error:
                self.image_right = None
                self.image_left = None

    def reset(self, x, y):
        """Mengembalikan posisi dan status pemain saat game dimulai ulang."""
        self.rect.x = x
        self.rect.y = y
        self.vel_y = 0.0
        self.on_ground = False
        self.facing_right = True
        self.invincible_until = 0

    def is_invincible(self):
        """Mengecek apakah pemain sedang dalam masa kebal sesaat."""
        return pygame.time.get_ticks() < self.invincible_until

    def trigger_invincible(self):
        """Mengaktifkan efek kebal sesaat setelah tertabrak angkot."""
        self.invincible_until = pygame.time.get_ticks() + INVINCIBLE_TIME_MS

    def update(self, platforms):
        """Memperbarui gerakan horizontal, lompatan, gravitasi, dan pijakan."""
        keys = pygame.key.get_pressed()

        # --- Gerakan Kiri & Kanan ---
        dx = 0
        if keys[pygame.K_LEFT]:
            dx = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT]:
            dx = PLAYER_SPEED
            self.facing_right = True

        self.rect.x += int(dx)

        # Batasi agar pemain tidak keluar dari layar kiri atau kanan
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

        # --- Lompatan (Space) ---
        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel_y = PLAYER_JUMP
            self.on_ground = False

        # --- Gravitasi & Gerakan Vertikal ---
        prev_bottom = self.rect.bottom
        self.vel_y = min(self.vel_y + GRAVITY, 16)
        self.rect.y += int(self.vel_y)
        self.on_ground = False

        # Cek pijakan pada platform (hanya mendarat saat jatuh ke bawah)
        if self.vel_y >= 0:
            for plat in platforms:
                if self.rect.colliderect(plat) and prev_bottom <= plat.top + 12:
                    self.rect.bottom = plat.top
                    self.vel_y = 0
                    self.on_ground = True
                    break

        # Cek pijakan pada jalan utama (GROUND_Y)
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

    def draw(self, screen):
        """Menggambar karakter pemain ke layar."""
        # Efek berkedip saat sedang kebal sesaat setelah tertabrak
        if self.is_invincible() and (pygame.time.get_ticks() // 120) % 2 == 0:
            return

        if self.image_right is not None:
            sprite = self.image_right if self.facing_right else self.image_left
            screen.blit(sprite, self.rect)
        else:
            # Placeholder bentuk sederhana jika gambar PNG belum tersedia
            head_center = (self.rect.centerx, self.rect.y + 17)
            if self.character == "cowo":
                body_rect = pygame.Rect(
                    self.rect.x + 10, self.rect.y + 22, self.rect.width - 20, self.rect.height - 22
                )
                pygame.draw.rect(screen, (48, 168, 156), body_rect, border_radius=8)
                pygame.draw.circle(screen, (252, 214, 180), head_center, 14)
                pygame.draw.arc(
                    screen,
                    (242, 142, 46),
                    (self.rect.centerx - 14, self.rect.y, 28, 22),
                    0,
                    3.14,
                    5,
                )
            else:
                body_rect = pygame.Rect(
                    self.rect.x + 10, self.rect.y + 24, self.rect.width - 20, self.rect.height - 24
                )
                pygame.draw.rect(screen, (232, 244, 255), body_rect, border_radius=8)
                pygame.draw.circle(screen, (46, 134, 222), head_center, 17)
                pygame.draw.ellipse(
                    screen,
                    (46, 134, 222),
                    (self.rect.centerx - 16, self.rect.y + 22, 32, 18),
                )
                pygame.draw.circle(screen, (252, 214, 182), head_center, 11)
