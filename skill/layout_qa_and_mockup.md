# PDF Book Layout, QA Contact Sheet & Commercial Mockup Skill

> Never build PDFs with inline `python3 -c`! Write `work/book_config.json`, run `scripts/build_ebook.py`, inspect **EVERY QA Contact Sheet**, render commercial thumbnails with `scripts/render_mockup.py`, and inspect BOTH mockup PNGs before uploading!

---

## 1. Build Multi-Page Vector PDF & QA Sheets (`build_ebook.py`)
Write `work/book_config.json`:
```json
{
  "title": "Petualangan Huruf & Kata",
  "slug": "petualangan_huruf_kata",
  "lang": "id",
  "paper": "A4",
  "preset": "botanical_sage",
  "assets_manifest": "work/assets_manifest.json",
  "out_dir": "output/petualangan_huruf_kata",
  "qa_dir": "work/qa",
  "pages": [ ... ]
}
```
Run:
```bash
python3 scripts/build_ebook.py work/book_config.json
```
This produces:
- `output/<slug>/<slug>.pdf` (sharp vector text, vector dashed tracing letters, solvable mazes, exact-count math cards, and 300+ DPI cutouts).
- `work/qa/<slug>_qa_sheet_1.png`, `_qa_sheet_2.png`, ... (6 pages per contact sheet).

---

## 2. Mandatory Page-by-Page Visual QA (`read_file` on ALL QA Contact Sheets!)
Open EVERY `work/qa/<slug>_qa_sheet_*.png` with `read_file`:
- Verify **0 text overflow / box collision**, **0 stretched or missing images**, **0 typos**, **exact object counts** on math/counting pages, and **non-identical shuffled columns** on matching pages.
- On `storybook`, verify the protagonist looks consistent across ALL story scenes and ZERO garbled AI text appeared inside scene artwork.
- If ANY flaw appears, fix `work/book_config.json` (or regenerate the flawed asset) and re-run `build_ebook.py` before rendering the product mockup!

---

## 3. Commercial Product Mockup Thumbnails (`render_mockup.py`)
Generate a bright, cozy, inviting tabletop studio background `work/mockup_bg.png` (`2000x1500`, **NO text inside it**, sunlit pastel studio wood / warm linen desk with soft depth, **NEVER gloomy dark/black!**) — OR let `render_mockup.py` synthesize its clean studio gradient (`--theme warm|sage|sky|lavender`).

Run:
```bash
python3 scripts/render_mockup.py output/<slug>/<slug>.pdf \
  --out-dir output/<slug> \
  --title "<Short Clean Display Title  •  Siap Cetak A4>" \
  --badge "<N> HALAMAN • PDF SIAP CETAK" \
  --age "USIA 3–5 TAHUN" \
  --inside-header "Intip Isi Halaman Buku" \
  --theme warm
```
*(Optional: add `--bg-image work/mockup_bg.png` when custom bright tabletop background looks cleaner.)*

This creates TWO commercial listing images directly from real PDF pages:
1. `output/<slug>/<slug>_thumbnail_mockup.png` (3D hero cover + fanned left/right peeking interior pages + realistic soft cast shadows + corner badges)
2. `output/<slug>/<slug>_inside_preview.png` (`3x2` showcase of 6 interior pages)

Open **BOTH** mockup PNGs with `read_file` to verify high contrast, legible badges, zero clipped title, and clean shadows!

---

## 4. Marketplace Listing Info, Flat `File Asli (1 File) + Thumbnail` ZIP & Drive Date Upload (`PAUD Ebook AI`)
1. Write concise product listing metadata into `work/listing_info.txt` (Judul menarik, Subjudul/Manfaat, Rentang Usia, Jumlah Halaman, Ukuran Kertas, Kata Kunci/Tags — include this summary in chat, **NOT** inside `output/<slug>/`).
2. **NO ad-hoc `work/optimize_pdf.py`, NO `cp`, NO multi-line shell commands!** PDF optimization (`1500px` smart cap + `PyMuPDF garbage=4 deflate=True`) already runs automatically inside `build_ebook.py`!
3. Package `output/<slug>` into **`output/<slug>.zip`** using ONLY this single-line static command:
   ```bash
   python3 scripts/pack_output.py output/<slug>
   ```
   This enforces **EXACTLY 1 file** inside `File Asli/` (no outer wrapper folder when unzipped!):
   - `File Asli/<slug>.pdf` *(strictly 1 file only!)*
   - `Thumbnail/<slug>_thumbnail_mockup.png` & `Thumbnail/<slug>_inside_preview.png`
4. Compute today's date in **WIB (`UTC+7`)**: **`<Hari>, DD-MM-YYYY`** (e.g., `Rabu, 09-12-2026`).
5. Inside `PAUD Ebook AI / Hasil Ebook`:
   - Check if `<Hari>, DD-MM-YYYY` folder exists -> reuse if present, create if missing.
   - Upload **`<slug>.zip`** directly into `PAUD Ebook AI / Hasil Ebook / <Hari>, DD-MM-YYYY/`.
6. Archive run history into `PAUD Ebook AI / Sudah Dieksekusi`:
   - If using a custom `.txt` from `Konsep Buku`, move it into `Sudah Dieksekusi`.
   - If running on zero-source daily autopilot, save a lightweight record `.txt` named **`<Hari>_<Mode>_<Preset>_<ArtStyle>_<slug>.txt`** inside `Sudah Dieksekusi` (containing book title, mode, preset, art style, topic summary) so future scheduled runs NEVER repeat the same theme, preset, or style!
7. Send **`<slug>.zip`** directly in chat (along with inline visual preview & listing summary).
