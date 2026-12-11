# Misi Mengumpulkan Oleh-Oleh Bandung

Game platformer 2D sederhana bertema Kota Bandung yang dibuat menggunakan **Python** dan **Pygame**. Game ini dirancang agar mudah dipahami oleh mahasiswa pemula pada mata kuliah Pemrograman Game.

## Konsep Permainan

Pemain mengendalikan karakter yang menjelajahi suasana Kota Bandung (lengkap dengan landmark Gedung Sate, pepohonan, dan jalanan kota) untuk mengumpulkan makanan khas dan oleh-oleh Bandung sambil menghindari angkot yang melintas.

- **Target Skor:** 100 poin
- **Waktu Bermain:** 60 detik
- **Nyawa Awal:** 3 nyawa
- **Kondisi Menang:** Mencapai skor minimal 100 poin sebelum waktu habis.
- **Kondisi Kalah:** Nyawa habis tertabrak angkot atau waktu 60 detik habis sebelum target tercapai.

## Daftar Makanan & Poin

| No | Makanan Khas Bandung | Nilai Poin |
|----|----------------------|------------|
| 1  | Seblak               | 10 poin    |
| 2  | Bandrek              | 20 poin    |
| 3  | Peuyeum Bandung      | 10 poin    |
| 4  | Combro               | 20 poin    |
| 5  | Misro                | 20 poin    |
| 6  | Batagor              | 30 poin    |

## Kontrol Keyboard

- **1 / 2** (di Menu Utama) : Memilih karakter **Cewek (Hijab Biru)** atau **Cowok (Topi Oranye)** (bisa juga diklik langsung)
- **Panah Kiri (`←`)** : Bergerak ke kiri
- **Panah Kanan (`→`)** : Bergerak ke kanan
- **Space** : Melompat
- **E** : Mengambil makanan dari jarak dekat (menyentuh item langsung juga akan mengambilnya)
- **ESC** : Pause / lanjutkan permainan
- **Enter** : Memulai game dari menu utama atau bermain ulang setelah menang/kalah

## Struktur Folder

```text
Game_Oleh-oleh_Bandung/
├── main.py           # Program utama, gameplay loop, skor, timer, menu & layar menang/kalah
├── player.py         # Karakter pemain, pergerakan, gravitasi, dan lompatan
├── items.py          # Sistem 6 makanan collectible dan perhitungan poin
├── obstacle.py       # Sistem rintangan angkot Kota Bandung
├── settings.py       # Konfigurasi layar, warna, fisika, dan data makanan
├── assets/           # Gambar PNG transparan (karakter, makanan, angkot, ikon hati)
├── requirements.txt  # Daftar library Python yang dibutuhkan
└── README.md         # Petunjuk instalasi dan cara memainkan game
```

## Cara Instalasi & Menjalankan Game

1. Pastikan Python 3 sudah terpasang di komputer Anda (cek dengan `python --version`).
2. Buka terminal / Command Prompt di folder proyek ini.
3. Install library Pygame (`pygame-ce` direkomendasikan untuk Python terbaru seperti Python 3.13/3.14, atau `pygame` untuk Python 3.10–3.12):
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan game:
   ```bash
   python main.py
   ```

> **Catatan:** Jika gambar di folder `assets/` tidak ditemukan, game tetap dapat dijalankan menggunakan bentuk placeholder sederhana bawaan Pygame.
