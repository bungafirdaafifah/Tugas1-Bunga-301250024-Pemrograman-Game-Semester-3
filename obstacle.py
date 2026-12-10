"""
obstacle.py
Mengatur rintangan berupa Angkot Kota Bandung yang melaju dari kiri dan kanan jalan.
"""

import os
import random
import pygame
from settings import (
    ANGKOT_HEIGHT,
    ANGKOT_MAX_SPEED,
    ANGKOT_MIN_SPEED,
    ANGKOT_SPAWN_INTERVAL_MS,
    ANGKOT_WIDTH,
    ASSETS_DIR,
    GROUND_Y,
    MAX_ANGKOT_ON_SCREEN,
    WIDTH,
)


class Angkot:
    """Kelas rintangan angkot Bandung yang bergerak di jalan."""

    def __init__(self, x, y, speed, direction, image=None):
        self.rect = pygame.Rect(x, y, ANGKOT_WIDTH, ANGKOT_HEIGHT)
        self.speed = speed
        self.direction = direction  # 1 = ke kanan, -1 = ke kiri
        self.image = image

    def update(self):
        """Menggerakkan angkot sesuai arah laju."""
        self.rect.x += int(self.speed * self.direction)

    def is_off_screen(self):
        """Mengecek apakah angkot sudah keluar sepenuhnya dari layar."""
        return self.rect.right < -30 or self.rect.left > WIDTH + 30

    def hitbox(self):
        """
        Area tabrakan sedikit diperkecil agar lebih adil saat pemain
        melompati bagian atap atau bumper angkot.
        """
        return self.rect.inflate(-16, -10)

    def draw(self, screen):
        """Menggambar sprite angkot atau bentuk placeholder sederhana."""
        if self.image is not None:
            screen.blit(self.image, self.rect)
        else:
            # Placeholder sederhana angkot hijau-krem khas Bandung
            pygame.draw.rect(screen, (44, 164, 84), self.rect, border_radius=10)
            top_rect = pygame.Rect(self.rect.x + 4, self.rect.y + 4, self.rect.width - 8, 18)
            pygame.draw.rect(screen, (246, 238, 200), top_rect, border_radius=6)
            pygame.draw.circle(screen, (35, 38, 45), (self.rect.x + 24, self.rect.bottom - 4), 10)
            pygame.draw.circle(
                screen, (35, 38, 45), (self.rect.right - 24, self.rect.bottom - 4), 10
            )


class ObstacleManager:
    """Mengelola kemunculan, pergerakan, dan tabrakan semua angkot."""

    def __init__(self):
        self.angkots = []
        self.last_spawn_time = 0
        self.image_right = None
        self.image_left = None
        self._load_image()

    def _load_image(self):
        """Memuat gambar PNG angkot dari folder assets/ satu kali."""
        path = os.path.join(ASSETS_DIR, "angkot.png")
        if os.path.exists(path):
            try:
                loaded = pygame.image.load(path).convert_alpha()
                self.image_right = pygame.transform.smoothscale(
                    loaded, (ANGKOT_WIDTH, ANGKOT_HEIGHT)
                )
                self.image_left = pygame.transform.flip(self.image_right, True, False)
            except pygame.error:
                self.image_right = None
                self.image_left = None

    def reset(self):
        """Menghapus semua angkot saat game dimulai ulang."""
        self.angkots.clear()
        self.last_spawn_time = pygame.time.get_ticks()

    def spawn_angkot(self):
        """Memunculkan angkot baru dari sisi kiri atau kanan secara acak."""
        direction = random.choice([1, -1])
        speed = random.uniform(ANGKOT_MIN_SPEED, ANGKOT_MAX_SPEED)
        y = GROUND_Y - ANGKOT_HEIGHT

        if direction == 1:
            x = -ANGKOT_WIDTH - 10
            img = self.image_right
        else:
            x = WIDTH + 10
            img = self.image_left

        # Hindari memunculkan angkot terlalu dekat dengan angkot lain di sisi yang sama
        new_rect = pygame.Rect(x, y, ANGKOT_WIDTH, ANGKOT_HEIGHT)
        for existing in self.angkots:
            if new_rect.colliderect(existing.rect.inflate(90, 0)):
                return

        self.angkots.append(Angkot(x, y, speed, direction, img))

    def update(self, current_time):
        """Memperbarui semua angkot dan memunculkan angkot baru sesuai interval."""
        if (
            len(self.angkots) < MAX_ANGKOT_ON_SCREEN
            and current_time - self.last_spawn_time >= ANGKOT_SPAWN_INTERVAL_MS
        ):
            self.spawn_angkot()
            self.last_spawn_time = current_time

        for angkot in self.angkots:
            angkot.update()

        self.angkots = [a for a in self.angkots if not a.is_off_screen()]

    def check_collision(self, player_rect):
        """Mengembalikan True jika pemain menabrak salah satu angkot."""
        for angkot in self.angkots:
            if player_rect.colliderect(angkot.hitbox()):
                return True
        return False

    def draw(self, screen):
        """Menggambar seluruh angkot yang ada di layar."""
        for angkot in self.angkots:
            angkot.draw(screen)
