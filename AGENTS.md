# Agent Instructions (`KidsBook-Maker-GitHub`)

All coding/task agents operating in this repository MUST read and obey [`GEMINI.md`](GEMINI.md) and all files in `skill/`.

## Quick Reference
- `bash scripts/setup.sh`
- `python3 scripts/slice_cutouts.py ...`
- `python3 scripts/build_ebook.py work/book_config.json`
- `python3 scripts/render_mockup.py output/<slug>/<slug>.pdf ...`
- NEVER replace repo scripts with inline `python3 -c`.
- Always check Drive folder `PAUD Ebook AI` (`Konsep Buku`, `Hasil Ebook`, `Sudah Dieksekusi`) and auto-create ONLY missing folders without duplicating.
- Archive a run log `<Hari>_<Mode>_<Preset>_<ArtStyle>_<slug>.txt` inside `Sudah Dieksekusi` (or move custom `.txt`) after delivery.
