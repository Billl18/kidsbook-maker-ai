# KidsBook Maker — Universal PDF Workbook & Storybook Engine

This repository is a **pure, universal Vector PDF Workbook & Illustrated Storybook Engine** (`reportlab`, `pymupdf`, `fonttools`, `skia-pathops`, `pillow`, `numpy`) with optional modular guides in **`Skill/`**.

> **User Prompt Always Wins**:
> No personal Drive folders, batch schedules, or delivery constraints live in this repository. All guides in **`Skill/`** are optional technical references.

## 1. Setup & CLI Commands
1. Run `bash scripts/setup.sh` once to install dependencies.
2. Never run inline `python3 -c` or chained (`&&`/`;`) commands. Use `scripts/`:
   - `python3 scripts/slice_cutouts.py <input.png> --mode <single|islands|grid|scene> --names "..." --out-dir work/cutouts --manifest work/assets_manifest.json`
   - `python3 scripts/build_ebook.py work/book_config.json`
   - `python3 scripts/render_mockup.py output/<slug>/<slug>.pdf --out-dir output/<slug> --lang <id|en> ...`
   - Optional: `scripts/make_comparison.py`, `scripts/pack_output.py`.

## 2. Optional Technical Skills (`Skill/`)
- `Skill/book_planner/SKILL.md` — Book modes, `id`/`en` localization, `A4` portrait/landscape, and unrestricted creative layouts/palettes.
- `Skill/story_and_content/SKILL.md` — Child-friendly pedagogy, `single_line` vs `outline` tracing, storybook/comic pacing, and zero-typo verification.
- `Skill/assets_and_cutout/SKILL.md` — Sticker pack slicing (`slice_cutouts.py`), coloring `--coloring` line art, and `character_sheet.png` consistency.
- `Skill/layout_qa_and_mockup/SKILL.md` — `book_config.json` schema, contact-sheet QA inspection, and 3D printable mockup rendering.
