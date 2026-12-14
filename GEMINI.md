# KidsBook Maker — Universal Vector PDF Workbook & Storybook Engine

Repository ini adalah **Mesin Pembuat Buku Aktivitas & Cerita Anak `.pdf`** (`reportlab`, `pymupdf`, `fonttools`, `skia-pathops`, `pillow`, `numpy`) beserta 4 modul **Skill Opsional (`Skill/`)**.

> **Prinsip Fleksibilitas (`User Prompt Always Wins`)**:
> Repo ini bersifat universal tanpa aturan Google Drive, mode otomatis terjadwal, atau pengiriman pribadi. Semua skill di **`Skill/`** bersifat opsional dan selalu tunduk pada prompt pengguna.

---

## 1. Setup & Perintah CLI Utama
1. Jalankan sekali untuk memasang dependensi:
   ```bash
   bash scripts/setup.sh
   ```
2. Hindari inline `python3 -c`, `bash -c`, atau command chaining (`&&` / `;`). Gunakan skrip teruji di `scripts/`:
   - Ekstrak stiker cutout / coloring / scene: `python3 scripts/slice_cutouts.py <input.png> --mode <single|islands|grid|scene> --names "..." --out-dir work/cutouts --manifest work/assets_manifest.json`
   - Bangun PDF + QA Contact Sheets: `python3 scripts/build_ebook.py work/book_config.json` *(kompresi cerdas sudah otomatis di dalamnya)*.
   - Render 3 thumbnail komersial (`01_` cover, `02_` mockup 3D, `03_` preview isi): `python3 scripts/render_mockup.py output/<slug>/<slug>.pdf --out-dir output/<slug> --lang <id|en> ...`
   - Opsional perbandingan & pengemasan: `scripts/make_comparison.py`, `scripts/pack_output.py`.

---

## 2. Skill Teknis Opsional (`Skill/`)
- **`Skill/book_planner/SKILL.md`** — Jenis buku (`focus_writing`, `focus_reading`, `focus_math`, `focus_coloring`, `themed_bundle`, `storybook`, `comic_storybook`), bahasa (`id`/`en`), orientasi `A4`, & variasi layout `freeform`.
- **`Skill/story_and_content/SKILL.md`** — Pedagogi anak, penulisan tracing (`single_line` vs `outline`), ritme cerita & balon kata komik, serta audit bebas typo.
- **`Skill/assets_and_cutout/SKILL.md`** — Strategi stiker grid (`slice_cutouts.py`), line-art coloring (`--coloring`), dan konsistensi karakter (`character_sheet.png`).
- **`Skill/layout_qa_and_mockup/SKILL.md`** — Skema `book_config.json`, audit visual seluruh `qa_sheet_*.png`, dan render mockup 3D (`render_mockup.py`).
