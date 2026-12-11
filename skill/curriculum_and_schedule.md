# Curriculum Planner, Balanced Random Engine & Anti-Duplicate Skill

> Used on EVERY autonomous run of `KidsBook-Maker-GitHub` (with **zero hardcoded weekday schedule** in prompts — Gemini Mode Tugas handles when tasks run, while this skill guarantees fair, non-repetitive book production every time!).

---

## 1. Google Drive Auto-Provisioning (`PAUD Ebook AI` — Zero Typo / Zero Duplicate)
1. Locate folder **`PAUD Ebook AI`** on the active Google Drive account: **reuse** if present, **create** it if missing (NEVER duplicate).
2. Inside `PAUD Ebook AI`, ensure these 5 exact subfolders exist (create ONLY missing ones):
   - `01_Wajib_Mirip` *(Priority #1 FIFO — reference cover/character image whose art style & character look MUST be matched ~85–95%)*
   - `02_Referensi_Gaya` *(Priority #2 FIFO — inspiration image: take ~60% vibe/palette/style with a fresh theme)*
   - `Konsep Buku` *(Priority #3 FIFO — optional `.txt` custom prompt queue)*
   - `Hasil Ebook` *(WIB date folders `<Hari>, DD-MM-YYYY` -> `<slug>.zip`)*
   - `Sudah Dieksekusi` *(archives used reference images / `.txt` concepts AND **`MESIN_*.png`** visual auto-run images — NO `.txt`!)*

---

## 2. 3-Mode Execution Flow & Token-Saving Balanced Random (`AUTO MESIN`)
- **Mode 1 (`01_Wajib_Mirip` non-empty)**: Pick 1 oldest image (`createdTime ASC`), match its illustration style, character aesthetic, & palette ~85–95% faithfully across the book, then move the image to `Sudah Dieksekusi`.
- **Mode 2 (`02_Referensi_Gaya` non-empty)**: Pick 1 oldest image (`createdTime ASC`), borrow ~60% mood/style/palette with fresh theme & subjects, then move the image to `Sudah Dieksekusi`.
- **Optional Manual Text (`Konsep Buku` non-empty)**: Pick 1 oldest `.txt`, execute, then move `.txt` to `Sudah Dieksekusi`.
- **Mode 3 (`AUTO MESIN` — When `01`, `02`, & `Konsep Buku` are ALL empty)**:
  1. **Visual History Lookup (15–25 Names + 6–10 `MESIN_*.png` Images)**: Query **`Sudah Dieksekusi`** filtering **`name contains 'MESIN_'`** sorted `createdTime desc`, **limit `25` entries**, then open and **visually inspect the `6–10` newest `MESIN_*.png` images** so new covers, styles, and themes truly differ visually! Do **NOT** scan unrelated archive files beyond those!
  2. **Algorithm 1 — Language Balance (50:50 `ID` vs `EN`)**:
     - Count `MESIN_ID_` vs `MESIN_EN_` across the last 10–25 `MESIN_` entries and pick the underrepresented language (`lang`: `"id"` or `"en"`).
     - When **`lang: "en"` (Global English Market)**: Use completely natural native English (US/UK consistent), international curriculum patterns (*Phonics, Sight Words, Pre-K Math, Ages 3–5, Counting 1–20*), relatable global aesthetics, `"paper": "A4"`, and pass `--lang en` to `render_mockup.py`!
     - When **`lang: "id"` (Indonesian Market)**: Use warm Indonesian PAUD pedagogy (*suku kata ba-bi-bu, berhitung, menulis huruf/angka, akhlak ramah anak*), `"paper": "A4"`, and `--lang id`.
     - *(Rule: ALWAYS produce **1 single-language book per run** — never mix Indonesian & English randomly inside one PDF unless intentionally teaching English vocab.)*
  3. **Algorithm 2 — Fair Mode Balance (*Least-Used + Anti-Streak*)**:
     - Across all **7 book modes**:
       1. `focus_writing` (Pra-menulis / A–Z / a–z / 1–20 dotted tracing)
       2. `focus_reading` (Phonics / suku kata / sight words / matching kata-gambar)
       3. `focus_math` (Counting, +/- visual ops, patterns, count matching)
       4. `focus_coloring` (Thick clean B&W line art + dotted word trace)
       5. `themed_bundle` (1 cohesive busy-book mix: coloring + tracing + counting + matching + maze)
       6. `storybook` (Original illustrated picture storybook + `character_sheet.png`, 12–16 pages)
       7. **`comic_storybook`** (**NEW!** Child-friendly comic-panel picture book using `comic_page` with short narration + concise speech bubbles, 10–14 pages!)
     - Count mode occurrences across the last 15–25 `MESIN_` files, **block the 1–2 most recently generated modes** (*anti-streak*), and pick randomly among the **least-used modes**! Never let Coloring or any single mode pile up!
  4. **Algorithm 3 — Paper Orientation (`A4` Portrait vs Landscape) & Style Diversity**:
     - **`orientation`**: `"landscape"` or `"portrait"` on `paper: "A4"` tailored naturally to the mode:
       - `comic_storybook`: prefer **`A4` landscape** (`"orientation": "landscape"`) for roomy comic strips, OR portrait occasionally.
       - `storybook` & `focus_coloring`: alternate cleanly between `A4` portrait & landscape.
       - `focus_writing`, `focus_reading`, `focus_math`, `themed_bundle`: prefer `A4` portrait (with occasional `landscape` variety!).
     - Vary `palette` freely with custom hex colors (`page_bg`, `accent`, `accent2`, `card_bg`, `card_border`, `title`, `body`, `cover_bg` — NEVER stay locked to fixed presets!), vary cover art (`bg_image`, `stickers`, `elements`, `cover_card`), vary `chrome` (`frame`, `header_style`, `bg_pattern`, `bg_image`), & vary `ArtStyle`, `Age`, & `Topic` — NEVER repeating layouts or visuals from those `6–10` `MESIN_*.png` files!
     - **ANTI-MONOTONY + PEDAGOGICAL CLARITY**: Never repeat the exact same skeleton across every book or page! Mix structured activities (`odd_one_out`, `dot_to_dot`, `word_search_kids`, `cut_and_paste`, `maze`, `matching_lines`, `counting`, `math_ops`, `reading_phonics`, `tracing_grid`, `story_page` `"layout": "full_scene"|"alternating"`, `comic_page`) AND custom **`freeform` (`elements`)** layouts — **WHILE keeping every page crystal clear and never confusing** for parents or kids (1 clear title, 1 unambiguous instruction, logical progression, clean spacing)!

---

## 3. Target Page Counts & Styles Pool
- **Workbooks (`writing`, `reading`, `math`, `coloring`, `themed_bundle`)**: **18–24 pages** (Cover + Owner Page + progressive exercises + Certificate).
- **Storybooks & Comic Storybooks (`storybook`, `comic_storybook`)**: **10–16 pages** (Cover + Owner Page + illustrated/comic pages + closing moral reflection/certificate).
- **Rotated Art Styles**:
  1. `Flat Kawaii Bold Outline`
  2. `Soft Watercolor Storybook`
  3. `Playful Paper-Cut Collage`
  4. `Warm Crayon & Gouache`
  5. `Clean Rounded Educational Sticker`
