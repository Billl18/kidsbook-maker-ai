# Story Writing, Preschool Pedagogy & Zero-Typo Skill

> Follow these content rules so every workbook exercise or storybook is genuinely educational, gentle for children, free of typos, and free of AI nonsense.

---

## 1. Golden Rules for Content (Universal, Warm & Zero-Typo)
- **NEVER Write `"PAUD"`, `"TK"`, `"Prasekolah"`, `"Preschool"`, or Age Limits Inside the PDF Pages**: Keep covers, footers, titles, and exercises **100% universal** (`"Seri Aktivitas Belajar"`, `"Buku Aktivitas Pintar"`, `"Kids Activity Workbook"`) so older kids (early elementary/SD) also enjoy using the book without feeling mislabeled! Age/PAUD/TK labels belong **ONLY** on the marketplace **thumbnail mockup** (`render_mockup.py`), never inside the book PDF itself.
- **No Over-Complicated Jargon**: Use warm, encouraging instructions:
  - *Menulis*: `"Ayo tebalkan garis putus-putus ini pelan-pelan!"`
  - *Membaca*: `"Eja suku katanya, lalu tebalkan katanya ya!"`
  - *Menghitung*: `"Hitung gambarnya dengan telunjukmu, lalu lingkari angkanya!"`
  - *Mencocokkan*: `"Tarik garis dari gambar ke bayangan / kata yang tepat!"`
  - *Mewarnai*: `"Warnai gambar ini dengan warna kesukaanmu!"`
- **Strict Zero-Typo Audit**: Double check EVERY single word in `book_config.json` before rendering PDF (consistent EYD / KBBI spelling for Indonesian or clean US/UK spelling for English). Never leave untranslated placeholders (`Lorem`, `Item 1`).

---

## 2. Mode-Specific Content Blueprints

### A. `focus_writing` (18–26 pages) — 2 Kategori Gaya Tracing (`single_line` Utama ~70% vs `outline` ~30%)
- **Pilih `"trace_style"` di `book_config.json`** (atau per halaman):
  - **`"single_line"` (UTAMA ~70% — paling fungsional seperti worksheet sekolah):** Satu garis titik-titik tunggal di poros tengah huruf/angka (`Aa Bb Cc ... Zz`, `1 2 3`), menggunakan `scripts/monoline_font.py` tanpa garis ganda membingungkan! Sangat ideal untuk anak berlatih alur goresan menulis sebenarnya dan untuk huruf kecil.
  - **`"outline"` (~30% variasi menebalkan huruf):** Huruf gelembung putus-putus (*bubble trace*) berketebalan tipis proporsional dan bebas celah/overlap, cocok untuk pengenalan bentuk huruf besar atau sesi mewarnai/menebalkan.
- Progress gently from easy to harder within the SAME book:
  - Pages 1–2: Cover + `owner_page`
  - Pages 3–6: `tracing_lines` (straight -> wave -> zigzag -> bumps -> arch)
  - Pages 7–20+: `tracing_letters` / `tracing_numbers` / `tracing_words` + **`tracing_grid`** (sheet ringkasan kotak `Aa..Zz` 4 kolom bergaya `single_line` untuk latihan master lengkap!)
  - Final page: `certificate`

### B. `focus_reading` (18–24 pages)
- Structured phonics/syllable progression:
  - Pages 3–6: `tracing_letters` / Vokal & konsonan dasar + object cutouts
  - Pages 7–14: `reading_phonics` (`variant: "syllable_cards"` — e.g. `ba-ju`, `bo-la`, `bu-ku`, `i-kan`, `a-pel`)
  - Pages 15–19: `reading_phonics` (`variant: "pick_word"`) + `matching_lines` (`word_to_image`)!
  - Final pages: `story_page` mini-reading + `certificate`

### C. `focus_math` (18–24 pages)
- Pages 3–10: `counting` (quantities `1–10` progressive, 3 unique choices on each row)
- Pages 11–16: `math_ops` (`+` visual object addition up to `5 + 4`, or `-` for `4–6 Thn`)
- Pages 17–20: `pattern_sequence` (`A-B-A-B-?`, `A-A-B-A-A-?`) & `matching_lines` (`count_to_number`)
- Final page: `certificate`

### D. `focus_coloring` (18–24 pages)
- Cover (colorful inviting hero!) + `owner_page`
- 15–20 spacious `coloring` pages featuring clean thick black line-art illustrations (1 large object/scene per page + big dotted `word_label` at the bottom to trace!)
- Final page: `certificate`

### E. `themed_bundle` (18–22 pages)
- Pick **1 cohesive theme** (e.g., *Petualangan Bawah Laut*): mix `coloring`, `tracing_lines`, `tracing_letters`, `counting`, `matching_lines` (with shadow matching!), `reading_phonics`, `pattern_sequence`, and a themed `maze`!

### F. `storybook` & Jumat Akhlak (12–16 pages)
- **Original Character & Story Arc** (zero copyrighted characters like Disney/Cocomelon/Anime):
  - Page 1: `cover`
  - Page 2: `owner_page`
  - Pages 3–4 (Setup): Introduce lovable protagonist (child/cute animal; if Muslim woman/girl figure appears, modest neat hijab attire) in a relatable preschool situation.
  - Pages 5–9 (Gentle Challenge & Effort): Small relatable challenge (sharing a toy, being patient, helping mom, tidying up, learning something new) — warm, positive, never scary or violent.
  - Pages 10–12 (Warm Resolution & Happy Feeling): Protagonist succeeds gently with kindness/effort.
  - Page 13–14: Closing `story_page` moral reflection + `certificate` / reflection prompt!
- **Story Text Pacing**: **Max 2–3 short natural sentences (18–35 words) per page**, rhythmic & fun to read aloud before bedtime.
- **Fact Check Consistency**: Verify character names, colors, clothing, and object counts match cleanly across all story pages!

### G. `comic_storybook` (Preschool Comic Panels + Speech Bubbles — LIGHTWEIGHT TEXT!)
- Uses `"type": "comic_page"` inside `book_config.json` (best paired with `"paper": "A4", "orientation": "landscape"` or balanced portrait).
- **KEEP TEXT BRIEF & PRESCHOOL-FRIENDLY** (NEVER wall-of-text comics!):
  - Optional top `narration`: max **1 short sentence (6–14 words)** setting the scene.
  - `panels`: **2–3 spacious panels per page** (max 4 on simple wordless/reaction spreads). Never cram tiny 6-panel pages!
  - Inside each panel's artwork image: **ZERO embedded AI text!** Keep characters nicely expressive and well-spaced so bubbles have breathing room!
  - In `bubbles` (`[{"text": "...", "x": 0.72, "y": 0.78, "tail": "bl"}]`): **max 1–2 speech bubbles per panel**, **3–7 words per bubble** (`"Look! A baby bird!"` / `"Tolong pegang embernya ya!"`), positioned near the top corner away from character faces!
- **Mandatory `character_sheet.png`**: Attach the character sheet to EVERY panel image generation call so outfits, face, colors (and modest neat hijab if woman/girl figure) remain 100% identical across all comic frames!
