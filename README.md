# KidsBook Maker Engine

Mesin pembuat **e-book aktivitas & buku cerita/komik anak berformat Vector PDF** dengan teks tracing vektor tajam (`single_line` & `outline`), maze otomatis, lembar QA visual, dan renderer mockup 3D printable.

## Fitur Utama
- **7 Tipe Buku & Layout Bebas**: `focus_writing`, `focus_reading`, `focus_math`, `focus_coloring`, `themed_bundle`, `storybook`, dan `comic_storybook` (mendukung blok `freeform` & custom `chrome`/`palette` tanpa preset kaku).
- **Cutout Slicer (`scripts/slice_cutouts.py`)**: Potong sticker grid (`islands`/`grid`), line-art mewarnai (`--coloring`), & scene (`--mode scene`) dengan pelacakan rasio aspek eksak di `assets_manifest.json`.
- **Vector PDF Builder (`scripts/build_ebook.py`)**: Menghasilkan PDF tajam + optimasi ukuran otomatis + `qa_sheet_*.png`.
- **3D Storefront Mockup (`scripts/render_mockup.py`)**: Menghasilkan `01_` cover, `02_` mockup 3D printable, & `03_` preview isi (`--lang id|en`).

## Cara Pakai Cepat
```bash
bash scripts/setup.sh
python3 scripts/slice_cutouts.py work/pack.png --mode islands --names "apel,ikan" --make-shadows --out-dir work/cutouts --manifest work/assets_manifest.json
python3 scripts/build_ebook.py work/book_config.json
python3 scripts/render_mockup.py output/<slug>/<slug>.pdf --out-dir output/<slug> --lang id
```
