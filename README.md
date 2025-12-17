# Strategic Stack 4: AI-Powered Board Game 🎮

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Pygame](https://img.shields.io/badge/Library-Pygame-yellow)
![Multiprocessing](https://img.shields.io/badge/Feature-Multiprocessing-green)

Sebuah implementasi permainan strategi papan berbasis **Python (Pygame)** yang merupakan variasi unik dari *Connect 4*. Proyek ini dilengkapi dengan **AI cerdas** yang menggunakan algoritma pencarian heuristik dan optimasi **multiprocessing** untuk kinerja tinggi.

---

## Fitur Utama

### 1. Mekanik Unik: "Stacking & Overwrite"
Berbeda dengan game *4-in-a-row* klasik, game ini dimainkan di papan **9x9** dengan kartu bernilai 1-9.
* **Aturan Tumpuk (Stacking):** Pemain dapat menimpa kartu lawan di papan jika nilai kartu yang dimainkan lebih besar dari kartu yang ada.
* [cite_start]**Strategi Dinamis:** Posisi yang "aman" bisa direbut kembali oleh lawan, menciptakan lapisan strategi yang lebih dalam[cite: 1].

### 2. High-Performance AI (Multiprocessing)
Game ini menggunakan pendekatan *Parallel Processing* untuk kecerdasan buatannya:
* **Python Multiprocessing:** Menggunakan `multiprocessing.Pool` untuk memecah evaluasi langkah ke seluruh core CPU yang tersedia.
* [cite_start]**Responsif:** Kalkulasi AI dipisahkan dari *Main Thread* (UI), sehingga antarmuka permainan tetap lancar (tidak *freeze*) saat AI sedang "berpikir"[cite: 2].

### 3. Developer Tools Suite
Proyek ini menyertakan alat bantu riset untuk pengembangan algoritma:
* **Heuristic Lab (`heuristic_lab.py`):** Modul khusus untuk "membedah" keputusan AI. [cite_start]Memungkinkan developer melihat skor detail untuk setiap kemungkinan langkah pada skenario tertentu[cite: 1].
* **Benchmark Mode (`benchmark.py`):** Menjalankan simulasi ratusan pertandingan AI vs AI secara *headless* (tanpa GUI) untuk menguji efektivitas algoritma atau level kesulitan.

---

## Struktur Teknis

Struktur kode dibangun secara modular untuk memisahkan logika permainan, antarmuka, dan pemrosesan AI.

| File | Deskripsi |
| :--- | :--- |
| `main.py` | *Entry point* utama. Menangani inisialisasi dan pemilihan mode (GUI/Simulasi). |
| `game_app.py` | Menangani *Loop* utama Pygame, rendering grafis, dan input pengguna. |
| `ai_worker.py` | "Otak" AI. [cite_start]Berisi fungsi evaluasi papan dan worker untuk `multiprocessing`[cite: 2]. |
| `game_entities.py` | Kelas untuk `Player` dan `AIPlayer`, serta manajemen proses background AI. |
| `heuristic_lab.py`| [cite_start]Laboratorium untuk analisis skor keputusan AI (Debugging tool)[cite: 1]. |
| `game_models.py` | Definisi struktur data dasar (`Board`, `Card`) dan validasi aturan main. |

---

## Cara Menjalankan

### Prasyarat
Pastikan Python 3.x sudah terinstal di komputer Anda.

1.  **Clone Repositori**
    ```bash
    git clone [https://github.com/username-anda/strategic-stack-4-ai.git](https://github.com/username-anda/strategic-stack-4-ai.git)
    cd strategic-stack-4-ai
    ```

2.  **Install Dependencies**
    ```bash
    pip install pygame
    ```

3.  **Jalankan Game (GUI)**
    ```bash
    python main.py
    ```

### Menjalankan Mode Analisis (Opsional)
Untuk melihat bagaimana AI menghitung skor dalam skenario "Dilema" atau "Winning Shot":
```bash
python heuristic_lab.py
