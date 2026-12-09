# Illustration, Sticker Pack & Cutout Pipeline Skill (`slice_cutouts.py`)

> **NEVER vector-trace (`potracer`) full-color or detailed preschool illustrations!**
> Always keep crisp **transparent RGBA Cutout PNGs** (or cleaned crisp white-background line-art for coloring pages), and let `slice_cutouts.py` record exact `width`, `height`, and `aspect_ratio` in `work/assets_manifest.json` so `build_ebook.py` NEVER stretches any artwork.

---

## 1. Two Image Strategies (Keep Total Image-Gen Calls Efficient & Within Timeout!)

### Strategy A — Workbooks (`writing`, `reading`, `math`, `coloring`, `themed_bundle`): Sticker Pack Grids!
1. Generate **1 Clean Cover Hero Illustration** on pure white background `#FFFFFF` (for the Cover center showcase) -> extract via:
   `python3 scripts/slice_cutouts.py work/raw_cover.png --mode single --names "cover_hero" --out-dir work/cutouts --manifest work/assets_manifest.json`
2. Generate **1–3 Sticker Pack Sheets** (`2x2`, `3x2`, or `3x3` separated objects on **pure flat `#FFFFFF` background**, NO overlapping objects, NO drop shadows on the floor, NO text labels inside the image!):
   - Extract ALL cutouts + automatic silhouette shadows in 1 second:
     ```bash
     python3 scripts/slice_cutouts.py work/pack_1.png --mode islands --names "apel,pisang,jeruk,anggur,semangka,nanas" --make-shadows --out-dir work/cutouts --manifest work/assets_manifest.json
     ```
   - *(Tip: Use `--mode grid --cols 3 --rows 2` if objects are arranged in strict rows/columns cleanly, or `--mode islands` when well-separated on `#FFFFFF`! Always inspect `work/cutouts/` or check the logged count `[ok] Extracted N asset(s)` matches your `--names` count!)*
3. **Coloring Illustrations (`coloring` / `focus_coloring`)**:
   - Prompt image-gen strictly for: **`bold thick pure black #000000 closed outlines on pure solid white #FFFFFF background, toddler coloring book page style, large open unshaded white areas, NO gray shading, NO hatching, NO text`**.
   - Can generate `2x2` grids of 4 distinct coloring illustrations per call (or single crisp sheets for detailed scenes) and pass **`--coloring`**:
     ```bash
     python3 scripts/slice_cutouts.py work/coloring_pack_1.png --mode grid --cols 2 --rows 2 --coloring --names "col_gajah,col_jerapah,col_singa,col_kura" --out-dir work/cutouts --manifest work/assets_manifest.json
     ```

### Strategy B — Storybooks (`storybook` / Jumat): Mandatory `Character Sheet` Visual Anchor!
To guarantee the main character NEVER morphs face, hair, hijab, or outfit across pages:
1. First generate **`work/character_sheet.png`**: clean character turnaround/pose reference showing clear colors, outfit, and expression on plain white background.
2. For Cover (`work/scene_cover.png`) and EVERY story page (`work/scene_01.png` ... `work/scene_10.png`):
   - **MUST attach `work/character_sheet.png` as visual reference input** to the image-gen tool!
   - Prompt constraints:
     - **ZERO text, ZERO speech bubbles, ZERO page numbers inside the image!**
     - Same consistent art style (e.g., *Warm Gouache & Colored Pencil Storybook Illustration*) and exact character appearance from `character_sheet.png`.
     - Landscape/4:3 proportion (`4:3` fits our top 65% `story_page` frame cleanly!).
   - Clean/register into `assets_manifest.json` (`--mode single`, keeping background intact for full scenic storybook panels — wait: for full-scene backgrounds that reach the edges, simply add `"scene_01": {"path": "work/scene_01.png", ...}` directly OR pass through a lightweight Pillow crop check so you don't accidentally floodfill sky clouds! Use `slice_cutouts.py --mode single` ONLY on cutout subjects over white background, NOT on full painted scenes with sky!).
   - **CRITICAL RULE**:
     - Use **`slice_cutouts.py` (`edge_floodfill_remove_bg`)** ONLY for objects drawn on **solid `#FFFFFF` white background** (cover cutout hero, sticker icons, math objects, shadow matching silhouettes).
     - For **full painted `storybook` scenes** (with skies, rooms, gardens), inspect visually with `read_file` to ensure 0 text inside image, and register `(path, width, height)` directly into `work/assets_manifest.json` (preserving full cozy scene!).

---

## 2. Visual Verification of Cutouts
- After running `slice_cutouts.py`, confirm every named asset in `work/assets_manifest.json` has `width >= 180` and `height >= 180` (for full coloring pages/scenes, aim `>= 700px`), and spot-check cutouts visually so no sticker accidentally merged two adjacent objects or kept clipped edges!
