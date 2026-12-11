# Agent Instructions (`KidsBook-Maker-GitHub`)

All coding/task agents operating in this repository MUST read and obey [`GEMINI.md`](GEMINI.md) and all files in `skill/`.

## Quick Reference
- `bash scripts/setup.sh`
- `python3 scripts/slice_cutouts.py ...`
- `python3 scripts/build_ebook.py work/book_config.json`
- `python3 scripts/render_mockup.py output/<slug>/<slug>.pdf --lang <id|en> ...`
- `python3 scripts/make_comparison.py --ref <work/style_ref.png_or_character_sheet.png_or_ref> --result output/<slug>/<slug>_inside_preview.png output/<slug>/<slug>_thumbnail_mockup.png --out work/comparison_<slug>.png`
- NEVER replace repo scripts with inline `python3 -c`.
- Always check Drive folder `PAUD Ebook AI` (`01_Wajib_Mirip`, `02_Referensi_Gaya`, `Konsep Buku`, `Hasil Ebook`, `Sudah Dieksekusi`) and auto-create ONLY missing folders without duplicating.
- Never write `"PAUD"`, `"TK"`, `"Prasekolah"`, `"Preschool"`, or age limits inside the PDF pages/cover/footer (keep internal book text universal; put age/category labels ONLY on `render_mockup.py` thumbnails).
- In `AUTO MESIN`, query `15–25` newest `MESIN_*` entries AND visually inspect `6–10` newest `MESIN_*.png` images in `Sudah Dieksekusi`, pick via Least-Used + Anti-Streak across `ID`/`EN`, A4 Portrait/Landscape, & all 7 book modes (including `comic_storybook`), upload `<slug>.zip` to `Hasil Ebook/<Hari>, DD-MM-YYYY/`, upload `work/comparison_<slug>.png` as **`MESIN_<Lang>_<Mode>_<Orient>_<Preset>_<slug>.png`** (or move ref/txt + `COMPARE_<slug>.png` in Mode 1/2/3 — NO `.txt`!) in `Sudah Dieksekusi`, **send `output/<slug>/<slug>.pdf` AND display `work/comparison_<slug>.png` directly in chat**, and keep chat reply ultra-brief (`"Sudah beres."`).
