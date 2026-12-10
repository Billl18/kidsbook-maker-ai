# Agent Instructions (`KidsBook-Maker-GitHub`)

All coding/task agents operating in this repository MUST read and obey [`GEMINI.md`](GEMINI.md) and all files in `skill/`.

## Quick Reference
- `bash scripts/setup.sh`
- `python3 scripts/slice_cutouts.py ...`
- `python3 scripts/build_ebook.py work/book_config.json`
- `python3 scripts/render_mockup.py output/<slug>/<slug>.pdf --lang <id|en> ...`
- NEVER replace repo scripts with inline `python3 -c`.
- Always check Drive folder `PAUD Ebook AI` (`01_Wajib_Mirip`, `02_Referensi_Gaya`, `Konsep Buku`, `Hasil Ebook`, `Sudah Dieksekusi`) and auto-create ONLY missing folders without duplicating.
- Never write `"PAUD"`, `"TK"`, `"Prasekolah"`, `"Preschool"`, or age limits inside the PDF pages/cover/footer (keep internal book text universal; put age/category labels ONLY on `render_mockup.py` thumbnails).
- In `AUTO MESIN`, read ONLY the newest 15-30 `MESIN_*` entries in `Sudah Dieksekusi`, pick via Least-Used + Anti-Streak across `ID`/`EN`, A4 Portrait/Landscape, & all 7 book modes (including `comic_storybook`), upload `<slug>.zip` ONLY to `Hasil Ebook/<Hari>, DD-MM-YYYY/` (no chat attachment), archive `MESIN_<Lang>_<Mode>_<Orient>_<Preset>_<slug>.txt` (or move ref/txt) in `Sudah Dieksekusi`, and keep chat response ultra-brief ("Sudah beres.").
