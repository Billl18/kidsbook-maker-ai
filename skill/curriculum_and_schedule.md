# Curriculum Planner, Weekly Schedule & Anti-Duplicate Skill

> Used on EVERY autonomous run of `KidsBook-Maker-GitHub` so books are created **100% from scratch with zero manual image references**, never repeat themes/styles, and follow healthy preschool learning progression.

---

## 1. Google Drive Auto-Provisioning (`PAUD Ebook AI` — Zero Typo / Zero Duplicate)
1. Locate folder **`PAUD Ebook AI`** on the active Google Drive account: **reuse** if present, **create** it if missing (NEVER duplicate).
2. Inside `PAUD Ebook AI`, ensure these 3 exact subfolders exist (create ONLY missing ones):
   - `Konsep Buku` *(optional custom `.txt` queue if user drops a manual prompt; usually empty on autopilot)*
   - `Hasil Ebook` *(target uploads organized by `<Hari>, DD-MM-YYYY` / `<slug>`)*
   - `Sudah Dieksekusi` *(history log archive so AI remembers every previous book's theme, art style, and preset)*

---

## 2. Two Execution Modes (FIFO Custom OR Scheduled Zero-Source Autopilot)
- **If `Konsep Buku` contains `.txt` file(s)**: Pick the oldest 1 file (**FIFO** by `createdTime ASC`), follow its theme/language/mode, then archive it to `Sudah Dieksekusi` once finished.
- **If `Konsep Buku` is EMPTY (Normal Daily Scheduled Mode)**:
  1. Compute today's day in **WIB (`Asia/Jakarta`, UTC+7)** and map it to today's primary Book Mode:
     - **Senin (`Monday`)** -> `focus_writing` (Pra-menulis garis, huruf `A–Z`/`a–z` titik-titik, angka `1–20`)
     - **Selasa (`Tuesday`)** -> `focus_reading` (Vokal, suku kata `ba-bi-bu`, kata bergambar, matching garis kata-ke-gambar)
     - **Rabu (`Wednesday`)** -> `storybook` (Buku Cerita Bergambar PAUD orisinal + `character_sheet.png` konsisten + pesan moral, 12–16 hal)
     - **Kamis (`Thursday`)** -> `focus_math` (Hitung objek presisi, penjumlahan/pengurangan visual, pola gambar, lebih banyak/sedikit)
     - **Jumat (`Friday`)** -> **Edisi Akhlak / Karakter Baik / Islami Ramah Anak** *(Cerita bergambar adab/berbagi/keluarga atau aktivitas bertema akhlak)*
     - **Sabtu (`Saturday`)** -> `focus_coloring` (Halaman mewarnai garis hitam tebal bersih tanpa shading abu-abu + kosakata nama objek)
     - **Minggu (`Sunday`)** -> `themed_bundle` (*Busy Book* campuran seru 1 tema utuh: mewarnai + hitung + tracing + matching + maze)
  2. **Read Archive History (`Sudah Dieksekusi`) BEFORE Picking Concept**:
     - Inspect ALL filenames in `Sudah Dieksekusi` (named `<Mode>_<Preset>_<ArtStyle>_<TopicSlug>.txt`).
     - **NEVER repeat** any topic already used in the last 15 books!
     - **NEVER reuse** the same `preset` (`sunny_pastel`, `botanical_sage`, `ocean_playful`, `berry_storybook`, `ink_saver_clean`) or the same illustration art style as the immediately preceding books!

---

## 3. Rotation Pools for Maximum Variety (Zero "Same-y" Output)
Each new book picks **1 unused Topic**, **1 Preset**, **1 Illustration Style**, and **1 Target Age Group**:

- **Target Age & Complexity**:
  - `2-3 Tahun`: huge shapes, max `1–5` counting, simple straight/wave pre-writing lines, 1–3 word sentences.
  - `3-4 Tahun`: capital letters `A–Z` chunks or numbers `1–10`, `2–3` syllable words, 3-pair matching, `5×5` maze.
  - `4-6 Tahun`: lowercase/word tracing, `6–10` counting & simple `+` / `-`, `4–5` pair matching, short reading comprehension, `6×6`–`7×7` maze.
- **Illustration Styles (Vary Across Runs!)**:
  1. `Flat Kawaii Bold Outline` (clean vector-like cute mascot with soft pastel fills)
  2. `Soft Watercolor Storybook` (gentle textured watercolor washes, cozy picture-book warmth)
  3. `Playful Paper-Cut Collage` (layered bright craft paper textures & rounded silhouettes)
  4. `Warm Crayon & Gouache` (cozy hand-painted gouache children's book illustration)
  5. `Clean Rounded Educational Sticker` (thick dark outline friendly sticker aesthetic)
- **Themes Pool** (expand freely, never repeat recent):
  *Hewan Kebun Binatang, Dunia Bawah Laut, Buah & Sayur Segar, Transportasi Kota, Luar Angkasa, Dinosaurus Ramah, Serangga & Taman Bunga, Profesi Impian, Cuaca & Alam, Makanan Sehat, Peralatan Dapur/Rumah, Hutan Tropis Nusantara, Olahraga Anak, Alat Musik, Kebiasaan Baik Harian.*

---

## 4. Target Page Count Per Single Run
- **Workbooks (`focus_writing`, `focus_reading`, `focus_math`, `focus_coloring`, `themed_bundle`)**: **18–26 pages** (Cover + Owner Page + structured progressive exercises + Certificate).
- **Illustrated Picture Books (`storybook` / Jumat)**: **12–16 pages** (Cover + 10–12 illustrated story pages + Moral Lesson / End page).
- **Language & Paper Size**:
  - Default **`lang: "id"`**, **`paper: "A4"`** (unless user prompt or custom concept asks for English `"en"` + `"letter"` US Letter!).
