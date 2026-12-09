# KidsBook Maker AI (`PAUD Ebook AI`)

Autonomous, zero-AI-slop **Preschool Workbook & Illustrated Storybook PDF Generator** built in pure Python (`ReportLab` + `PyMuPDF` + `fontTools` + `Pillow` + `NumPy`), featuring commercial 3D-fanned product mockup rendering.

## Core Capabilities
1. **Cutout Sticker Pipeline (`scripts/slice_cutouts.py`)**:
   - Slices sticker pack grids or island sheets automatically (`--mode islands` / `grid` / `single`).
   - Border BFS flood-fill matte removal keeps white interior highlights (eyes, teeth, clouds) 100% opaque while removing outer background cleanly.
   - Auto-generates silhouette shadows (`--make-shadows`) for shape-accurate shadow matching pages and cleans B&W line-art for coloring pages (`--coloring`).
   - Writes `assets_manifest.json` with exact original `(width, height, aspect_ratio)` so illustrations never stretch or distort.
2. **Vector PDF Book Builder (`scripts/build_ebook.py`)**:
   - Supports 6 distinct book modes: `focus_writing`, `focus_reading`, `focus_math`, `focus_coloring`, `themed_bundle`, and `storybook`.
   - Extracts bundled rounded kid-friendly fonts (`Fredoka`, `Nunito`, `PatrickHand`) with `fontTools` to render **razor-sharp dashed vector tracing letters & words** over 3-line handwriting guides.
   - Builds algorithmic solvable mazes, exact-count math exercises (with integrity checks), syllable reading cards, shadow/word matching lines, and 5 rotated visual presets (`sunny_pastel`, `botanical_sage`, `ocean_playful`, `berry_storybook`, `ink_saver_clean`).
   - Generates `6-up` QA contact sheets automatically via `PyMuPDF`.
3. **Commercial Product Mockup Renderer (`scripts/render_mockup.py`)**:
   - Renders real PDF pages into `<slug>_thumbnail_mockup.png` (Hero 3D Cover + fanned inside spreads + soft cast shadows + high-contrast badges) and `<slug>_inside_preview.png` (`3×2` inside sneak peek).

## Setup & Usage
```bash
bash scripts/setup.sh
python3 scripts/slice_cutouts.py work/pack_1.png --mode islands --names "apel,ikan,kura" --make-shadows --out-dir work/cutouts --manifest work/assets_manifest.json
python3 scripts/build_ebook.py work/book_config.json
python3 scripts/render_mockup.py output/book/book.pdf --out-dir output/book --theme warm
```
