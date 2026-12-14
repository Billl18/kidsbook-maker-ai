---
name: kidsbook-layout-qa-and-mockup
description: >-
  Optional skill for compiling Vector PDFs with build_ebook.py, inspecting
  every QA contact sheet, and rendering 3 commercial printable mockup previews.
---

# Skill Layout PDF, QA Sheet, & Mockup 3D (`build_ebook.py` & `render_mockup.py`)

> **Catatan Opsional**: Hindari membangun PDF dengan `python3 -c` ad-hoc; gunakan skema JSON `work/book_config.json` + `build_ebook.py` (kompresi PDF `1500 px` & `PyMuPDF deflate` sudah otomatis terpasang di dalamnya).

## 1. Bangun PDF & QA Contact Sheets (`build_ebook.py`)
Tulis `work/book_config.json` (`title`, `slug`, `lang`, `paper: "A4"`, `orientation`, `palette`, `chrome`, `trace_style`, `assets_manifest`, `out_dir`, `qa_dir`, `pages`), lalu jalankan:
```bash
python3 scripts/build_ebook.py work/book_config.json
```
Menghasilkan `output/<slug>/<slug>.pdf` + `work/qa/<slug>_qa_sheet_*.png` (6 halaman per lembar).

---

## 2. Inspeksi Visual Wajib Seluruh QA Sheet
Buka **setiap** `work/qa/<slug>_qa_sheet_*.png` via `read_file`:
- 0 teks keluar kotak / bertabrakan, 0 gambar terpotong atau gepeng, 0 typo.
- Jumlah objek pada soal `counting`/`math_ops` persis sesuai angka soal, dan kolom `matching_lines` teracak bersih.
- Pada `storybook`/`comic_storybook`, karakter konsisten dan 0 teks AI bocor di gambar panel.
Perbaiki `work/book_config.json` dan jalankan ulang `build_ebook.py` bila ada cacat sekecil apa pun.

---

## 3. Render 3 Thumbnail Mockup Printable (`render_mockup.py`)
```bash
python3 scripts/render_mockup.py output/<slug>/<slug>.pdf \
  --out-dir output/<slug> \
  --lang id \
  --title "<Judul Bersih>" \
  --badge "<N> HALAMAN • PDF SIAP CETAK" \
  --age "USIA 3–5 TAHUN" \
  --inside-header "Ringkasan Isi Halaman Buku" \
  --theme warm
```
*(Gunakan `--lang en` & `--theme warm|sage|sky|lavender` atau `--bg-image work/mockup_bg.png` terang sesuai tema.)*
Menghasilkan 3 gambar di `output/<slug>/`:
1. `01_<slug>_cover.png` (Cover depan tajam untuk etalase utama)
2. `02_<slug>_thumbnail_mockup.png` (Mockup buku 3D dengan keterangan produk digital PDF)
3. `03_<slug>_inside_preview.png` (`3×2` pratinjau halaman dalam)

Periksa ketiga PNG tersebut dengan `read_file` sebelum pengemasan (`pack_output.py` / `make_comparison.py`).
