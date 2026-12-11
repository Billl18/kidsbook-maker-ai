# PDF Book Layout, QA Contact Sheet & Commercial Mockup Skill

> Never build PDFs with inline `python3 -c`! Write `work/book_config.json`, run `scripts/build_ebook.py`, inspect **EVERY QA Contact Sheet**, render commercial thumbnails with `scripts/render_mockup.py`, and inspect BOTH mockup PNGs before uploading!

---

## 1. Build Multi-Page Vector PDF & QA Sheets (`build_ebook.py`)
Write `work/book_config.json` (supports `"lang": "id" | "en"`, `"paper": "A4"`, `"orientation": "portrait" | "landscape"`, **unlimited custom `"palette"` hex colors**, optional **`"chrome"`** styling `{frame, header_style, page_badge, bg_image, bg_opacity, bg_pattern}`, AND unlimited **`"freeform"` / `"elements"`** canvas blocks):
```json
{
  "title": "Petualangan Huruf & Kata",
  "slug": "petualangan_huruf_kata",
  "lang": "id",
  "paper": "A4",
  "orientation": "portrait",
  "palette": {
    "page_bg": "#FFFDF7",
    "cover_bg": "#E0F2FE",
    "accent": "#F97316",
    "accent2": "#0284C7",
    "card_bg": "#FFF7ED",
    "card_border": "#FDBA74"
  },
  "chrome": { "frame": "dashed", "header_style": "pill", "page_badge": "corner_tag", "bg_pattern": "dots" },
  "trace_style": "single_line",
  "assets_manifest": "work/assets_manifest.json",
  "out_dir": "output/petualangan_huruf_kata",
  "qa_dir": "work/qa",
  "pages": [ ... ]
}
```
> **Unlimited Layout Freedom + Pedagogical Clarity:**
> - **Cover**: Can use `"bg_image"`, `"bg_pattern"`, `"cover_card": false`, `"stickers"`, `"title_box"`, OR full custom `"elements": [...]`!
> - **Page Types**: Beyond classic tracing/math/reading/coloring/matching/maze/comic/certificate, actively mix **`odd_one_out`** (`rows: [{"items":[...]}]`), **`dot_to_dot`** (`points: [[nx,ny],...]`, `hint_asset`), **`word_search_kids`** (`words`, `grid_size`, `word_assets`), **`cut_and_paste`** (`targets`, `cutouts`), **`story_page`** (`layout: "split"|"full_scene"|"alternating"`), AND **`freeform`** (or `"elements"` / `"decorations"` overlay on ANY page using proportional `nx, ny, nw, nh` for `card`, `rect`, `circle`, `star`, `dashed_line`, `text`, `pill_text`, `trace_text`, `guide_3line`, `image`, `checkbox`, `number_badge`, `bubble`)!
> - **Clarity Guardrail**: Creativity NEVER excuses confusion — every page MUST keep clean margins, 1 short plain instruction so parents & kids immediately understand what to do, and zero colliding elements!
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

## 3. Commercial 3D Digital Printable Mockup Thumbnails (`render_mockup.py`)
Generate a bright, cozy, sunlit studio tabletop background `work/mockup_bg.png` (`2000x1500`, **NO text inside it**, warm bright wood/linen surface, **NEVER gloomy dark/black!**) — OR let `render_mockup.py` synthesize its realistic 3D tabletop studio backdrop (`--theme warm|sage|sky|lavender`).

Run (match `--lang` with the book's `"lang"` so badges & **Digital Printable PDF — Not a Physical Book** notice localize accurately!):
```bash
python3 scripts/render_mockup.py output/<slug>/<slug>.pdf \
  --out-dir output/<slug> \
  --lang id \
  --title "<Short Clean Display Title  •  Siap Cetak A4>" \
  --badge "<N> HALAMAN • PDF SIAP CETAK" \
  --age "USIA 3–5 TAHUN" \
  --inside-header "Ringkasan Isi Halaman Buku" \
  --theme warm
```
*(When `"lang": "en"`, pass `--lang en`, English title/badge/age e.g. `--badge "20+ PAGES • PRINTABLE PDF" --age "AGES 3–5" --inside-header "Inside Book Summary Preview"`! Optional `--bg-image work/mockup_bg.png`.)*

This creates THREE storefront listing images directly from real PDF pages (`01_` = main storefront cover!):
1. `output/<slug>/01_<slug>_cover.png` (Sharp Full Front Cover for main storefront display — ensures buyers clearly see the actual cover!)
2. `output/<slug>/02_<slug>_thumbnail_mockup.png` (Realistic 3D book volume with spine & layered page-edge thickness + studio tabletop shadow + fanned interior pages + clear **"DIGITAL PRINTABLE PRODUCT (FILE PDF) — PRINT AT HOME, NOT A PHYSICAL BOOK"** banner!)
3. `output/<slug>/03_<slug>_inside_preview.png` (`3x2` book summary showcase of 6 interior pages)

Open **ALL THREE** thumbnails (`01_`..`03_`) with `read_file` to verify crisp front cover, high contrast, legible badges/printable notice, zero clipped title, and realistic 3D book shadows!

---

## 4. Marketplace Info, Strict `.zip` (`File Asli + Thumbnail`), Drive Date Upload ONLY, & `Sudah Dieksekusi`
1. Write concise product listing metadata into `work/listing_info.txt` (localized in `ID` or `EN` matching book language — **NOT** inside `output/<slug>/`).
2. **NO ad-hoc `work/optimize_pdf.py`, NO `cp`, NO multi-line shell commands!** PDF optimization (`1500px` smart cap + `PyMuPDF garbage=4 deflate=True`) runs automatically inside `build_ebook.py`!
3. Package `output/<slug>` into **`output/<slug>.zip`** using ONLY this single-line static command:
   ```bash
   python3 scripts/pack_output.py output/<slug>
   ```
   Enforces **EXACTLY 1 file** inside `File Asli/` (no outer wrapper folder when unzipped!):
   - `File Asli/<slug>.pdf` *(strictly 1 file only!)*
   - `Thumbnail/01_<slug>_cover.png`, `Thumbnail/02_<slug>_thumbnail_mockup.png`, & `Thumbnail/03_<slug>_inside_preview.png` *(3 thumbnails: Front Cover etalase + 3D Printable Mockup + Inside Summary)*
4. Compute today's date in **WIB (`UTC+7`)**: **`<Hari>, DD-MM-YYYY`** (e.g., `Kamis, 10-12-2026`).
5. **Create Comparison Image (`work/comparison_<slug>.png`)**:
   ```bash
   python3 scripts/make_comparison.py --ref <work/style_ref.png_or_character_sheet.png_or_ref_image> --result output/<slug>/01_<slug>_cover.png output/<slug>/03_<slug>_inside_preview.png --out work/comparison_<slug>.png
   ```
6. **Upload `.zip` to Google Drive `PAUD Ebook AI / Hasil Ebook / <Hari>, DD-MM-YYYY/`** *(create date folder if missing, never duplicate; do **NOT** send `.zip` in chat)*.
7. **Send PDF & Display Comparison Image in Chat (Brief Text!)**: **MUST send `output/<slug>/<slug>.pdf` AND show `work/comparison_<slug>.png` directly in chat** so the user can preview the PDF immediately without unzipping and see `[Referensi Nano Banana | Hasil Buku AI]` at a glance, then reply simply **"Sudah beres."** (without long explanations!).
8. **Archive into `PAUD Ebook AI / Sudah Dieksekusi` (1 Combined Comparison PNG Only, NO `.txt`!)**:
   - Mode 1 (`01_Wajib_Mirip`) / Mode 2 (`02_Referensi_Gaya`) / `Konsep Buku`: **move** processed source image or `.txt` into `Sudah Dieksekusi` AND upload `work/comparison_<slug>.png` as **`COMPARE_<slug>.png`**.
   - Mode 3 (`AUTO MESIN`): Upload **`work/comparison_<slug>.png`** directly into **`Sudah Dieksekusi`** renamed as **`MESIN_<LANG_UPPER>_<Mode>_<Orient>_<Preset>_<slug>.png`** (e.g., `MESIN_EN_comic_storybook_landscape_ocean_playful_sunny_bunny_adventure.png`). **Do NOT create separate `.txt` files** — the single comparison PNG holds category tags + before/after visual comparison in 1 file!
